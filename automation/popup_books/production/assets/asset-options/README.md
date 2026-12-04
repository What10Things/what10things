# Direct an illustration for one shot

Write down what the viewer must **see happen**. Request options, inspect the pictures beside the line of narration, then select the one that shows the action most clearly. The same interface works for bank artwork and a fresh commission. The episode producer makes the choice.

## Find a picture in the bank

Run these examples from `automation/popup_books` with the renderer's locked Node dependencies installed. Set `EP` to the episode directory for the production you are directing. For a private trial, the following creates a temporary episode directory.

```sh
CLI=production/assets/asset-options/cli.mjs
EP=$(mktemp -d)
cat > "$EP/upwelling.json" <<'JSON'
{
  "id": "water-rises",
  "kind": "scene",
  "query": "coastal upwelling",
  "action": "Show deeper water rising near the coast to replace surface water carried offshore.",
  "mustShow": ["coast", "rising water"],
  "directions": [
    "Cut across the shelf to show where the deep water starts.",
    "Widen to make the seaward movement of the surface water legible.",
    "Frame the upward return against the slope and keep captions clear."
  ]
}
JSON
node "$CLI" request "$EP" "$EP/upwelling.json" > "$EP/review.json"
node "$CLI" show "$EP" water-rises
```

`id` is a stable request name for the shot. `kind` is `scene` for a portrait plate or `cutout` for a transparent foreground. Use `queries` for alternative search phrases and `minWidth` and `minHeight` for required pixel dimensions. `mustShow` records the visible evidence to check. The optional three `directions` describe visibly different approaches that would work with the same line.

| Returned `status` | Director's next action |
| --- | --- |
| `review-bank` | Open `sheet` and compare the offered `candidates`. Check the state of the subject, viewpoint and caption clearance. |
| `needs-artwork` | Give the brief and returned `directions` to the active artist or local generator, then submit its designs. |
| `review-generated` | Inspect the new sheet. Check each option against the same narrative action and the episode's sources. |
| `selected` | Use this request's `id` on the shot. `selection` records the chosen candidate and the editorial reason. |

The `sheet` path is relative to `EP/asset-choices/<id>/`. For example, the upwelling sheet is at `"$EP/asset-choices/water-rises/$(node -p 'require(process.argv[1]).sheet' "$EP/review.json")"`. Keep the JSON and the rendered sheet together when the reviewer and the renderer use different workers.

For the upwelling example, a shelf profile establishes the place, an offshore flow shows the first movement, and a rising plume shows the result. Read the returned labels *and inspect the pictures*. A beautiful view of the coast can leave the spoken claim entirely unillustrated.

For example, after confirming the view labelled “Deeper water rises to replace it” on this contact sheet, select it by its returned ID and revision. If the result differs, use the label of the candidate you actually reviewed.

```sh
CANDIDATE=$(node -e 'const j=require(process.argv[1]); const c=j.candidates.find(c=>/deeper water rises/i.test(c.label)); if (!c) process.exit(1); process.stdout.write(c.id)' "$EP/review.json")
REVISION=$(node -p 'require(process.argv[1]).revision' "$EP/review.json")
node "$CLI" choose "$EP" water-rises "$CANDIDATE" --revision "$REVISION" \
  --reason 'The rising flow is visible beside the slope above the caption area.'
```

## Commission something the search cannot supply

The request can name an arbitrary subject. For example, a mystery story might need **a thin line of light under a closed pantry door, seen from the unlit side**. Make the identity `pantry-threshold`, set `kind` to `scene`, and make that sentence the visual action. Save the brief alongside the first as `pantry.json`.

```sh
cat > "$EP/pantry.json" <<'JSON'
{
  "id": "pantry-threshold",
  "kind": "scene",
  "query": "closed pantry door with light leaking underneath",
  "action": "Draw a thin line of warm light escaping beneath the closed door on the unlit side.",
  "mustShow": ["closed door", "unbroken line of light underneath"],
  "directions": [
    "Floor-level wide shot down a dark tiled corridor, with the glowing threshold in the upper half.",
    "Straight-on close-up of the lower panels and the narrow, horizontal line of light.",
    "Oblique view across worn floorboards, with a sliver of light and its reflection aligned."
  ]
}
JSON
node "$CLI" request "$EP" "$EP/pantry.json" > "$EP/pantry-review.json"
```

If the bank returns unsuitable matches, explain the visual failure and request fresh artwork. A supported local recipe can immediately return three pictures. For example, a lighthouse lens brief can produce a headland wide shot, a close-up inside the lantern room and a section through the lens. If the first reply already asks for artwork, pass the original brief and the three returned directions straight to the artist.

```sh
node "$CLI" request "$EP" "$EP/pantry.json" \
  --reject 'The proposed interiors have open doors. The closed threshold is the clue.'
```

A producer with drawing capability, including Claude where already available, can author three original, self-contained SVGs for this particular brief. It can also draw the three SVG strings directly into a bundle. A local image generator can provide original PNG or WebP files. Produce actual art for all three views and inspect each one before the handoff. A typical `pantry-designs.json` placed beside the three original drawings looks like this.

```json
{
  "designs": [
    {"label": "Across the tiles", "view": "Floor-level corridor wide", "file": "pantry-corridor.svg"},
    {"label": "The closed threshold", "view": "Straight-on panel close-up", "file": "pantry-close.svg"},
    {"label": "Light on the boards", "view": "Oblique floor reflection", "file": "pantry-boards.svg"}
  ]
}
```

For inline artwork, replace each `file` with an `svg` string containing the complete drawing. Paths in `file` are relative to the bundle. A scene fills its portrait canvas. A cutout has transparent margins. Use original work and record the actual `source`, `license` and any `source_url` on each design. Keep the three options meaningfully different in composition or explanatory approach. Changing a background colour gives the director little to compare.

```sh
node "$CLI" request "$EP" "$EP/pantry.json" --designs "$EP/pantry-designs.json" > "$EP/pantry-review.json"
node "$CLI" show "$EP" pantry-threshold
```

On the three-up sheet, check that the door is visibly shut in every candidate. Check how wide the light looks at phone size and whether captions cover it. If the straight-on close-up is the clearest, call `choose` with that candidate's `id`, the current `revision` and a reason such as “The whole slit stays visible while the speaker describes it.”

`dataClass` defaults to `local`. For an already public, cleared subject, the producer can explicitly add `"dataClass": "public"` to the initial brief. This makes the existing Mainbuyer2 free-only text-to-drawing route eligible when a local CPU recipe lacks coverage. For a local-only subject or an unavailable service, the active producer can still supply an original design bundle. External photographs and archive footage have separate item-level rights and credit checks. [Archive media workflow](../../archive-media.md)

## Revise, recover and reuse

When a generated batch misses the brief, call `show` for its **current** `revision`. Send that exact opaque string with the rejection. Submit newly authored artwork for the next review. Keep the request and its original brief under the same `id`.

```sh
node "$CLI" show "$EP" pantry-threshold > "$EP/pantry-current.json"
REVISION=$(node -p 'require(process.argv[1]).revision' "$EP/pantry-current.json")
node "$CLI" request "$EP" "$EP/pantry.json" --retry "$REVISION" --designs "$EP/pantry-redrawn.json" \
  --reject 'All three leave the door ajar. Close it and place the light beneath the sill.'
```

If a concurrent reviewer has changed the revision, read `show` again and inspect the current pictures before choosing or retrying. A scheduler resuming after an interruption can use `show` to find the pending review or recover the recorded selection.

A full-frame scene needs only the selected request's **id** on the illustration shot. This is an example entry within `direction.json`. The `at` address and `line` must match that episode's real dialogue. Include its verified claim URL in both the shot and `episode.sources`.

```json
{
  "id": "see-water-rise",
  "at": [2, 0],
  "line": "Deeper water rises to take its place.",
  "kind": "illustration",
  "illustration": "asset-only",
  "assetChoice": "water-rises",
  "beat": "payoff",
  "action": "Hold on the rising water at the coast as the speaker explains its origin.",
  "sources": ["https://oceanservice.noaa.gov/facts/upwelling.html"]
}
```

For a cutout or an animated composition, keep `kind: "illustration"`, place the selected request id in `assetChoice` and omit `illustration`. In the episode's `shots.mjs`, draw the selected asset on the supplied canvas after painting the setting. The director checks that the shot actually used it.

```js
export function renderShot(g, id, progress, {assetChoice}) {
  if (id !== 'reveal-the-key') return false;
  g.fillStyle = '#253442';
  g.fillRect(0, 0, 480, 854);
  assetChoice.draw(g, 100, 150 - Math.min(progress * 2, 1) * 12, 280, 280);
  return true;
}
```

Reuse the same `assetChoice` on another shot when the drawing still supports the line. A new shot id can frame a different detail. If the shot id itself repeats, use the director's `callback` field to explain what the audience now learns. Inspect both the master and Short with captions visible.

Choosing fresh artwork also saves its file and credit record in `production/assets/bank/commissioned/` under a content-derived ID. Later episodes can find it through an ordinary bank search. Commit that new entry and the episode's `asset-choices/<id>/` directory together on the episode draft branch so the rendering worker and later producers receive them. The other options stay with the requesting episode.

## Call it from the producer

An n8n Execute Command node can run the same CLI on the worker that holds the episode files. Use controlled paths and an argument array when launching it from JavaScript. Put narrative text in the brief JSON. A successful CLI call writes one JSON object to stdout. Parse `status` to decide whether to review, commission, retry or render. A nonzero exit puts an error object on stderr. The same status and candidate IDs are available to in-process Node callers.

```js
import {requestAssetOptions, getAssetRequest, chooseAssetOption} from './production/assets/asset-options/store.mjs';

const review = await requestAssetOptions(episodeDir, brief);
const current = await getAssetRequest(episodeDir, review.id);
// The producer has opened current.sheet and identified reviewedCandidateId.
const chosen = await chooseAssetOption(episodeDir, current.id, {
  candidateId: reviewedCandidateId,
  revision: current.revision,
  reason: 'The visible flow turns upward before it meets the coast.'
});
```

## Request artwork on Mainbuyer2

From a draft based on the current default branch, create an `asset-options/<slug>` branch and commit the artwork request as `automation/popup_books/asset-request.json`. Put the normal brief under `brief`. Include a `rejectReason` when the director has inspected the bank and can say why its matches fall short. For a subject already cleared for the free router, set `brief.dataClass` to `public`. An example request is:

```json
{
  "brief": {
    "id": "bellows-focus",
    "kind": "cutout",
    "query": "antique folding bellows camera ground glass",
    "action": "Show how the lens board moves on the rails while the ground glass stays at the rear.",
    "mustShow": ["pleated bellows", "lens board", "rear focusing screen"],
    "dataClass": "public"
  }
}
```

Pushing the request signals **Prepare director asset options on ARM**, which reads the exact request commit and runs the production code from the default branch. The same worker can be dispatched from the default branch with a request branch as its input.

Download the worker artifact `director-asset-options-<run-id>-<attempt>`. Check its `receipt.json` for the request commit, status, revision and artwork digests. Copy the returned `asset-choices/<id>/` directory into the episode, inspect the sheet and use `choose` as above. A `needs-artwork` receipt carries the brief back to the active producer. Supply three original drawings through `--designs` and continue the review. The call does not select a winner or publish an episode. Revisions on a request branch can reuse a job receipt; check the request digest before adopting the result.
