# Unattended updates, rehearsed first

Minecraft, its server images and the protocol compatibility plugin all release often. Updating by hand meant either falling behind or updating when I had time rather than when it was safe. I wanted updates to happen without me, but never as the first run of a new release.

## An isolated lab

Every candidate release first runs in a disposable lab VM. The lab has no default route, no production data and no production credentials. It never pulls from a registry itself: the exact images and files are sent to it, so what it tests is byte-for-byte what production would install.

The lab builds its own test worlds rather than copying real ones. It generates five worlds from fixed seeds, writes markers in all three dimensions, stops each world and starts it again, then checks that the markers survived. The worlds are regenerated only when the baseline release changes, and they replace the old set only after all five are complete.

A separate test client then joins through a proxy with the native game version, the oldest and newest versions the compatibility plugin should accept, a version it must translate and, where available, the nearest versions outside that range. Missing support for any of these stops the rehearsal, and at least one refusal must be seen.

## Changing production in small steps

A release that passes is installed during a fixed evening window. Image changes go through one world per transaction:

1. Check that nobody is on. People, unknown player types or a mismatch between sources defer the change. Bots are allowed only when the world is known to restore them.
2. Save, stop cleanly and take a storage checkpoint while the world is held.
3. Install the new release. If the world fails to start, or the process is interrupted, return to the old release and the checkpoint.

A journal on disk records each step, so recovery after an interruption knows what has finished. The same idea protects the two proxies, which must change as a pair. I rehearsed an interrupted proxy update in the lab and wrote it up in [rolling back a partial service update](https://github.com/Michael7711/homelab-portfolio/blob/main/docs/service-update-rollback.md).

## Evidence and limits

Image, plugin and game updates now run unattended, each rehearsed before its window. The rehearsal checks protocol behaviour and world persistence on synthetic worlds. Plugin data and the habits of real players can still differ, which is why each world gets its own checkpoint and rollback.

[Back to the overview](../README.md)
