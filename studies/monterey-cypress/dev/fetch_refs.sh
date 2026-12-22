#!/bin/bash
# Fetch the reference photos listed in REFERENCES.md into OUT (scratch only,
# never the repository). Calscape's gallery pages sit behind a bot check; the
# image files themselves download directly.
out=${1:?usage: fetch_refs.sh OUT}; mkdir -p "$out/inat" "$out/calscape"
ua='worldkit-reference-fetch'
cal=https://calscape.org/wp-content/uploads/plants/1167-hesperocyparis-macrocarpa
for f in Cupressus_macrocarpa_image50.jpg Cupressus_macrocarpa_image51.jpg Cupressus_macrocarpa_image55.jpg \
         0000_0000_0513_2552.jpeg 0000_0000_0513_2553.jpeg 0000_0000_0814_0774.jpeg 0034.jpeg 0083.jpeg \
         0000_0000_0815_1878.jpeg 0000_0000_0615_1794.jpeg 0000_0000_1008_0686.jpeg 0000_0000_1008_0689.jpeg \
         0000_0000_0309_0039.jpeg 0000_0000_0409_1127.jpeg 0000_0000_1008_0688.jpeg 0000_0000_1109_0388.jpeg; do
  [ -s "$out/calscape/$f" ] || curl -sfL -A "$ua" "$cal/$f" -o "$out/calscape/$f" || echo "failed $f"
done
for id in 39121479 77559442 11542763 17150028 39225699 5585032 88626821 144553984 3153052 34599033 \
          10135667 36975651 21852977 29262857 2715552; do
  [ -n "$(ls "$out/inat/$id"_* 2>/dev/null)" ] && continue
  curl -sf -A "$ua" "https://api.inaturalist.org/v1/observations/$id" \
    | python3 -c "import json,sys;[print(p['url'].replace('square','large')) for p in json.load(sys.stdin)['results'][0]['photos'][:2]]" \
    | { i=0; while read u; do curl -sfL -A "$ua" "$u" -o "$out/inat/${id}_$i.jpg"; i=$((i+1)); sleep 1; done; }
  sleep 1
done
