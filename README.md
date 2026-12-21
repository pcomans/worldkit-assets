# WorldKit assets

Public library of authored WorldKit models, textures and editable sources.
Keep related files together, for example in `vegetation/trees/<asset-id>/`
or `architecture/<asset-id>/`. Include authorship, provenance and redistribution
terms with each asset. Use lowercase file extensions.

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
git lfs pull --include="vegetation/trees/**"
```

Before committing, stage the asset and run `git lfs status`. Check that
binary files appear as LFS objects. For a new binary format, add its pattern
to `.gitattributes` before staging the files. Keep JSON and other small
descriptions readable in Git.

Use the full commit ID to reproduce an asset revision.
