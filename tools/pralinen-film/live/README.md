# Live 3D test (Spekulatius)

The Blender models from the film, simplified and with baked textures, drawn live in the browser. The film itself is not changed by this.

Run from the working folder that holds `film/bau.blend`, `final/` and this folder as `live/`:

    python live/backen.py <part>     # ganz h v zimt1 zimt2 zeste1 zeste2 vanille1 vanille2; needs bpy, numpy, xatlas
    python live/splitter.py; python live/lut.py
    python live/packe_live.py        # writes live/seite; needs index.html and the font there
    (cd live && mkdir npm && cd npm && npm i three@0.188 esbuild); bash live/bau.sh
    bash live/vgl.sh 2.15,2.55       # live above, film below

Same two lamps, same colour look (a table exported from Blender) and same movement as the film (`pose40*.json`).

## The whole film live (alle/)

1. `bash live/backalles.sh` bakes every variety and ingredient (`backen2.py`), `python live/tuete_live.py` makes the light bag.
   `python live/packung.py <5|6>` finds how the pralines rest in the bag (its numbers go into `fluege.py` and `huelle.py`). `python live/fluege.py <quer|hoch> <raus|rein> [seed]` searches the flights out of and into the bag (about a minute each); `abstand.py` checks that nobody touches, `clipnah.py` the clip against the film. `gruppe.py` holds the place both marzipans share, `huelle.py` the bag's two shapes. A seed as third argument writes to a file of its own (`flug_…_<seed>.npz`); copy the best one over the name without the number.
2. `python live/packe_alle.py` packs one `.bin` per variety plus `basis.bin` (closed pralines, bag) and the recorded path.
3. `bash live/bau2.sh` bundles `alle.js`. Check with `vgl2.sh` (live above, film below) and `bedien2.js` (visitor test).

### Phones and tablets

`python live/packe_alle.py klein` packs a second, lighter set (`alle/k/`, `szene_k.json`): smaller pictures, about 60 % fewer triangles (`npm/vereinfache.mjs`, needs `meshoptimizer`). `alle.js` picks it on touch devices; `?klein` and `?gross` force one or the other. `panne.js` plays through what goes wrong on real phones (graphics memory taken away, failed downloads, battery saver, address bar, sideways swipes), `tempo.js` compares the drawing time of two versions, `lupe.js` takes close-ups at phone size (look at every ingredient after repacking).
