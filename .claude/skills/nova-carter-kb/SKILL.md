---
name: nova-carter-kb
description: Use and extend the Nova Carter knowledge base under docs/kb/nova-carter/. Use when the user asks a factual question about Nova Carter / Nova Orin Developer Kit (hardware, IPs, LED semantics, JetPack compatibility, packages), or asks to add researched material to the KB.
---

# Nova Carter knowledge base

Location: `docs/kb/nova-carter/`

| File | Covers |
|---|---|
| `README.md` | Index + quick facts card |
| `hardware.md` | Compute, sensors, base, power, LEDs, E-Stop, IO panel |
| `network.md` | Interface plan, device IPs, PTP, RPLIDAR factory IPs |
| `software-stack.md` | JetPack/L4T, nova-orin-init, Isaac ROS, nova_carter repo, bringup image, launch args, topics/mux |
| `jetpack-compat.md` | Which JetPack ↔ Isaac ROS ↔ nova-orin-init versions line up |
| `setup-order.md` | Official order of steps and how Carterinit stages map to them |
| `troubleshooting.md` | Symptom → cause → fix, with forum sources |
| `sources.md` | Every URL used, with the date it was consulted |

## Answering questions

1. Open the relevant file; quote the fact and its source line.
2. If the KB does not contain it, search the web (NVIDIA Isaac ROS docs `https://nvidia-isaac-ros.github.io/v/release-3.2/robots/nova_carter/`, the `NVIDIA-ISAAC-ROS/nova_carter` GitHub repo, `forums.developer.nvidia.com` tag Isaac ROS, Segway manual `https://robotics.segway.com/download/`), then **add it to the KB** with the URL and date before answering.
3. Mark uncertainty explicitly (`unverified`, `per forum thread …`) rather than presenting guesses as facts.

## Adding material (rules)

- One fact per bullet; put the source reference at the end: `[S7]` pointing at `sources.md`.
- Prefer live runtime facts > docs > forum posts; note conflicts instead of silently picking one.
- Commands in fenced blocks, exactly as they should be typed on the robot.
- Keep the KB in English (code/identifiers stay as-is); the owner reads both.
- Update `sources.md` whenever a new URL is used; add the date consulted (YYYY-MM-DD).
- Never add proxy, mirror or internal (`urm.nvidia.com`) instructions as recommendations — only as "this is the documented-but-wrong path" with the public alternative.

## Relating KB to code

When a KB fact changes what the installer should do (IP, path, version pin), change the code constant in the same task and record the fact here; open a note in `setup-order.md` if the stage order is affected.
