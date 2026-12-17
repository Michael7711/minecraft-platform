# Snapshots and in-game rollback

Each world lives on its own virtual disk on a ZFS storage host. The host snapshots every world every few minutes, keeps recent snapshots for a couple of hours and thins older ones to hourly, daily and weekly. A separate backup server pulls a daily copy of every world except the lobby.

## Saving before the snapshot

A snapshot of a running Minecraft server can catch the world mid-write. Before each snapshot, the storage host asks the game VM to pause saving, flush every running world to disk and sync. It then snapshots all the disks in one command and turns saving back on. Sleeping worlds are skipped because their clean stop already saved them.

If the storage host's job dies while saving is paused, the game VM's controller turns saving back on after two minutes. Each snapshot records whether the save was confirmed, so a rollback can show which points might be missing the last few minutes.

## Rollback from inside the game

Small damage, such as griefing in one area, is undone with a block-logging mod while everyone stays online. For anything bigger, such as lost inventories or a broken world, an admin can roll the whole world back from inside the game:

1. The admin opens a list of recent points, newest first, with unsaved ones marked.
2. They pick one and confirm. Everyone gets a 10-second warning and moves to the lobby.
3. The world is saved and stopped, and a request goes to the storage host.
4. The storage host clones the chosen snapshot and swaps it in as the world's disk. It keeps the replaced disk, so the rollback itself can be undone.
5. The world starts again and players rejoin. This takes a few minutes.

Points are never offered from before the last off-site copy. Rolling back past it would break the incremental chain the backup server depends on, so going further back needs me. [`examples/rollback_points.py`](../examples/rollback_points.py) shows the rule.

## Keeping the backup chain intact

A rollback or recovery leaves a world running on a disk with a different name, and the off-site pull refuses it. Instead of fixing that by hand each time, the storage host now waits until an update has finished and nobody is connected. It then moves the world back to its normal disk name, about a 20-second stop for most worlds. Replaced disks are deleted after seven days unless something still depends on them.

## Evidence and limits

I tested the name repair on a test world with a manual disk swap: it was back on its normal name within a minute. A targeted restore from the separate file-level backups is written up in [proving a backup can restore](https://github.com/Michael7711/homelab-portfolio/blob/main/docs/backup-restore.md). A full restore of a world from the off-site copy has not been tested yet.

[Back to the overview](../README.md)
