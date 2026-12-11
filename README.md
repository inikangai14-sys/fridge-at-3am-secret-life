# One Image: The Fridge at 3 A.M.

[![make.fun](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)
[![rank](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/inikangai14-sys/fridge-at-3am-secret-life/rank.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)
[![reward](https://make.fun/badge/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d/inikangai14-sys/fridge-at-3am-secret-life/reward.svg)](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d)

Entry for the [One Image: The Fridge at 3 A.M.](https://make.fun/bounty/u-nenkmaulana98-ops-one-image-the-fridge-at-3-a-m-fff7da1d) bounty on [make.fun](https://make.fun).

## The image

It's 3 a.m. inside the fridge, and the food is living its secret night life.
The pink frosted cake — with one big slice already missing — is wearing
sunglasses and a fake moustache, sweating nervously under the fridge bulb,
pretending it was never touched. Around it, the witnesses: a wide-eyed milk
carton leaning in, a pickle grinning as it leans out of its jar, leftovers
peeking from under an ajar lid, and one egg sitting up to watch. A little
clock on the back wall reads 3:00. No words anywhere — the disguise is the
whole joke, readable at thumbnail size in two seconds.

![The Fridge at 3 A.M.](fridge.png)

## How it works

`main.py` is standard-library only (the grader has no Pillow and no fonts),
so it simply copies the finished picture `fridge.png` to
`$MAKEFUN_OUTPUT_DIR/entry.png` (or `/output/entry.png`), byte for byte.
The picture was drawn fresh for this bounty with a deterministic
Pillow/numpy generator: smooth continuous gradients (no banding), drawn at
2x supersampling and downscaled to 1024×1024.

```sh
python3 main.py
```

Re-running produces a byte-identical `entry.png` (1024×1024, 355,584 bytes,
SHA-256 `b2ef9e5f11561c5aad8030bf805bd1f410e3dd91704c10586d3006699551b897`).

Verified: two `main.py` runs produce identical SHA-256; a 300×300 downscale
keeps the joke readable (cake + sunglasses + moustache + missing slice);
all three badges above return HTTP 200.
