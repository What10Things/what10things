# What10Things illustration cabinet

The modules draw original artwork into the existing book renderer's Canvas 2D context. They need no external images, font downloads or model calls. The book defines the coordinate system as 480 × 854 and handles the final resolution separately. Draw subject labels and action above the shared caption band. Use the actual rendered captions to check clearance.

## Search the production asset bank

The [visual bank](bank/README.md) ships ready-made scenes and transparent foregrounds with this checkout. Search for the action as well as the noun, such as a hand tapping a phone. Inspect the picture before assigning it to a shot. Choose illustrated settings for atmosphere, diagrams for mechanisms and model cutouts for objects that need an isolated silhouette. Combine them when the viewpoint, scale, lighting and drawing style agree.

A scenic background establishes the place. Use a foreground action to show what the narrator describes. For a return shot, change the physical state, framing or viewpoint to show what the audience has learnt. Treat generic artwork as an illustration and verify any claim about a particular building, person, historical event or machine.

| Module | Exports | Intended use |
| --- | --- | --- |
| `studio.mjs` | `studioPaper(g, scheme)` | Fixed-grain printed stocks named `midnight`, `indigo` and `parchment`. The renderer caches the stock per scale. |
| `studio.mjs` | `archiveMount(g, image, x, y, w, h)` | Present the entire cleared still without cropping. Supply the independent media credit required by the production manifest. |
| `studio.mjs` | `brassLoupe(g, x, y, radius, angle)`, `leader(g, points, colour)` | Magnify a specific detail or point at a visible object. Paint the enlargement inside a circular clip first. |
| `studio.mjs` | `compassRose(g, x, y, radius, northAngle)` | Orient a map using its verified north direction. Radians increase clockwise. |
| `studio.mjs` | `flangedWheel(g, x, y, radius, rotation)` | A sectional bearing and revolving illustrative wheel. Match rotation to travel and axis. |
| `subjects.mjs` | `lunarRelief(g, x, y, radius, phaseAngle)` | Cratered relief with a projected terminator. Angle 0 is full, ±π/2 are opposite quarters, and π is new. Surface markings are illustrative. |
| `subjects.mjs` | `harbourTug(g, x, y, width, heading)`, `waterStrips(g, x, y, width, depth, phase)` | Place a generic tug on its waterline. Heading is 1 or −1. Animate water slowly and move the hull as a rigid subject. |
| `subjects.mjs` | `shelfSection(g, x, y, w, h, observation)` | A coast-to-deep-ocean sectional profile. An optional horizontal position between 0 and 1 activates the depth marker. Vertical scale is exaggerated. |
| `sliding-pitch.mjs` | `renderPitchShot(g, key, progress)` | Full-screen, diagram-specific views of Tottenham's pitch. Keys are `pillars`, `split-line`, `undercarriage`, `wheel-detail`, `lower-field`, `return` and `halfway-line`. Progress runs from 0 to 1. |
| `sliding-pitch.mjs` | `renderPitchProof(g, seconds)` | Time-based cut for the 27.254-second demonstration voice track. Use dedicated cue timings for other scripts. |

Import scene modules from the episode’s `shots.mjs`. Use `renderPitchShot(g, 'pillars', progress)` inside `renderShot`. Keep `art.mjs` self-contained for the separate cover worker, which reads that single file at the production commit. For a media insert, store item provenance and credit separately from the original framing artwork.

Rebuild the contact sheet from `automation/popup_books` after installing the existing locked renderer packages.

```sh
node production/assets/catalogue.mjs /tmp/what10things-illustration-cabinet.jpg
```

## Tottenham model references

The manufacturer describes a natural grass pitch divided into three sections. It retracts beneath the South Stand and exposes an artificial American-football field. The Royal Academy of Engineering interview places the joins roughly along the edges of the penalty areas and describes the columns, the centre section and the lateral movement of the outer sections. The club’s test report describes simultaneous longitudinal travel and lateral movement of the two outer sections. The overhead view tracks the uninterrupted white halfway line across both joins. The centre circle sits on the middle section.

- [ARX project engineering summary](https://arx.co.uk/projects/tottenham-hotspur-fc/)
- [Royal Academy of Engineering interview with SCX](https://www.ingenia.org.uk/articles/tottenham-hotspur-stadium-the-football-pitch-in-three-pieces/)
- [Tottenham Hotspur pitch test report](https://www.tottenhamhotspur.com/news/998095/retractable-pitch-test-a-success-at-new-stadium)

The widths of the gaps, travel times, seat and wheel details, colours, and lower field markings are simplified to make movement legible on a phone. The two warm-coloured supports stay fixed to the printed stand. The original diagrams contain no third-party photographs, copied artwork or club logos.
