# Pralinen, live in 3D

A scroll page: the gift bag opens, seven varieties break open one after the other, and six pralines drop back into the bag. Blender models with baked textures, drawn in the browser with three.js. Nothing is loaded from other servers.

`alle/index.html` is the page, `alle.js` its source. The meshes, textures and the recorded path (`alle/m`, `alle/k`, `szene*.json`) are built by the steps below and are not kept here.

## How it works

- Scrolling sets one number, `t` (0 to 10.65): bag 0 to 1.9, one unit per variety, bag again from 8.9. Everything on screen is worked out from `t`, so it runs backwards just as well.
- Camera, text and pralines follow the path recorded for the rendered film. What opens, flies or turns is worked out live.
- Light: two area lamps with soft shadows and the colour look of the film as a table (`lut.py`). The shadow on the floor is worked out from the positions of the pralines and the clip.
- Phones and tablets get a lighter set (`k/`): smaller pictures, about 60 % fewer triangles. If drawing is slow, the resolution drops a little.
- If the scene cannot start (no JavaScript, no WebGL, failed download), the page shows its words as a normal page (class `ohne`).

Names in the code are German, comments English: `quer`/`hoch` landscape/portrait, `Sorte` variety, `Tüte` bag, `zu` ingredients around a praline, `h`/`v` its two halves, `bahn` path, `klein` the light set.

## Building

Run from a working folder that holds `film/bau.blend` and `film/pose40*.json` (see `../README.md`), `final/*_spur.json` and this folder as `live/`. Needs Python 3.13 with `bpy numpy scipy pillow xatlas`, and Node.

    (mkdir -p live/npm && cd live/npm && npm i three@0.188 esbuild meshoptimizer)
    bash live/backalles.sh                              # bake all parts (hours)
    python live/splitter.py; python live/lut.py; python live/tuete_live.py
    python live/packung.py 5; python live/packung.py 6  # how the pralines rest in the bag, at the start and at the end
    python live/fluege.py <quer|hoch> <raus|rein> [seed]  # flights out of and into the bag, about a minute each
    python live/packe_alle.py; python live/packe_alle.py klein
    bash live/bau2.sh                                   # alle.js to alle/alle.min.js

The numbers from `packung.py` go into `fluege.py` and `huelle.py` by hand. A seed writes a flight to a file of its own (`flug_..._<seed>.npz`); copy the best one over the name without the number.

`gruppe.py` holds the place above the bag that both marzipans share, `huelle.py` the closed and the open bag.

## Checking

| Script | Checks |
| --- | --- |
| `abstand.py`, `clipnah.py` | pralines in flight against each other; the gold clip against the film |
| `bedien2.js <WxH[m]> <a\|b\|c\|d>` | what a visitor does: scrolling, turning, play button, keys |
| `panne.js <kontext\|netz\|schwach\|leiste\|finger>` | graphics memory taken away, failed downloads, battery saver, address bar, sideways swipes |
| `ohne.js <prefix>` | the page without JavaScript, WebGL, script or data |
| `punkte.js <phone\|desktop>` | the dots on the right |
| `tempo.js` | drawing time of two versions |
| `vgl2.sh`, `lupe.js`, `dreh.js`, `fuell.sh` | pictures at chosen moments, close-ups, turned views, all fillings |

`?fest` keeps the resolution fixed and opens the test hooks; `?klein` and `?gross` force the light or the full set.

three.js is MIT licensed, see `alle/three-license.txt`. Keep that file next to the bundle.
