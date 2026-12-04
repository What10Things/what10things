# Credited archive cutaways

Use an archive image or a silent film extract when it shows the named object, event or action better than original art. Search is free and requires no key. Searches return candidates. The importer checks the licence on the individual item, binds the selected source file to its SHA-256 and compares the result to the authored episode record.

From `automation/popup_books`:

```sh
python3 production/archive_media.py search commons 'Panama Canal steam shovel'
python3 production/archive_media.py search cleveland 'canal'
python3 production/archive_media.py inspect cleveland 1921.441
```

The included image is Joseph Pennell's 1912 lithograph *The Cut from Culebra, Panama*, Cleveland Museum of Art, accession 1921.441, gift of Myron T. Herrick. It shows the canal excavation as a contemporary artist depicted it. The museum's image, creator, year, attribution, item URL, retrieval URL, rights field and digest are in `archive_bank/panama-cut-1912`. Its original-resolution museum web rendition can be used offline. [Collection record](https://www.clevelandart.org/art/1921.441)

The catalogue also includes a separately verified commercial-use photograph of Tottenham Hotspur Stadium, taken on 14 March 2025 by Ecco4k under CC BY 4.0. `archive_bank/tottenham-stadium-2025/catalog-pin.json` contains the checked record and checksum; preparing a shot fetches the source photograph. It shows the stadium exterior from the street and works as an establishing view. The retractable mechanism needs separate evidence and visuals. [Item and licence](https://commons.wikimedia.org/?curid=162132765)

The motion example in `archive_bank/lawrence-weston-turbine-2026/catalog-pin.json` is Captain Galaxy’s film of the Lawrence Weston turbine turning in Avonmouth, Bristol, recorded on 25 February 2026. A three-second silent insert was decoded from the original CC BY 4.0 WebM. It illustrates turbine motion and identifies a real installation. [Film and licence](https://commons.wikimedia.org/?curid=185003505)

Review the actual image or film at the intended source time. Check the catalog date, location, event, medium and identities against the line being explained. Label a lithograph, reconstruction or later view as an illustration. An exact quotation from a catalog documents the decision; it does not establish historical accuracy by itself. Check the primary item's notices, depicted people and third-party artwork. Choose original subject-specific art if the context or terms are unclear.

Add `archive_shots` to episode.json only for selected shots. Insert the full JSON object printed by `inspect` as the value of `asset`. Keep the other fields as illustrated below.

```json
{
  "turn": 3,
  "cue": "Look at the steam shovel.",
  "seconds": 4,
  "role": "illustration",
  "context": "Excavating the Culebra Cut",
  "catalog_excerpt": "locomotive and steam shovel"
}
```

`cue` must equal a complete spoken line in the zero-based turn. `role` is `illustration` or `documentary`; the latter requires a catalog date. `catalog_excerpt` must occur in the item's title or description. Add `source_in` in seconds for film. Select a three- to eight-second insert that fits inside its turn after voice synthesis. Pick a distinct asset for each shot. The image fits completely inside a portrait matte and leaves room for captions. Films run in sequence at 12 source frames per second over the normal 24 fps render with original audio removed.

The production renderer runs `python3 production/archive_media.py prepare episodes/$slug --output "$PWD/.archive-$slug"`. A rights or file change, missing source, inadequate resolution, truncated film or timeline conflict stops the cut. If a source cannot be recovered, remove the affected shot, replace it with the prepared original illustration and re-preview that beat and both credits. The source item, creator, licence and edits travel with the episode. Creator and source are burned into the insert. The publisher calls `archive_credits(episode)` for TikTok and `archive_credits(episode, selected_pairs)` for the actual Shorts edit. Retain the whole returned text. If a platform caption limit is reached, reduce the number of archive items or use original art.

Cleveland provides commercial reuse for images with the item-specific CC0 field. Commons ingestion supports clear CC0 dedications and CC BY 4.0 original works explicitly identified as the creator's own. Other licences, conflicting fields and flagged restrictions are skipped by this implementation. Attribution includes title, creator, collection, source URL, full licence URL, available supplied credit and changes. [Museum image policy](https://www.clevelandart.org/open-access) · [Museum item API](https://openaccess-api.clevelandart.org/) · [Wikimedia reuse](https://commons.wikimedia.org/wiki/Commons:Reusing_content_outside_Wikimedia) · [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)
