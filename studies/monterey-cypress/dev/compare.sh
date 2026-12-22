#!/bin/bash
# Comparison sheet: reference photos (fetched by fetch_refs.sh, scratch only)
# beside a run's renders.
# usage: compare.sh REF RUN OUT "MATURE SEEDS" "YOUNG SEEDS" "CLOSE-UP SEED"
ref=$1; r=$2; out=$3; seeds=${4:-"2 3 4 7"}; young=${5:-"1 6 9"}; cs=${6:-3}; t=$out-parts; mkdir -p $t
font=${WK_LABEL_FONT:?set WK_LABEL_FONT (see README)}
row() { # name label files...
  local name=$1 lab=$2; shift 2
  magick "$@" -font "$font" -resize x520 -bordercolor '#202020' -border 4 +append -resize '3200x520>' \
    -gravity northwest -fill white -undercolor '#000a' -pointsize 26 -annotate +10+8 " $lab " $t/$name.jpg
}
fronts=(); for s in $seeds; do fronts+=($r/$s/front.jpg); done
small=(); for s in $young; do small+=($r/$s/front.jpg); done
row a "Reference: old SF trees (iNaturalist 39225699 GG Park, 17150028 GG Park, 77559442 Alamo Sq, 11542763 Presidio street; Calscape windbreak)" \
  $ref/inat/39225699_0.jpg $ref/inat/17150028_0.jpg $ref/inat/77559442_0.jpg $ref/inat/11542763_0.jpg \
  $ref/calscape/0000_0000_0513_2552.jpeg
row b "Renders: seeds $seeds (front)" "${fronts[@]}"
row c "Reference: young trees (iNaturalist 3153052, 34599033, 5585032)  |  renders: seeds $young" \
  $ref/inat/3153052_0.jpg $ref/inat/34599033_0.jpg $ref/inat/5585032_0.jpg "${small[@]}"
row d "Reference bark (iNaturalist 88626821, 144553984; Calscape)  |  renders: bark, trunk, seed $cs" \
  $ref/inat/88626821_1.jpg $ref/inat/144553984_0.jpg $ref/calscape/0000_0000_1008_0689.jpeg $r/$cs/bark.jpg $r/$cs/trunk.jpg
row e "Reference foliage and cones (Calscape)  |  renders: foliage, cones, seed $cs" \
  $ref/calscape/0000_0000_0309_0039.jpeg $ref/calscape/0000_0000_1008_0688.jpeg $ref/calscape/0000_0000_0409_1127.jpeg \
  $r/$cs/foliage.jpg $r/$cs/cones.jpg
magick $t/a.jpg $t/b.jpg $t/c.jpg $t/d.jpg $t/e.jpg -background '#202020' -gravity center -append $out.jpg
rm -rf $t
