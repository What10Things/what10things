# What10Things visual asset bank

Every entry in [the catalogue](index.json) points to a ready-to-use file in [art](art). A `scene` fills the portrait frame. A `cutout` has transparency. Each record includes a stable ID, title, search terms, subject group, dimensions, origin, credit, rights and file digest.

From the book renderer directory, search for an asset by subject or action.

```sh
node --input-type=module -e "import {searchAssets} from './production/assets/bank/bank.mjs'; console.table(searchAssets('ambulance').map(({id,title,kind})=>({id,title,kind})))"
```

## Use a setting and an action

In `automation/popup_books/episodes/<slug>/shots.mjs`, preload the episode’s chosen IDs at module scope. The renderer waits for this module before drawing frames. The separate cover renderer reads a self-contained `art.mjs`.

```js
import {preloadAssets, draw} from '../../production/assets/bank/bank.mjs';

await preloadAssets(['place-hospital', 'transport-ambulance'], {maxEdge: 1280});

export function renderShot(g, id, progress) {
  if (id !== 'ambulance-arrives') return false;
  draw(g, 'place-hospital', 0, 0, 480, 854, {fit: 'cover'});
  const arrival = 1 - (1 - Math.min(1, progress / 0.8)) ** 3;
  draw(g, 'transport-ambulance', -260 + 342 * arrival, 363, 240, 240);
  return true;
}
```

Author the matching cue in `direction.json`. Check the plate and road before selecting exact coordinates. Scale assets to the subjects around them. A person standing beside a vehicle shares its ground plane and perspective. Compose the key action above the caption band. A painted establishing view can provide atmosphere before a close-up shows the decisive action.

`searchAssets(query, {kind, category, limit})` searches metadata offline. `preloadAssets` rasterises only the selected images, once per working set. `draw` preserves the aspect ratio and optionally crops with `fit: 'cover'`. Preloading replaces the working set. Each group must fit within 96 assets and 160 MiB decoded. Choose a raster resolution suited to the object’s on-screen size. Move cached pictures during a shot.

## Credits and extensions

[CREDITS.md](CREDITS.md) identifies the artists, source collections and terms. The catalogue links individual rendered objects to their originating collections. For an actual museum photograph or historical film, use the [archive workflow](../../archive-media.md). The bank pictures are illustrations.

The [preparation tools](../../../../asset_studio) verify the source meshes and record the inventory before rendering. The daily worker loads the completed artwork directly. Add a new subject or pose with its own ID and reviewed picture. Build the expanded collection on `asset-build/visual-library`, then check the ARM worker result before promotion.
