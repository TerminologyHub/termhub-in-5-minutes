#!/bin/bash
#
# Script to call TermHub for terminology concept history.
#
while [[ "$#" -gt 0 ]]; do case $1 in
  --retired) change_type="retired";;
  --token) token="$2"; shift;;
  *) arr=( "${arr[@]}" "$1" );;
esac; shift; done

if [ ${#arr[@]} -ne 2 ]; then
  echo "Usage: $0 <terminology-id> <prior-version> [--retired] [--token token]"
  echo "  e.g. $0 33c1b4dc-bab4-4194-b79b-aafe5e07fd19 20250301 --token \$token"
  echo "  e.g. $0 33c1b4dc-bab4-4194-b79b-aafe5e07fd19 20250301 --retired --token \$token"
  exit 1
fi

terminology_id=${arr[0]}
prior_version=${arr[1]}

if [[ -z $change_type ]]; then
  change_type="new"
fi

# import URL into environment from config
DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" >/dev/null 2>&1 && pwd )"
. "$DIR/url.env"

response_file=$(mktemp)
trap 'rm -f "$response_file"' EXIT

echo "-----------------------------------------------------"
echo "Starting ...$(/bin/date)"
echo "-----------------------------------------------------"
echo "url = $url"
echo "terminology_id = $terminology_id"
echo "prior_version = $prior_version"
echo "change_type = $change_type"
echo ""

# GET call
echo "  Get terminology history concepts: $change_type"
curl -v -w "\n%{http_code}" "$url/terminology/$terminology_id/history/$prior_version/concepts/$change_type" -H "Authorization: Bearer $token" 2> /dev/null > "$response_file"
if [ $? -ne 0 ]; then
  echo "ERROR: GET call failed"
  exit 1
fi

# check status
status=$(tail -1 "$response_file")
if [ "$status" -ne 200 ]; then
  sed 's/^/    /' "$response_file"
  echo "ERROR: GET call returned $status, expected 200"
  exit 1
fi

# write output
echo ""
perl -pe 's/200$//' "$response_file" | jq '.' | sed 's/^/    /'
echo ""

echo "-----------------------------------------------------"
echo "Finished ...$(/bin/date)"
echo "-----------------------------------------------------"
