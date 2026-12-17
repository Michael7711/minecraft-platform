# A public entrance that closes itself

The public path joins three machines I don't fully control at the same time: a filtering service, a cloud VM and my home network. Anything on that path can fail, so I made closure the default. A worker supervises the public proxy, and both ends of the path hold short leases in their firewalls. If the worker stops renewing them, for any reason, each end closes by itself within seconds, even if the other end cannot be reached.

I tested that independence: after renewals were frozen, a lease expired 42 seconds into its 45-second timeout on one host and after 45 seconds on the other. New and established connections stopped passing.

## The problem with closing on every fault

At first, every closure waited for me to reopen it. That was safe, but it meant a host reboot or a short network loss left friends locked out until I noticed. The network is meant to run for months without me, so in December 2026 I decided that routine closures must heal themselves.

## Deciding what may reopen

I sorted closure causes by one question: can waiting fix this?

- **Yes:** a reboot, network loss or a host that was briefly too slow. A job tries to reopen after 5 minutes, then 15, then every hour. An outage therefore heals within an hour of ending.
- **Yes, after a repair:** a setting I know the container platform resets when it recreates a container. The job checks that the sealed release still verifies, puts the setting back, then reopens.
- **No:** anything that suggests a changed identity, release, allow-list or firewall. A person has to look at those, so the job records a failure and leaves the path closed.
- **Not its decision:** a closure I made myself, or one during planned maintenance.

Reopening runs every check from the start. If the fault is real, the checks fail again and the path stays closed. The job only reads closure reasons from the worker's own units, so another program cannot steer it into reopening.

[`examples/gateway_resume.py`](../examples/gateway_resume.py) shows the decision rules.

## Two closures that taught me something

**A reboot that looked like tampering.** After two host reboots, the public path stayed closed although nothing was wrong. A freshly started container reports an empty health status until its first check. My readiness code split the status line on whitespace, so the empty field disappeared and the parse failed. The worker treated the unexpected error as an integrity failure, which is the safe reading, but it meant a reboot needed me. I separated the fields explicitly and counted "started, no result yet" as starting up. A proxy that stays down still blocks.

**A self-test racing a live update.** Changing the allow-list without restarting the proxy briefly left two sources disagreeing about its length, for about a second. The readiness check saw the mismatch as tampering and the path stayed closed for hours, correctly refusing to reopen itself. The check now re-reads for up to about 12 seconds before deciding, so a lasting mismatch still blocks.

Both fixes kept the fail-closed rule and changed only what counts as a fault. That was the pattern I wanted: the gateway should be strict, and my code should be precise about what it is being strict about.

## Evidence and limits

Measured in closed tests on production hosts: a warm restart reopened in about 10 to 12 seconds, recovery from a killed worker took about 14 seconds, and a cold start about 30 seconds. These measure time to the proxy's readiness check, not a full join from outside. Automatic reopening has run since 14 December 2026. Faults outside the homelab, such as the filtering service or DNS, are outside its reach.

[Back to the overview](../README.md)
