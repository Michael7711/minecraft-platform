# Minecraft platform

I run a self-hosted Minecraft network for a small group of friends: an always-on lobby and several game worlds on one virtual machine in my homelab. It is open from the internet as well as a private VPN, updates itself and runs without anyone watching it. This repository explains how I built it to fail safely, and what I learned while running it.

[Homelab portfolio](https://github.com/Michael7711/homelab-portfolio) · [Personal portfolio](https://michael7711.github.io/) · [GitHub profile](https://github.com/Michael7711)

## Architecture

```mermaid
flowchart LR
    Internet["Players on the internet"]
    Friends["Players on the private VPN"]
    subgraph Edge["Public path"]
        Filter["DDoS-filtering service"]
        Relay["Cloud relay VM"]
    end
    subgraph Home["Homelab VM · Docker"]
        Public["Public proxy<br/>read-only, allow-listed players"]
        Private["Private proxy"]
        Worlds["Lobby and game worlds<br/>one isolated container each"]
    end
    Storage["Storage host<br/>frequent snapshots"]
    Offsite["Separate backup server<br/>daily copy"]
    Internet --> Filter --> Relay -->|overlay network| Public
    Friends --> Private
    Public --> Worlds
    Private --> Worlds
    Storage -. snapshots .-> Worlds
    Storage -. daily copy .-> Offsite
```

Players reach the game through one of two [Velocity](https://papermc.io/software/velocity) proxies. The public path passes a filtering service and a cloud relay before it reaches the homelab, so the home connection is never published. Each world runs in its own container. The worlds can talk to the proxies but not to each other, the internet or the host. The diagram shows roles rather than a network map. Products, addresses and the exact path are left out on purpose.

## Design topics

- [Defence in depth](docs/architecture.md) — The two entry paths, how worlds are isolated, and the threat model I use: a friend who knows what they are doing.
- [A public entrance that closes itself](docs/fail-closed-gateway.md) — Any fault closes the public path. Routine faults reopen it automatically and suspicious ones wait for me. Two outages that taught me where the line goes.
- [Worlds that sleep when nobody is on](docs/on-demand-worlds.md) — Idle worlds stop cleanly and a small stand-in wakes them when someone tries to join. No game mod involved, so it never holds back an upgrade.
- [Unattended updates, rehearsed first](docs/rehearsed-updates.md) — Each release runs in an isolated lab against synthetic worlds before it may reach production, one world at a time, with a checkpoint first.
- [Snapshots and in-game rollback](docs/snapshots-rollback.md) — Saving before every snapshot, letting admins roll a world back from inside the game, and keeping the off-site chain intact.

## Examples

[`examples/`](examples) holds three small Python modules I wrote for this case study. They show the decision rules for sleeping worlds, reopening the public entrance and choosing rollback points. They are not the production code, which also handles locking, logging and failure records. Run their tests with Python 3.11 or later:

```sh
python3 -m unittest discover -s tests -t .
```

The expected result is `OK` with 19 tests.

## Evidence and limits

The production code lives in a private repository with about 25,000 lines of Python and tests. On 17 December 2026 its offline suite ran 424 tests, all passing, with 6 skipped. Each design page says what has been observed in production and what is still unproven.

## Scope

This is a curated case study, not a deployment guide. Hostnames, addresses, providers, ports, schedules, resource limits, player data and access configuration are intentionally omitted, and so are details of open security findings. The server address is not published.

## Licence

Original documentation, diagrams and example code are available under the [MIT licence](LICENSE). Minecraft is a trademark of Mojang Synergies AB. This project is not affiliated with Mojang or Microsoft.
