"""Tests for the warp mode's seam-crossing maths (no X display needed).

Run from the repository root:  python3 -m unittest discover tests
"""

import importlib.machinery
import importlib.util
import os
import sys
import unittest

sys.dont_write_bytecode = True
_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "monitor-ruler")
_loader = importlib.machinery.SourceFileLoader("monitor_ruler", _path)
mr = importlib.util.module_from_spec(importlib.util.spec_from_loader("monitor_ruler", _loader))
_loader.exec_module(mr)


def readme_layout():
    """The README images: a 27" 2560x1440 monitor between two 21.5" 1920x1080
    monitors, the left one in portrait. The portrait one is centred on the
    27" one; the right one sits on the same desk, bottom edges level."""
    mons = [mr.Mon("HDMI-1", 0, 0, 1080, 1920, 1080, 1920, False, (268, 476)),
            mr.Mon("DP-1", 0, 0, 2560, 1440, 2560, 1440, True, (597, 336)),
            mr.Mon("DP-2", 0, 0, 1920, 1080, 1920, 1080, False, (476, 268))]
    by = {m.name: m for m in mons}
    model = {"key": sorted(by), "root": "DP-1", "links": {
        "HDMI-1": {"parent": "DP-1", "side": "left",
                   "offset": round((by["DP-1"].mm_h - by["HDMI-1"].mm_h) / 2, 2)},
        "DP-2": {"parent": "DP-1", "side": "right",
                 "offset": round(by["DP-1"].mm_h - by["DP-2"].mm_h, 2)}}}
    return mr.plan_layout(mons, model, "offset"), mr.phys_rects(by, model)


class SeamWarp(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rects, cls.phys = readme_layout()

    def mm_y(self, name, y):
        """Physical height (mm) of the centre of layout row y on a monitor."""
        r, p = self.rects[name], self.phys[name]
        return p[1] + (y + 0.5 - r[1]) * p[3] / r[3]

    def cross(self, a, b, y, dy=0):
        """Step two pixels from a's edge into the side-by-side monitor b."""
        ra, rb = self.rects[a], self.rects[b]
        if rb[0] == ra[0] + ra[2]:             # b is to the right
            prev, cur = (ra[0] + ra[2] - 1, y), (rb[0] + 1, y + dy)
        else:
            prev, cur = (ra[0], y), (rb[0] + rb[2] - 2, y + dy)
        self.assertEqual(mr.mon_at(self.rects, *prev), a)
        self.assertEqual(mr.mon_at(self.rects, *cur), b)
        return mr.seam_warp(self.rects, self.phys, prev, cur)

    def shared_rows(self, a, b):
        ra, rb = self.rects[a], self.rects[b]
        return max(ra[1], rb[1]), min(ra[1] + ra[3], rb[1] + rb[3])

    def assert_lands(self, a, b, y):
        """Crossing at row y lands on b, 1 px in, at the same physical height."""
        name, x, ty = self.cross(a, b, y)
        rb = self.rects[b]
        self.assertEqual(name, b)
        self.assertEqual(x, rb[0] + 1 if rb[0] > self.rects[a][0] else rb[0] + rb[2] - 2)
        half_px = self.phys[b][3] / rb[3] / 2
        self.assertAlmostEqual(self.mm_y(b, ty), self.mm_y(a, y), delta=half_px + 1e-9)

    def assert_clamped(self, a, b, y):
        """Crossing at row y keeps the pointer on a's edge, at the same row."""
        ra = self.rects[a]
        edge = ra[0] + ra[2] - 1 if self.rects[b][0] > ra[0] else ra[0]
        self.assertEqual(self.cross(a, b, y), (a, edge, y))

    def test_layout_is_the_readme_one(self):
        self.assertEqual({n: r[2:] for n, r in self.rects.items()},
                         {"HDMI-1": (1080, 1920), "DP-1": (2560, 1440), "DP-2": (1920, 1080)})
        self.assertEqual(sorted(self.rects, key=lambda n: self.rects[n][0]),
                         ["HDMI-1", "DP-1", "DP-2"])

    def test_27_to_right_lands_at_both_ends(self):
        lo, hi = self.shared_rows("DP-1", "DP-2")
        for y in (lo, lo + 2, (lo + hi) // 2, hi - 3, hi - 1):
            self.assert_lands("DP-1", "DP-2", y)

    def test_right_to_27_lands_at_both_ends(self):
        lo, hi = self.shared_rows("DP-1", "DP-2")
        for y in (lo, lo + 2, (lo + hi) // 2, hi - 3, hi - 1):
            self.assert_lands("DP-2", "DP-1", y)

    def test_27_to_portrait_lands_at_both_ends(self):
        lo, hi = self.shared_rows("DP-1", "HDMI-1")
        for y in (lo, lo + 2, (lo + hi) // 2, hi - 3, hi - 1):
            self.assert_lands("DP-1", "HDMI-1", y)

    def test_portrait_to_27_lands_in_the_middle(self):
        lo, hi = self.shared_rows("DP-1", "HDMI-1")
        self.assert_lands("HDMI-1", "DP-1", (lo + hi) // 2)

    def test_portrait_to_27_clamps_outside_the_physical_overlap(self):
        # The portrait monitor has bigger pixels, so near the ends of the
        # 27" monitor's edge in the layout, the pointer is physically above
        # or below the 27" monitor: there is nothing to cross into.
        lo, hi = self.shared_rows("DP-1", "HDMI-1")
        for y in (lo, lo + 2, hi - 3, hi - 1):
            self.assertFalse(0 <= self.mm_y("HDMI-1", y) <= self.phys["DP-1"][3])
            self.assert_clamped("HDMI-1", "DP-1", y)

    def test_clamp_boundary_is_the_physical_edge(self):
        lo, hi = self.shared_rows("DP-1", "HDMI-1")
        clamped = 0
        for y in range(lo, hi):
            if 0 <= self.mm_y("HDMI-1", y) <= self.phys["DP-1"][3]:
                self.assert_lands("HDMI-1", "DP-1", y)
            else:
                self.assert_clamped("HDMI-1", "DP-1", y)
                clamped += 1
        self.assertTrue(20 < clamped < 200, clamped)   # about 10 mm at each end

    def test_clamps_where_the_layout_is_off(self):
        # Push the right monitor 100 px up in the layout: its top rows now
        # sit beside a part of the 27" monitor that it does not touch.
        rects = dict(self.rects)
        x, y, w, h = rects["DP-2"]
        rects["DP-2"] = (x, y - 100, w, h)
        a = self.rects["DP-1"]
        top = rects["DP-2"][1]
        self.assertLess(self.mm_y("DP-1", top), self.phys["DP-2"][1])
        hit = mr.seam_warp(rects, self.phys, (a[0] + a[2] - 1, top), (x + 1, top))
        self.assertEqual(hit, ("DP-1", a[0] + a[2] - 1, top))

    def test_uses_the_crossing_point_not_the_new_position(self):
        a = self.rects["DP-1"]
        lo, hi = self.shared_rows("DP-1", "DP-2")
        y0 = (lo + hi) // 2
        prev, cur = (a[0] + a[2] - 3, y0), (a[0] + a[2] + 3, y0 + 60)
        name, _x, ty = mr.seam_warp(self.rects, self.phys, prev, cur)
        self.assertEqual(name, "DP-2")
        # the path crosses x = edge at 2.5 / 6 of the way: row y0 + 25
        r, p = self.rects["DP-2"], self.phys["DP-2"]
        mm = self.mm_y("DP-1", y0) + 25 * self.phys["DP-1"][3] / a[3]
        self.assertAlmostEqual(p[1] + (ty + 0.5 - r[1]) * p[3] / r[3], mm, delta=0.2)

    def test_no_correction_without_a_crossing(self):
        a = self.rects["DP-1"]
        self.assertIsNone(mr.seam_warp(self.rects, self.phys, (a[0] + 5, 10), (a[0] + 9, 12)))

    def test_no_correction_for_a_jump(self):
        h, d = self.rects["HDMI-1"], self.rects["DP-2"]
        self.assertIsNone(mr.seam_warp(self.rects, self.phys, (h[0] + 5, h[1] + 900),
                                       (d[0] + 5, d[1] + 500)))

    def test_no_correction_for_a_long_jump_over_a_seam(self):
        # A program moving the pointer, not a hand: from the portrait
        # monitor's edge to the middle of the 27" one, where a hand-made
        # crossing at that height would be clamped.
        h, d = self.rects["HDMI-1"], self.rects["DP-1"]
        lo, _hi = self.shared_rows("DP-1", "HDMI-1")
        prev, cur = (h[0] + h[2] - 1, lo + 2), (d[0] + 900, lo + 400)
        self.assertIsNone(mr.seam_warp(self.rects, self.phys, prev, cur))

    def test_no_correction_off_every_monitor(self):
        self.assertIsNone(mr.seam_warp(self.rects, self.phys, (-5, -5), (10, 10)))


if __name__ == "__main__":
    unittest.main()
