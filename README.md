# WorldKit assets

Trees and building materials for 3D worlds. Use them in any project,
including commercial ones, if you give credit. You don't need WorldKit.

![Ten London plane trees of different sizes in a row, with a person beside each for scale](https://raw.githubusercontent.com/pcomans/worldkit-harness/main/studies/london-plane/lineup.jpg)

*London planes from our tree generator. The library has three trees of each
species.*

## What's here

| Folder | What you get |
| --- | --- |
| [`trees/`](trees) | 33 trees in eleven species, as GLB files in metres. [`models.json`](trees/models.json) lists each tree's height, crown and size. The Monterey cypresses have [their own list](trees/monterey_cypress/models.json), because the harness doesn't know the species yet. `unknown/` is a stand-in for trees of no known species. |
| [`studies/`](studies) | The Blender generator that grows the Monterey cypresses, with its references and review renders. Its code is under the MIT licence. |
| [`textures/swatches/`](textures/swatches) | 188 building and roof materials, each with base colour, normal and roughness maps. |

We made the trees with our own generators. The material textures were made
with an AI model, fal's PATINA. Each `texture.json` records that, and
`dial.json` says how we adjusted the colour and roughness.

## Download only what you need

The files are stored with [Git LFS](https://git-lfs.com). Install it first,
then fetch one species or one kind of material:

```sh
git lfs install
GIT_LFS_SKIP_SMUDGE=1 git clone https://github.com/pcomans/worldkit-assets.git
cd worldkit-assets
git lfs pull --include="trees/london_plane/**"
git lfs pull --include="textures/swatches/brick.*/**"
```

The trees are ordinary GLB files with their textures inside, so any tool that
reads glTF should open them.

## Give credit

> Philipp Comans, CC BY 4.0

Link to the [licence](https://creativecommons.org/licenses/by/4.0/) and say
what you changed.

## The other repositories

- [worldkit-harness](https://github.com/pcomans/worldkit-harness): the tools
  that turn map and survey data into a playable Godot world.
- [worldkit-places](https://github.com/pcomans/worldkit-places): the data
  behind the shared world.

## Adding or changing an asset

The WorldKit build reads the paths above, so keep the layout. Include
authorship, provenance and redistribution terms with each new asset. Use
lowercase file extensions. Only commit files cleared for public
redistribution.

World placements and building configurations belong in
[worldkit-places](https://github.com/pcomans/worldkit-places). Keep reference
photos, screenshots, survey downloads, caches and built tiles out of this
repository.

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
