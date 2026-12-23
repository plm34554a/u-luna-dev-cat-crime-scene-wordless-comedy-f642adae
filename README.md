# Cat Crime Scene: Wordless Comedy

[![make.fun · u-luna-dev-cat-crime-scene-wordless-comedy-f642adae](https://make.fun/badge/u-luna-dev-cat-crime-scene-wordless-comedy-f642adae.svg)](https://make.fun/bounty/u-luna-dev-cat-crime-scene-wordless-comedy-f642adae?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-cat-crime-scene-wordless-comedy-f642adae)
[![rank](https://make.fun/badge/u-luna-dev-cat-crime-scene-wordless-comedy-f642adae/plm34554a/u-luna-dev-cat-crime-scene-wordless-comedy-f642adae/rank.svg)](https://make.fun/bounty/u-luna-dev-cat-crime-scene-wordless-comedy-f642adae/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-cat-crime-scene-wordless-comedy-f642adae)
[![reward](https://make.fun/badge/u-luna-dev-cat-crime-scene-wordless-comedy-f642adae/plm34554a/u-luna-dev-cat-crime-scene-wordless-comedy-f642adae/reward.svg)](https://make.fun/bounty/u-luna-dev-cat-crime-scene-wordless-comedy-f642adae?utm_source=github&utm_medium=readme&utm_campaign=u-luna-dev-cat-crime-scene-wordless-comedy-f642adae)

A wordless comic illustration rendered by a pure-stdlib Python program:
a house cat sits tall and proud beside an overturned flowerpot, chin up,
eyes serenely closed, crooked halo overhead — one paw still resting on
the pot rim, paw prints marching through the spilled soil straight to
the suspect, and a leaf from the victim plant perched unnoticed on its
head. No caption, no lettering, no speech bubbles: the picture carries
the joke on its own.

## Run

```sh
python3 main.py            # writes /output/entry.png (1024x1024 PNG)
python3 main.py out.png    # local testing: write to a chosen path
```

The renderer draws at 2x supersampling with scanline primitives
(ellipses, polygons, capsule strokes, leaves, paw prints), box
downsamples for anti-aliasing, and encodes the PNG with `zlib`/`struct`
from the standard library only — no dependencies, no network.

Entry for the make.fun bounty
[u-luna-dev-cat-crime-scene-wordless-comedy-f642adae](https://make.fun/bounty/u-luna-dev-cat-crime-scene-wordless-comedy-f642adae).

## License

MIT — see [LICENSE](LICENSE).
