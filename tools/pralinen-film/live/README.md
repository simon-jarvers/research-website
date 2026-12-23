# Live 3D test (Spekulatius)

The Blender models from the film, simplified and with baked textures, drawn live in the browser. The film itself is not changed by this.

Run from the working folder that holds `film/bau.blend`, `final/` and this folder as `live/`:

    python live/backen.py <part>     # ganz h v zimt1 zimt2 zeste1 zeste2 vanille1 vanille2; needs bpy, numpy, xatlas
    python live/splitter.py; python live/lut.py
    python live/packe_live.py        # writes live/seite; needs index.html and the font there
    (cd live && mkdir npm && cd npm && npm i three@0.188 esbuild); bash live/bau.sh
    bash live/vgl.sh 2.15,2.55       # live above, film below

Same two lamps, same colour look (a table exported from Blender) and same movement as the film (`pose40*.json`).
