# Hamster vs. Croissant: The Wordless Rescue

A wordless comedy image: a tiny, determined hamster straining to drag an
enormous bakery croissant across a cozy kitchen counter — a dramatic
rescue/steal mission told entirely in pictures. No speech, captions, or
lettering anywhere.

The scene is drawn procedurally in Python (Pillow): the hamster leans into a
rope looped around the croissant's tip, cheek pouches bulging, sweat flying,
tiny paw prints trailing through spilled flour, crumbs and scrape marks
behind the prize, a small summit flag planted on top of the croissant, and a
towering mug and jam jar nearby to sell the scale.

## How to run

```sh
python3 main.py
```

This writes `entry.png` (1024×1024) to `$MAKEFUN_OUTPUT_DIR` if that
environment variable is set, otherwise to `/output`.

## Tests

```sh
python3 test_main.py
```

Runs `main.py` into a temporary output directory and checks that
`entry.png` exists, is a valid PNG, is at most 1024×1024 pixels, and is at
most 1 MiB.
