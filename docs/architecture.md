# Defence in depth

The network serves a small group of friends. Everyone who can join is on an allow-list, so the threat I design against is not an anonymous attacker but an allowed player who knows what they are doing. What can they reach from inside the game, or from the network they connect through? Anyone else should fail at the first layer.

## Two entry paths

Friends on my private VPN connect to a private proxy. Everyone else uses the public path: a DDoS-filtering service, then a small cloud VM that relays traffic over an overlay network to a separate public proxy in the homelab. The home connection never accepts game traffic directly.

The two proxies route the same worlds, but I treat them differently:

- The public proxy runs from a sealed, read-only release. It admits only players on its allow-list, checked by account ID rather than by name. Its container cannot write to its own files and has a process limit.
- Before the public proxy starts, it checks that its release, its allow-list and both hosts' firewall rules match what I approved. Any mismatch keeps the public path closed. See [a public entrance that closes itself](fail-closed-gateway.md).
- Voice chat is available only on the private path.

## Isolated worlds

Each world runs in its own unprivileged container with no added capabilities and its own CPU and memory limit. One overloaded world slows only itself. Firewall rules on the virtual machine allow the game connection from proxy to world and nothing else. The worlds cannot reach each other, the internet, the host's management services or the backup systems. A watchdog checks that the loaded rules still match their reviewed fingerprints.

I verified this layout in a disposable copy rather than on production. Synthetic listeners took the addresses of the real worlds and proxies, with the production rule set loaded. Then 96 packet checks, covering the worlds that existed at the time, confirmed that each permitted path worked and each forbidden one did not.

## Players and permissions

One access list decides which friend groups may join which worlds. A single command applies it everywhere: each world's allow-list, the public proxy's admission list and who may wake a sleeping world. Operator rights come from that list, so there is no second place to forget about.

In-game features are reviewed with the same threat model. In December 2026 I reviewed the network as if a whitelisted friend were the attacker. A scripting command turned out to be broader for ordinary players than I had intended. It could have reached an internal queue of the player-bot feature. I restricted it in the central rules file that every world loads and made the feature's internal functions private. Players kept the feature.

## What this does not cover

This page covers the game platform. The hypervisor, the cloud VM's host hardening and the provider accounts are separate work, and I am not describing them here.

[Back to the overview](../README.md)
