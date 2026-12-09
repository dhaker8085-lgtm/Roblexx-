#!/bin/bash
# CAAT clone voice via ai33.pro (key injected by proxy)
set -e
R=$(curl -s -X POST https://api.ai33.pro/v3/text-to-speech -H "xi-api-key: proxy-injected" \
  --form-string "text=$(cat script.txt)" --form-string voice_id=clone_2763411 --form-string speed=1.0 --form-string with_transcript=true)
echo "$R"
