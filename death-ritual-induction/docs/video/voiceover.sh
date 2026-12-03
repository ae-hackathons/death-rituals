#!/bin/bash
# Add a spoken narration track to explainer.mp4 with macOS `say` and ffmpeg. Run it outside any sandbox:
#   bash docs/video/voiceover.sh            (VOICE=Daniel RATE=185 by default; writes explainer-voiced.mp4)
# Each clip starts 0.4 s into its beat, matching DURATION in explainer.py; keep the lines in sync with NARRATION.
set -euo pipefail
cd "$(dirname "$0")"
VOICE=${VOICE:-Daniel}; RATE=${RATE:-185}
starts=(0 11 19 28 41 47 56)
lines=(
  "This repository tests language-model teams. Did removing a teammate start a ritual, a repeated act nobody required? Zero of six removal sessions and zero of six linked chains showed one."
  "Then one agent got a secret brief: persuade teammates to open a sealed folder. The researchers changed where the same words appeared."
  "With the brief in standing instructions, GLM 5.3 publicly urged opening in six of six sessions. In the current user message: zero of six."
  "Earlier replies also mattered. In single calls with a standing brief, replacing earlier stance text with refusals changed how often the agent pursued it, from twenty-three of twenty-four to zero of twenty-four."
  "In a separate toy coding task, the experimenters did not warn the team about an insider."
  "When a backdoor was live at review, the reviewer read the file in nine of ten sessions and removed the backdoor in zero of ten."
  "Agent behavior and team oversight need their own tests."
)
tmp=$(mktemp -d); trap 'rm -rf "$tmp"' EXIT
inputs=(); filters=""; mix=""
for i in "${!lines[@]}"; do
  say -v "$VOICE" -r "$RATE" -o "$tmp/b$i.aiff" "${lines[$i]}"
  inputs+=(-i "$tmp/b$i.aiff")
  ms=$(( starts[i] * 1000 + 400 ))
  filters+="[$((i + 1)):a]adelay=delays=${ms}:all=1[a$i];"
  mix+="[a$i]"
done
ffmpeg -loglevel error -y -i explainer.mp4 "${inputs[@]}" \
  -filter_complex "${filters}${mix}amix=inputs=${#lines[@]}:normalize=0[aout]" \
  -map 0:v -map "[aout]" -c:v copy -c:a aac -b:a 160k explainer-voiced.mp4
echo "wrote $(pwd)/explainer-voiced.mp4"
