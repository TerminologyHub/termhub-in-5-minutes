#!/bin/bash
#
# Script to login to TermHub.
#

if [ $# -ne 2 ]; then
  echo "Usage: $0 <username> <password>"
  exit 1
fi

username=$1
password=$2

# import URL into environment from config
DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" >/dev/null 2>&1 && pwd )"
. $DIR/url.env

echo "-----------------------------------------------------"
echo "Starting ...$(/bin/date)"
echo "-----------------------------------------------------"
echo "url = $url"
echo "username = $username"
echo "password = ************"
echo ""

auth_file=$(mktemp)
response_file=$(mktemp)
token_file="$DIR/temp_token.env"
trap 'rm -f "$auth_file" "$response_file"' EXIT
chmod 600 "$auth_file"

# Login
cat > "$auth_file" << EOF
{ "grant_type": "username_password", "username": "$username", "password": "$password"}
EOF

curl -v -w "\n%{http_code}" -X POST "$url/auth/token" -d "@$auth_file" -H "Content-type: application/json" 2> /dev/null > "$response_file"
if [ $? -ne 0 ]; then
  echo "ERROR: POST /auth/token failed"
  exit 1
fi

# check status
status=`tail -1 "$response_file"`
if [ $status -ne 200 ]; then
  cat "$response_file" | sed 's/^/    /'
  echo "ERROR:  POST /auth/token returned $status, expected 200"
  exit 1
fi

# write output
jwt=`head -1 "$response_file" | jq '.access_token' | sed 's/"//g'`
printf "token='%s'\n" "$jwt" > "$token_file"
chmod 600 "$token_file" 2> /dev/null || true
echo "  Token saved to $token_file"
echo "  Run this before later bash examples: source ./temp_token.env"
echo ""


# ---------------------------------------------------------
# Cleanup
#
rm -f "$auth_file" "$response_file"
trap - EXIT

echo "-----------------------------------------------------"
echo "Finished ...`/bin/date`"
echo "-----------------------------------------------------"
