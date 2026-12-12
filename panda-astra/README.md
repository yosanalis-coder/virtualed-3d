# Panda Astra — Remotion short

12-second, 1920×1080, 30 fps cinematic animation: a chubby panda in a golden-hour kitchen
pushes a glass of water off the table; the slow-motion splash spreads across a rug and
reveals the title **“GPT-6.3 Astra”**.

Final render: [`exports/panda-astra.mp4`](exports/panda-astra.mp4) (H.264 + AAC stereo).

## Storyboard → code

| Time | Shot | Where |
| --- | --- | --- |
| 0–2 s | Wide shot, panda looks at camera, blinks, ear wiggle | `pandaState()` in `src/PandaAstra/timeline.ts` |
| 2–5 s | Panda stands and waddles toward the glass | `WALK_START`–`WALK_END` |
| 5–8 s | Mischievous glance, paw raised, slow push to the edge | `glassState()` push + tip phases |
| 8–10 s | Real-gravity fall at 30 % speed, shatter, crown splash, droplets | `glassState()`, `shards()`, `splashDrops()` |
| 10–12 s | Camera tilts down, water flows over the rug and reveals the title | `Rug.tsx` (gooey metaball puddle used as a mask) |

- **Camera**: monotone cubic spline through keyframes + handheld drift + impact shake (`camera()`).
- **Depth of field**: background / floor / table / FX are separate layers with per-shot blur (`dof()`).
- **Lighting**: window sun, god rays, dust motes, bokeh, warm grade, vignette, film grain (`Light.tsx`).
- **Physics**: 1 m ≈ 1400 px, g = 9.81 m/s², bouncing shards and ballistic droplets simulated deterministically per frame.

## Sound

All SFX are synthesized procedurally (no external assets) by `scripts/generate-sfx.mjs` into
`public/sfx/`: soft footsteps, glass sliding, slow-mo whoosh, glass breaking, water splash, drips,
title shimmer, blink blips, room tone. Mixed in `src/PandaAstra/Sound.tsx`.

## Commands

```bash
npm i
npm run sfx        # (re)generate the sound effects
npm run dev        # Remotion Studio preview
npm run render     # -> out/panda-astra.mp4
```

If Remotion can't download its headless Chrome (offline/sandboxed machines), point it at a local one:

```bash
REMOTION_BROWSER=/path/to/chrome-headless-shell npm run render
```

The title font (Fredoka Bold, SIL Open Font License) is bundled in `public/fonts/` so rendering works offline.
