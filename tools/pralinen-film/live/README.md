# Pralinen, live in 3D

A scroll page: the gift bag opens, seven varieties break open one after the other, and six pralines drop back into the bag. Blender models with baked textures, drawn in the browser with three.js. Nothing is loaded from other servers.

The page is `pralinen/index.html` in the repository; below the scene it shows the photos. `alle.js` here is the source of `pralinen/3d/alle.min.js`. The steps below build that file and the meshes, textures and recorded path next to it (`m/`, `k/`, `szene*.json`).

## How it works

- Scrolling sets one number, `t` (0 to 10.65): bag 0 to 1.9, one unit per variety, bag again from 8.9. Everything on screen is worked out from `t`, so it runs backwards just as well.
- Camera, text and pralines follow the path recorded for the rendered film. What opens, flies or turns is worked out live.
- Light: two area lamps with soft shadows and the colour look of the film as a table (`lut.py`). The shadow on the floor is worked out from the positions of the pralines and the clip.
- Phones and tablets get a lighter set (`k/`): smaller pictures, about 60 % fewer triangles. They fetch the varieties only once somebody scrolls: 3.8 MB at the start, 14.7 MB in all (desktop 31 MB). If drawing is slow, the resolution drops a little.
- If the scene cannot start (no JavaScript, no WebGL, failed download), the page shows title and photos (class `ohne`). While the scene loads, a bar shows the progress and a button leads to the photos (`self.laden` in `index.html`).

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
    cp -r live/alle/{alle.min.js,szene.json,szene_k.json,m,k} <repository>/pralinen/3d/

The numbers from `packung.py` go into `fluege.py` and `huelle.py` by hand. A seed writes a flight to a file of its own (`flug_..._<seed>.npz`); copy the best one over the name without the number.

`gruppe.py` holds the place above the bag that both marzipans share, `huelle.py` the closed and the open bag.

## Checking

| Script | Checks |
| --- | --- |
| `abstand.py`, `clipnah.py` | pralines in flight against each other; the gold clip against the film |
| `bedien2.js <WxH[m]> <a\|b\|c\|d>` | what a visitor does: scrolling, turning, play button, keys |
| `panne.js <kontext\|netz\|schwach\|leiste\|finger>` | graphics memory taken away, failed downloads, battery saver, address bar, sideways swipes |
| `ohne.js <prefix>` | the page without JavaScript, WebGL, script or data |
| `ganz.js <prefix> [phone\|desktop]` | data used step by step; pictures of the way from the bag to the photos |
| `laden.js <prefix>` | loading bar on a slow connection: wait, choose the photos, start again |
| `punkte.js <phone\|desktop>` | the dots on the right |
| `tempo.js` | drawing time of two versions |
| `vgl2.sh`, `lupe.js`, `dreh.js`, `fuell.sh` | pictures at chosen moments, close-ups, turned views, all fillings |

The scripts open `/pralinen/` of the repository, or of the folder named in `SEITE` (such as a copy of what the Pages workflow assembles). `?fest` keeps the resolution fixed and opens the test hooks; `?klein` and `?gross` force the light or the full set.

three.js is MIT licensed, see `pralinen/3d/three-license.txt`. Keep that file next to the bundle.

GitHub builds the site twice on every push to `master`: with `.github/workflows/pages.yml` and with its own Jekyll run, which reads `_config.yml`. The later one is served, so both have to keep `pralinen/3d/*.json`.
