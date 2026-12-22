#!/usr/bin/env bash
# Local render of the six behaviour shots (this PC, Windows; InstaBox not reachable from here),
# then hard-cut concat into test.mp4.
set -e
cd "$(dirname "$0")/../.."
K=demo-arif-puchu/vector-karim
FONTS="${KARIM_FONTS:-../.scratch/fonts}"
start=$(date +%s)
for s in 1call 2pour 3wipe 4count 5scoldlaugh 6sit; do
  npx tsx packages/cli/src/bin.ts video $K/test-$s.scene.json -o $K/shot-$s.mp4 --workers 6 --mute --fonts "$FONTS" 2>&1 | tail -1
done
: > $K/shots.txt
for s in 1call 2pour 3wipe 4count 5scoldlaugh 6sit; do echo "file 'shot-$s.mp4'" >> $K/shots.txt; done
(cd $K && ffmpeg -v error -y -f concat -safe 0 -i shots.txt -c copy test.mp4)
end=$(date +%s); echo "render wall $((end-start))s"
