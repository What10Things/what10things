# Second visual collection

The first bank covered common objects and locations. A review of five episode scripts found several places where a setting alone could not show the point a speaker was making.

| Episode reviewed | Missing shot | New material |
| --- | --- | --- |
| Atlantic overturning circulation | Water returning at depth, or an instrument following the water column | Three AMOC section views and a sequence showing a profiling float drifting, rising and transmitting |
| Planet X | The visual difference between observing a moving dot and estimating where to look | Blink comparisons, parallax, a hypothetical search field, an observatory shutter and a photographic plate |
| London's Christmas lights | A reveal in which viewers recognise the same location after switch-on | A matched street at twilight with its decorations dark and illuminated, plus wiring and lighting props |
| Spurs' sliding pitch | What actually moves when a pitch retracts | Sliding deck and gear cutaways for explaining parallel travel. Use episode research for the stadium's own design. |
| Michael Caine's two names | An editor needs to cut from a person to a document or the mechanics of projection | A two-name record, archive drawer, projection booth, film reel handling equipment and editing props |

Other gaps included maps at readable phone size, recognisable wildlife, period objects with provenance, and human actions that could be followed across a cut. The machine-readable [inventory](inventory.json) lists the new files only. The [production index](../../popup_books/production/assets/bank/index.json) combines both collections.

The collection adds 1,230 images, comprising 718 cutouts and 512 portrait scenes. Its 99 sequences contain 274 ordered shots. These totals count each file once.

| Subject | New images |
| --- | ---: |
| Additional model cutouts | 307 |
| Country, territory, regional, river and lake maps | 230 |
| Wildlife studies | 197 |
| Museum collection works | 171 |
| Science processes and instruments | 108 |
| Character, hand and group actions | 84 |
| Engineering mechanisms | 84 |
| Film, editing and archive props | 36 |
| Matched painted settings | 8 |
| Accessibility and personal equipment | 5 |

## Choosing a shot

- Start with the script's action. Search for an object being handed over, an instrument being used or the mechanism making a visible change. Follow the sequence and its shot order where the next line needs the result.
- The geographic plates include extent labels, local area detail and a world inset. Their boundaries and labels reflect the pinned Natural Earth release. See the [atlas notes](atlas/README.md).
- The wildlife PNGs retain transparency and native specimen dimensions. Use the smaller historic engravings as insets. The individual entries supply original filenames, provenance, modifications and a credit.
- The museum plates preserve the entire image in a 900 × 1600 mount and reserve the lower portion for captions. Use the collection metadata to establish who made the image and what it actually shows. The archive process can source separate evidence of an event.
- The four painted pairs are suitable for a match cut between states. The original drawings and projected maps can be rasterised to the screen size at preload time.

## Source and build

Finished art is under `automation/popup_books/production/assets/bank/art`. The daily worker reads only the assets it selects. For rebuilding, `merge.py CURRENT_BANK REBUILT_BANK` checks each extension image against its recorded hash, restores the files to the staging bank and merges their records with freshly generated base art. Repeating it on the same inventory is supported.

The editable vector packs each provide `assets()` in `build.py`. The atlas includes its upstream layer hashes and preprojected geometry. The original [scientific references](earthscience/SOURCES.md) and [credits for the complete bank](../../popup_books/production/assets/bank/CREDITS.md) record the sources.

`museum/render.py OUT --originals DIR` accepts original JPEGs named for their asset IDs. Without a cache it attempts the recorded museum source. The input hash must match before rendering. `models/select_new.py` records the object, camera angle and editorial reason for each additional mesh. Its renderer uses the shared studio engine and locally prepared model packs that contain their provenance notices.
