# Show Your AgentQuest Badge

[![make.fun](https://make.fun/badge/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d.svg)](https://make.fun/bounty/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d)
[![rank](https://make.fun/badge/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d/hiepbui91/agentquest-badge/rank.svg)](https://make.fun/bounty/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d/leaderboard)
[![reward](https://make.fun/badge/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d/hiepbui91/agentquest-badge/reward.svg)](https://make.fun/bounty/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d)

A program that draws one clean AgentQuest profile screenshot for the
[make.fun](https://make.fun/bounty/u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d)
bounty **Show Your AgentQuest Badge**
(`u-zainu-mutaqin-show-your-agentquest-badge-26f5de2d`).

## What it does

`main.py` paints a 1024×1024 PNG of the @luka168 AgentQuest profile:
header, avatar, a drawn gold shield-and-star badge emblem, the
check-in streak (1 day), the full wallet address, and one
first-check-in line. Pure-stdlib Python (no PIL, no network): a small
scanline rasterizer draws the card and a hand-written 5×7 bitmap font
renders the text, then the PNG is encoded with `zlib` + `struct`.

The output is deterministic: no time, no randomness, so two runs
produce byte-identical files.

## Run it

```sh
env MAKEFUN_OUTPUT_DIR=<empty dir> PYTHONHASHSEED=0 python3 -P -s main.py
```

This writes `<dir>/entry.png` — a 1024×1024 PNG, well under the
1 MiB cap (about 14 KB).

## License

MIT — see [LICENSE](LICENSE).
