#!/usr/bin/env bash
# Salva stato e registro nel repo. $1: messaggio del commit
set -euo pipefail
git config user.name "github-actions[bot]"
git config user.email "41898282+github-actions[bot]@users.noreply.github.com"
printf '%s\n' "$1" > stato/ultimo_giro.txt
git add -A stato registro ricerca risultati dati
if git diff --cached --quiet; then echo "Niente di nuovo da salvare."; exit 0; fi
git commit -q -m "$1"
for i in 1 2 3 4; do
  if git push; then exit 0; fi
  sleep $((i * 5)); git pull --rebase --quiet
done
echo "::error::non sono riuscito a salvare lo stato"; exit 1
