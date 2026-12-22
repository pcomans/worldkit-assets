# WorldKit assets

Public library of authored WorldKit models, textures and editable sources.

| Folder | What it holds |
| --- | --- |
| `trees/<variant>/<n>.glb` | 31 street-tree models in 11 variants, made by our own generators. `models.json` lists each model's size and SHA-256 and `far.json` how it looks from a distance. |
| `textures/swatches/<swatch>/` | 188 building and roof materials: base colour, normal and roughness. `texture.json` records the source, fal's PATINA model, and `dial.json` how we adjusted its colour and roughness. The `.import` files are Godot's import settings. |

The WorldKit build reads these paths, so keep the layout. Include
authorship, provenance and redistribution terms with each new asset. Use
lowercase file extensions.

World placements and building configurations belong in the world data.
Keep reference photos, screenshots, survey downloads, caches and built tiles
out of this repository. Only commit files cleared for public redistribution.

## Get the files

Clone the repository. A checkout is about 750 MB and needs no Git LFS.

```sh
git clone --depth 1 https://github.com/pcomans/worldkit-assets.git
```

The harness pins one full commit ID and a SHA-256 for every file under
`trees/` and `textures/`, and copies those files into its game project. See
[Assets](https://github.com/pcomans/worldkit-harness/blob/main/docs/WORLD_STORAGE.md#assets).

Keep each file under 50 MB, because GitHub warns above that size. For a new
binary format, add its pattern to `.gitattributes` before staging the files.
Commits before 21 December 2026 used Git LFS.

## Licence

Unless an asset's folder says otherwise, every asset here is © 2026
Philipp Comans and licensed under Creative Commons Attribution 4.0
International (CC BY 4.0): see [LICENSE](LICENSE) and
<https://creativecommons.org/licenses/by/4.0/>. Credit it as "Philipp
Comans, CC BY 4.0", with a link to the licence and a note of any changes.

An asset made with a generative tool says so in its provenance, and is
licensed only to the extent we hold rights in it. Names, logos and sign
lettering of real buildings and businesses may be trademarks of their
owners; the licence grants no trademark rights.
