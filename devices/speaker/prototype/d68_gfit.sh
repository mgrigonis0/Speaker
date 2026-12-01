#!/bin/bash
# d68: glide strengths (SPEAKER_GSTR) on the first 100 GTSinger phrases, over (b)'s settings; each measured from the landmark
W='{"alveolar_stop": 1.0, "alveolar_nasal": 1.0, "alveolar_fric": 1.25, "dental": 0.25}'
for k in 1.0 0.7 0.5; do
  tag=G${k/./}
  D62_SUB=0:100 SPEAKER_ALVPLACE=1.4 SPEAKER_CBODY=-1 SPEAKER_LOCUSW="$W" V2_RELFOLLOW=1 SPEAKER_GSTR="{\"r\": $k, \"j\": $k, \"w\": $k}" nice python3 -u d62_render.py $tag 2>&1 | grep -E "^all|failed|Error|Trace"
  D67_LM=1 D67_OFF=0.015,0.03,0.05,0.08 nice python3 d67_cbody.py lines:$tag > /dev/null 2>&1
  echo "pass $k done"
done
