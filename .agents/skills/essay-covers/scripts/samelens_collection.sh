#!/usr/bin/env bash
# Save images into a same.lens collection: a new public one, or an existing one you own.
# Each line of the list is one of:
#   https://...            a public image URL, stored as your own upload
#   path/to/image.png      a local file, stored as your own upload
#   item:<source>/<id>     an item already in same.lens (e.g. item:midjourney/mj_5ed90c0737d8)
# Needs SAMELENS_TOKEN, an API token from same.lens (your picture > API tokens); uploads are
# stored only when signed in, and only their owner sees them, even in a public collection.
# Usage:
#   SAMELENS_TOKEN=... bash samelens_collection.sh <list.txt> "<new collection name>"
#   SAMELENS_TOKEN=... bash samelens_collection.sh <list.txt> col_...   # add to an existing one
# Prints the collection's link. An upload's id is its bytes' hash, so re-running stores nothing
# new, and adding an item a collection already holds is harmless. Re-running with a name makes a
# second collection, so pass the first run's col_... id instead.
set -euo pipefail

base="${SAMELENS_URL:-https://samelens.hails.info}"
list="${1:?usage: samelens_collection.sh <list.txt> \"<new name>\" | col_...}"
target="${2:?give a new collection name or an existing col_... id}"
: "${SAMELENS_TOKEN:?set SAMELENS_TOKEN to a same.lens API token}"
auth=(-H "Authorization: Bearer ${SAMELENS_TOKEN}")
json=(-H 'content-type: application/json')

item_of() {
  case "$1" in
  item:*)
    local ref="${1#item:}"
    jq -cn --arg c "${ref%%/*}" --arg i "${ref#*/}" '{collection: $c, item: $i}'
    ;;
  http*)
    curl -fsS -m 60 "${auth[@]}" "${json[@]}" "$base/api/upload-url" \
      -d "$(jq -cn --arg u "$1" '{url: $u}')" | jq -c '.item | select(. != null) | {collection, item: .id}'
    ;;
  *)
    curl -fsS -m 60 "${auth[@]}" -F "file=@$1" "$base/api/upload" |
      jq -c '.item | select(. != null) | {collection, item: .id}'
    ;;
  esac
}

collection=""
[[ "$target" == col_* ]] && collection="$target"
while read -r image || [[ -n "$image" ]]; do
  [[ -z "$image" ]] && continue
  item=$(item_of "$image")
  if [[ -z "$item" ]]; then
    echo "not stored (is the token valid, and the server new enough to store uploads?): $image" >&2
    exit 1
  fi
  if [[ -z "$collection" ]]; then
    created=$(curl -fsS -m 60 "${auth[@]}" "${json[@]}" "$base/api/saved" \
      -d "$(jq -cn --arg n "$target" --argjson i "$item" '{name: $n, public: true, item: $i}')")
    collection=$(jq -r '.collection.id // .id' <<<"$created")
  else
    curl -fsS -m 60 "${auth[@]}" "${json[@]}" "$base/api/saved/$collection/items" -d "$item" >/dev/null
  fi
  echo "saved $image" >&2
done <"$list"
echo "$base/?p=$collection"
