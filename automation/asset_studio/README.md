# Prepare reusable video artwork

Daily episodes load finished images from `automation/popup_books/production/assets/bank`. Preparation runs when the collection changes.

Each entry in `selection.json` identifies a model by its originating collection, pinned public Git revision and SHA-256, with a camera angle where its geometry needs a different view. `model-lock.json` pins source notices, materials and textures. Six editable Python illustration packs and the painted assets supply the other artwork. The studio lighting and projection run on CPU.

The **Build and test the What10Things visual asset bank** workflow checks the sources, creates an inventory, generates and hashes the images, and exercises the production Canvas renderer. It commits the bank to a staging branch. The candidate can be promoted once the separate ARM video worker has checked the same files.

For local preparation, install Python with NumPy and Pillow and compile `engine/raster.cpp` as a C++17 shared library named `engine/libraster.so`. Then run these commands.

```sh
python verify_model_sources.py /path/to/models/kenney model-lock.json
OPENBLAS_NUM_THREADS=1 python build_bank.py --models /path/to/models/kenney --selection selection.json --hero-dir painted --out /tmp/what10things-bank --workers 3
```

To export a finished bank, run `python exports/build_exports.py BANK_DIR OUTPUT_DIR` with Pillow, librsvg and Cairo available. The ZIP contains every image in the catalogue. Subject assets are still artwork. Camera moves, gestures that unfold over time, and their relationship to the spoken explanation belong in the episode’s direction.

The [second collection](expansion/README.md) adds ordered visual sequences, locator maps, natural history, and credited museum works. Its separate inventory and completed artwork are included in the full rebuild by `expansion/merge.py`.
