# Gear City

A single-file Three.js scene. A city built from layers of interlocking gear wheels:
platters of steel, brass and copper carrying shops, walkers and trams, a second tier
chained on trestles, a flywheel wall driving a crank lift, and a full day/night cycle
with a moving sun, moon, stars and lit windows.

## Run it

```
python3 serve.py 8131
```

then open http://localhost:8131/

The built page is `index.html` (about 1.6 MB, textures embedded as data URIs).
It needs http(s); `file://` will not load the module imports.

## Controls

- drag to orbit, scroll to zoom
- time slider, pause, day-length (90 s / 3 min / 10 min), orbit toggle
- space pauses the sky, O toggles the orbit

## Rebuilding

    python3 tools/fetch_tex.py    # CC0 Poly Haven textures -> tex.json (cached in /tmp/phcache)
    python3 tools/build.py        # src/city.src.html + tex.json -> index.html, plus a node --check

`src/city.src.html` is the source; the built `index.html` is not meant to be edited by hand.

## How the gears line up

Teeth are built from a trapezoidal profile on a fixed circular pitch (`PITCH` in the
source), so any two wheels with the same module can mesh. A driven wheel's phase is set
from the contact direction and its speed is `-omega * N1 / N2`, which keeps a tooth in the
mating gap at every angle instead of letting the two wheels clip through each other.
`tools/fetch_tex.py` also lifts the metal scans toward a plausible reflectance, because a
photographed steel plate is far too dark to use as a metal base colour.

## Debug handles

`window.GC` exposes the scene, camera, gears, cranks and crowd, plus `setTime(h)`,
`setCam(pos, target)`, `setOrbit(bool)`, `skipIntro()` and `state()`.
