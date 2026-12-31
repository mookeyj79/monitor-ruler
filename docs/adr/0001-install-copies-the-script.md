# `install` copies the script

`install` used to link `~/.local/bin/monitor-ruler` to the clone. Moving or deleting the clone then broke the command, and the login entries too, because they named the clone's path. So `install` copies the script, and the login entries and the warp helper run that copy whenever it exists.

- **Updating is explicit**: a pull changes nothing until `install` runs again. It then rewrites existing login entries and restarts a running warp helper.
- **A `.deb` or pip package** is more than one dependency-free file needs.
- A link from an earlier version is replaced. Any other file with that name is left alone.
