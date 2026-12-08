#!/usr/bin/env bash
# Run one same.lens text search per line of a queries file and keep the top hits, to choose
# references for an essay's references board.
# Usage: bash samelens_search.sh <queries.txt> <out_dir> [hits_per_query]
# Writes out_dir/hits.tsv (query, item:<source>/<id>, thumbnail url, title) and downloads each
# thumbnail to out_dir/thumbs/<source>__<id>.webp; tile them with contact_sheet.py to choose.
# The searches go out signed out on purpose: signed in, your own uploads (earlier rounds'
# designs) come back as the top hits. The item: refs work as lines for samelens_collection.sh.
set -euo pipefail

queries="${1:?usage: samelens_search.sh <queries.txt> <out_dir> [hits_per_query]}"
out="${2:?give an output directory}"
per="${3:-4}"
base="${SAMELENS_URL:-https://samelens.hails.info}"
ua=(-A "hails-essay-covers")
mkdir -p "$out/thumbs"
: >"$out/hits.tsv"
while IFS= read -r q || [[ -n "$q" ]]; do
  [[ -z "$q" ]] && continue
  body=$(jq -cn --arg q "$q" --argjson n "$per" '{query: {text: $q}, limit: $n}')
  curl -fsS -m 60 "${ua[@]}" -H 'content-type: application/json' "$base/api/search" -d "$body" |
    jq -r --arg q "$q" \
      '.hits[] | [$q, "item:\(.collection)/\(.id)", .thumbnail_url, (.title // "")] | @tsv' \
      >>"$out/hits.tsv"
done <"$queries"
# The title goes last: a tab-split read collapses an empty field and would shift the url.
while IFS=$'\t' read -r _ ref thumb _; do
  name="${ref#item:}"
  curl -fsS -m 60 "${ua[@]}" -o "$out/thumbs/${name//\//__}.webp" "$thumb"
done <"$out/hits.tsv"
echo "$(wc -l <"$out/hits.tsv") hits in $out/hits.tsv"
