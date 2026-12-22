# WorldKit assets

Public library of authored WorldKit models, textures and editable sources.

| Folder | What it holds |
| --- | --- |
| `trees/<variant>/<n>.glb` | 31 street-tree models in 11 variants, made by our own generators. `models.json` lists each model's size and SHA-256 and `far.json` how it looks from a distance. |
| `trees/monterey_cypress/` | 3 Monterey cypress models, not in `trees/models.json` and `far.json` yet: the harness does not know the species. The folder has its own two lists, in the same formats. |
| `studies/monterey-cypress/` | The Blender generator that grows those cypresses, with its reference list and review renders. Its code is under the MIT licence. |
| `textures/swatches/<swatch>/` | 188 building and roof materials: base colour, normal and roughness. `texture.json` records the source, fal's PATINA model, and `dial.json` how we adjusted its colour and roughness. |

The WorldKit build reads these paths, so keep the layout. Include
authorship, provenance and redistribution terms with each new asset. Use
lowercase file extensions.

World placements and building configurations belong in the world data.
Keep reference photos, screenshots, survey downloads, caches and built tiles
out of this repository. Only commit files cleared for public redistribution.

## Working with Git LFS

Install Git LFS and run `git lfs install` before cloning. For a lightweight
checkout with only the assets you need, run the following commands, replacing
the example path with the directory you want.

```sh
GIT_LFS_SKIP_SMUDGE=1 git clone https://github.com/pcomans/worldkit-assets.git
cd worldkit-assets
git lfs pull --include="trees/**"
```

Before committing, stage the asset and run `git lfs status`. Check that
binary files appear as LFS objects. For a new binary format, add its pattern
to `.gitattributes` before staging the files. Keep JSON and other small
descriptions readable in Git.

Use the full commit ID to reproduce an asset revision.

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
