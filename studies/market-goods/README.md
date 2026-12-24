# Market goods

The shared geometry lives in `world/generators/market-goods.mjs` in WorldKit places. Building generators can use those closed solids directly with WorldKit swatches. This exporter gives other glTF tools the same shapes with embedded colour maps. It takes the places checkout, the harness checkout and the destination folder.

```
node export.mjs <places> <harness> <output>
```

Use Node 26. Each GLB has one mesh at real scale in metres, +Y up and +Z forward, with the origin on the support plane. The catalog lists width, depth and height in millimetres. Face normals are averaged across shallow angles. Each model has an embedded 1024-pixel square texture with padding around every face. Patterns are generated in object space. Roughness and metalness use the WorldKit palette. All shapes, colours, decoration and packaging are illustrative.
