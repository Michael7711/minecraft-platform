# Worlds that sleep when nobody is on

Most worlds are empty most of the day, but a running server still uses memory and CPU. Since 12 December 2026 every game world sleeps after a period with nobody on, 10 minutes for test worlds and 15 for survival worlds. It wakes when someone tries to join. The lobby is the only world that is always on.

## Why not a plugin

I first used a proxy plugin and the server image's own auto-stop. Both depend on the game version: a plugin that lags behind a Minecraft release can block the upgrade. I replaced them with a small controller outside the game that uses only the server's own commands, so it can't hold back a release.

## Going to sleep

The controller checks each world once a minute after a 10-minute grace period from start-up. A world counts as empty only when it has no game connections and its own player list is empty. Player bots appear in the list without holding a connection, so the second check lets friends keep a world awake with their bots on purpose.

When the idle time runs out, the controller saves the world, checks that it is still empty, sends the server's own stop command and waits for a clean exit. The update system later depends on that clean exit when it treats a stopped world as safe. If the stop is not clean, the controller records a failure.

## The stand-in

A sleeping world is replaced by a tiny read-only container that takes over its network identity. The proxies and firewall rules don't change. The stand-in answers the server list with the world's state and records a wake request when someone tries to join. It also tells the player in plain words: the world was asleep and is starting, join again in about a minute. During maintenance it says the world is being updated, and doesn't wake it.

## After a restart

The controller keeps an "awake" marker while a world runs and removes it only when it puts the world to sleep for being idle. After a host or controller restart, a stopped world that still has its marker must have stopped for some other reason, so the controller starts it once. Worlds kept awake by bots come back, and sleeping worlds stay asleep.

[`examples/on_demand.py`](../examples/on_demand.py) shows these rules.

## Evidence and limits

Verified on 12 December 2026: a join attempt on a sleeping world showed the message and woke it. An idle world stopped with a clean exit, its save confirmed, and its stand-in took over. Returning worlds after a full host reboot is designed and unit-tested, but I have not yet seen it in a real reboot.

[Back to the overview](../README.md)
