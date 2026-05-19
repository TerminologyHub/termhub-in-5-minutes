Termhub in 5 Minutes: Curl Tutorial
===================================


This tutorial shows how to use raw cURL commands to access content from the TermHub Terminology API.
Most operations described here perform a GET request; login uses POST and export calls save files.

Prerequisites
-------------
* curl must be installled ([Download cURL](https://curl.haxx.se/dlwiz/))
* jq must be installed ([Download jq](https://stedolan.github.io/jq/download/))

The API URL for the TermHub is:

`export API_URL=https://api.terminologyhub.com`

Run this command before the sample curl calls below as they expect $API_URL to be set.

When using an API_URL that points to an instance (such as https://api.terminologyhub.com) that
requires authentication, the login call must first be used to obtain an access token.   

Run Checks and Samples
----------------------

To automatically run the cURL commands listed in this README and refresh the files under `samples/`, set credentials in the environment and run:

```bash
export TERMHUB_USER=<username>
export TERMHUB_PASSWORD=<password>
```

On Windows PowerShell:

```powershell
$env:TERMHUB_USER="<username>"
$env:TERMHUB_PASSWORD="<password>"
```

Replace `<username>` and `<password>` with your TermHub username and password, without the angle brackets. Run these commands in the same terminal window where you run the check command.

```bash
python curl_check.py
```

From the project root, this is also available as `make check-curl` or as part of `make resample`.
The helper script uses only Python standard-library modules. It uses `API_URL` from the environment
when set, otherwise it defaults to `https://api.terminologyhub.com`. If you already have a bearer
token, set `TERMHUB_TOKEN` or `TOKEN` to skip the login request. During automated checks, the
helper keeps the generated token in memory for the remaining cURL calls and writes only redacted
token values to `samples/login.txt`.


Sample cURL Calls
-----------------

The following examples can be typed into the command line of any terminal that has cURL and jq installed.

- [Login](#login)
- [Get terminologies](#get-terminologies)
- [Get project terminologies](#get-project-terminologies)
- [Get specific terminology](#get-terminology)
- [Export terminology](#export-terminology)
- [Get concept by code](#get-concept-by-code)
- [Get concept by code with explicit include parameter](#get-concept-by-code-with-explicit-include-parameter)
- [Get concept relationships by code](#get-concept-relationships-by-code)
- [Get concept inverse relationships by code](#get-concept-inverse-relationships-by-code)
- [Get concept trees](#get-concept-trees)
- [Find concepts by search term (use paging to get only first 5 results)](#find-concepts-by-search-term)
- [Find concepts by search term with explicit include parameter](#find-concepts-by-search-term-with-explicit-include-parameter)
- [Find concepts by search term and expression](#find-concepts-by-search-term-and-expression)
- [Find terms by search term](#find-terms-by-search-term)
- [Support autocomplete/typeahead for first few characters typed](#support-autocomplete-typeahead-for-first-few-characters-typed)
- [Get mapsets](#get-mapsets)
- [Get project mapsets](#get-project-mapsets)
- [Get specific mapset](#get-mapset)
- [Export mapset](#export-mapset)
- [Get concept mappings by code](#get-concept-mappings-by-code)
- [Find project mappings for mapset](#find-project-mappings-for-mapset)
- [Find project mappings](#find-project-mappings)
- [Get subsets](#get-subsets)
- [Get project subsets](#get-project-subsets)
- [Get specific subset](#get-subset)
- [Export subset](#export-subset)
- [Get subset members for project subset](#get-subset-members-for-project-subset)
- [Compute new codes since prior version (slow)](#compute-new-codes-since-prior-version-slow)
- [Compute retired codes since prior version (slow)](#compute-retired-codes-since-prior-version-slow)

### Login

Login and acquire an access token for a username and password.
Set `TERMHUB_USER` and `TERMHUB_PASSWORD` before running this command.
The commands below set a `token` variable for the current shell and save it to
`temp_token.env` for later shells. The saved file is ignored by git.

```
auth_file=$(mktemp)
chmod 600 "$auth_file"
cat > "$auth_file" << EOF
{ "grant_type": "username_password", "username": "$TERMHUB_USER", "password": "$TERMHUB_PASSWORD"}
EOF
token=`curl -X POST "$API_URL/auth/token" -d "@$auth_file" -H "Content-type: application/json" | jq -r '.access_token'`
printf "token='%s'\n" "$token" > temp_token.env
chmod 600 temp_token.env
/bin/rm -f "$auth_file"
```

In a later terminal, load the saved token before running the cURL examples:

```bash
source ./temp_token.env
```

See sample payload data from this call in [`samples/login.txt`](samples/login.txt)

[Back to Top](#termhub-in-5-minutes-curl-tutorial)

### Get terminologies

Return all loaded terminologies currently hosted by the API.  This call also takes
search parameters such as query, limit, offset, sort, and ascending to allow searching
across available terminologies.

```
curl -H "Authorization: Bearer $token" "$API_URL/terminology" | jq
```

See sample payload data from this call in [`samples/get-terminologies.txt`](samples/get-terminologies.txt)

[Back to Top](#termhub-in-5-minutes-curl-tutorial)

### Get project terminologies

Return all terminologies for the specified project identified by either projectId or projectLabel.

```
curl -H "Authorization: Bearer $token" "$API_URL/project/sandbox/terminology" | jq
```

See sample payload data from this call in [`samples/get-terminologies-sandbox.txt`](samples/get-terminologies-sandbox.txt)

[Back to Top](#termhub-in-5-minutes-curl-tutorial)

### Get terminology

Return a specific terminology by its terminologyId. The UUID below is an example
that may or may not work.  The idea is to take one of the terminology ids returned
by the previous call and you can then look up terminology info specifically for that
UUID.

```
curl -H "Authorization: Bearer $token" "$API_URL/terminology/a1d1e426-26a6-4326-b18b-c54c154079b5" | jq
```

See sample payload data from this call in [`samples/get-terminology-snomedct.txt`](samples/get-terminology-snomedct.txt)

[Back to Top](#termhub-in-5-minutes-curl-tutorial)

### Export terminology

Export zip file of a terminology in a particular format.  Currently only format=native is
supported.

```
curl -o SNOMEDCT.zip -H "Authorization: Bearer $token" "$API_URL/project/sandbox/terminology/SNOMEDCT/export?format=native"
```

No payload sample as the output is a .zip file.

[Back to Top](#termhub-in-5-minutes-curl-tutorial)

### Get concept by code

Look up concept information for a given terminology and code.

```
curl -s -H "Authorization: Bearer $token" "$API_URL/project/sandbox/concept/SNOMEDCT/73211009" | jq
```

See sample payload data from this call in [`samples/get-concept-by-code.txt`](samples/get-concept-by-code.txt)

[Back to Top](#termhub-in-5-minutes-curl-tutorial)

### Get concept by code with explicit include parameter

Look up concept information for a given terminology and code and use an explicit include parameter to control how much data to send back.  The include parameter has a few helpful shortcut values
(minimal, summary, full) and also allows you to individually select parts of the full concept model
that you are interested in.  For more information see [INCLUDE.md](../doc/INCLUDE.md "INCLUDE.md").

```
curl -s -H "Authorization: Bearer $token" "$API_URL/project/sandbox/concept/SNOMEDCT/73211009?include=full" | jq
```

See sample payload data from this call in [`samples/get-concept-by-code-with-include.txt`](samples/get-concept-by-code-with-include.txt)

[Back to Top](#termhub-in-5-minutes-curl-tutorial)

### Get concept relationships by code

Get concept relationships for a terminology and code. In this case it resolves
relationships that originate "from" this concept code and contains information about
the concepts those relationships point "to" on the other side. For example, a child
concept pointing to its parent.

```
curl -s -H "Authorization: Bearer $token" "$API_URL/project/sandbox/concept/SNOMEDCT/73211009/relationships" | jq
```

See sample payload data from this call in [`samples/get-concept-relationships.txt`](samples/get-concept-relationships.txt)

[Back to Top](#termhub-in-5-minutes-curl-tutorial)

### Get concept inverse relationships by code

Get concept inverse relationships for a terminology and code. In this case it resolves
relationships that point "to" this concept code and contains information about concepts
those relationships originate "from" on the other side.  For example, a parent concept
being pointed to from a child.

```
curl -s -H "Authorization: Bearer $token" "$API_URL/project/sandbox/concept/SNOMEDCT/113331007/inverseRelationships" | jq
```

See sample payload data from this call in [`samples/get-concept-inverse-relationships.txt`](samples/get-concept-inverse-relationships.txt)

[Back to Top](#termhub-in-5-minutes-curl-tutorial)

### Get concept trees

Get concept tree positions for a terminology and code. For classification
hierarchies, you would expect to see just a single tree position.  But for
more complex poly-hierarchies you'd likely expect to see multiple tree positions -
each one with a different path to the root concept.

```
curl -H "Authorization: Bearer $token" "$API_URL/project/sandbox/concept/SNOMEDCT/73211009/trees" | jq
```

See sample payload data from this call in [`samples/get-concept-treepos.txt`](samples/get-concept-treepos.txt)

[Back to Top](#termhub-in-5-minutes-curl-tutorial)

### Find concepts by search term

Find concepts matching a search term within a specified terminology. This 
example uses paging to get only the first 5 results.

```
curl -s -H "Authorization: Bearer $token" "$API_URL/project/sandbox/concept?terminology=SNOMEDCT&query=diabetes&limit=5" | jq
```

See sample payload data from this call in [`samples/find-concepts-by-search-term.txt`](samples/find-concepts-by-search-term.txt)

[Back to Top](#termhub-in-5-minutes-curl-tutorial)

### Find concepts by search term with explicit include parameter

This is the same as the example above but with the use of an explicit include
parameter to show that additional data can be loaded with searches.

```
curl -s -H "Authorization: Bearer $token" "$API_URL/project/sandbox/concept?terminology=SNOMEDCT&query=diabetes&limit=5&include=parents" | jq
```

See sample payload data from this call in [`samples/find-concepts-by-search-term-include.txt`](samples/find-concepts-by-search-term-include.txt)

[Back to Top](#termhub-in-5-minutes-curl-tutorial)

### Find concepts by search term and expression

Find concepts matching a search term within a specified terminology and constrain
the search results by an expression. This example uses paging to get only the first 
10 results.

NOTE: the expression we are using is <<64572001 (descendants-or-self of the "Disease"
concept in SNOMED).  To work properly, the expression value has to be url encoded 
(See https://www.urlencoder.org/ for an online URL encoder):

```
curl -H "Authorization: Bearer $token" "$API_URL/project/sandbox/concept?terminology=SNOMEDCT&query=diabetes&expression=%3C%3C64572001&offset=0&limit=10" | jq
```

See sample payload data from this call in [`samples/find-concepts-by-search-term-expr.txt`](samples/find-concepts-by-search-term-expr.txt)

[Back to Top](#termhub-in-5-minutes-curl-tutorial)

### Find terms by search term

Find terms matching a search term within a specified terminology. This 
example uses paging to get only the first 5 results.  While in many instances it
is most useful to directly find concepts with matching terms, this call allows
users to isolate exactly those terms that resolve from a search.

```
curl -s -H "Authorization: Bearer $token" "$API_URL/project/sandbox/term?terminology=SNOMEDCT&query=diabetes&limit=5" | jq
```

See sample payload data from this call in [`samples/find-terms-by-search-term.txt`](samples/find-terms-by-search-term.txt)

[Back to Top](#termhub-in-5-minutes-curl-tutorial)

### Support autocomplete/typeahead for first few characters typed

To support an autocomplete or typeahead user interface feature for terminology
searching, there is an autocomplete end point that supports taking a few characters
and finding possible matches with only a few starting characters. The background
algorithm is based on edge ngrams.

```
curl -s -H "Authorization: Bearer $token" "$API_URL/project/sandbox/autocomplete?terminology=SNOMEDCT&query=diab&limit=10" | jq
```

See sample payload data from this call in [`samples/autocomplete-search-term.txt`](samples/autocomplete-search-term.txt)

[Back to Top](#termhub-in-5-minutes-curl-tutorial)

### Get mapsets

Return all loaded mapsets currently hosted by the API.  This call also takes
search parameters such as query, limit, offset, sort, and ascending to allow searching
across available mapsets.

```
curl -H "Authorization: Bearer $token" "$API_URL/mapset" | jq
```

See sample payload data from this call in [`samples/get-mapsets.txt`](samples/get-mapsets.txt)

[Back to Top](#termhub-in-5-minutes-curl-tutorial)

### Get project mapsets

Return all mapsets for the specified project identified by either projectId or projectLabel.

```
curl -H "Authorization: Bearer $token" "$API_URL/project/sandbox/mapset" | jq
```

See sample payload data from this call in [`samples/get-mapsets-sandbox.txt`](samples/get-mapsets-sandbox.txt)

[Back to Top](#termhub-in-5-minutes-curl-tutorial)


### Get mapset

Return a specific mapset by its id. The UUID below is an example
that may or may not work.  The idea is to take one of the mapset ids returned
by the previous call and you can then look up mapset info specifically for that
UUID.

```
curl -H "Authorization: Bearer $token" "$API_URL/mapset/2a545e12-04eb-48ee-b988-c17346b4e05f" | jq
```

See sample payload data from this call in [`samples/get-mapset-snomedct_us-icd10cm.txt`](samples/get-mapset-snomedct_us-icd10cm.txt)

[Back to Top](#termhub-in-5-minutes-curl-tutorial)

### Export mapset

Export zip file of a mapset in a particular format.  Currently only format=native is
supported.

```
curl -o SNOMEDCT_US-ICD10CM.zip -H "Authorization: Bearer $token" "$API_URL/project/sandbox/mapset/SNOMEDCT_US-ICD10CM/export?format=native"
```

No payload sample as the output is a .zip file.

[Back to Top](#termhub-in-5-minutes-curl-tutorial)

### Get concept mappings by code

Get concept mappings for a terminology and code. In this case it resolves
mappings that originate "from" this concept code and contains information about
the concepts those mappings point "to" on the other side.

```
curl -s -H "Authorization: Bearer $token" "$API_URL/project/sandbox/concept/SNOMEDCT_US/73211009/mappings" | jq
```

See sample payload data from this call in [`samples/get-concept-mappings.txt`](samples/get-concept-mappings.txt)

[Back to Top](#termhub-in-5-minutes-curl-tutorial)

### Find project mappings for mapset

Find mappings matching a query within a specified project and specified mapset. This 
example uses paging to get only the first 5 results.

```
curl -s -H "Authorization: Bearer $token" "$API_URL/project/sandbox/mapset/SNOMEDCT_US-ICD10CM/mappings?query=to.name:diabetes&limit=5" | jq
```

See sample payload data from this call in [`samples/find-mapset-mappings-by-query.txt`](samples/find-mapset-mappings-by-query.txt)

[Back to Top](#termhub-in-5-minutes-curl-tutorial)

### Find project mappings

Find mappings matching a query within a specified project across all mapsets. This 
example uses paging to get only the first 5 results.

```
curl -s -H "Authorization: Bearer $token" "$API_URL/project/sandbox/mapping?query=to.name:diabetes&limit=5" | jq
```

See sample payload data from this call in [`samples/find-mappings-by-query.txt`](samples/find-mappings-by-query.txt)

[Back to Top](#termhub-in-5-minutes-curl-tutorial)

### Get subsets

Return all loaded subsets currently hosted by the API.  This call also takes
search parameters such as query, limit, offset, sort, and ascending to allow searching
across available subsets.

```
curl -H "Authorization: Bearer $token" "$API_URL/subset" | jq
```

See sample payload data from this call in [`samples/get-subsets.txt`](samples/get-subsets.txt)

[Back to Top](#termhub-in-5-minutes-curl-tutorial)

### Get project subsets

Return all subsets for the specified project identified by either projectId or projectLabel.

```
curl -H "Authorization: Bearer $token" "$API_URL/project/sandbox/subset" | jq
```

See sample payload data from this call in [`samples/get-project-subsets.txt`](samples/get-project-subsets.txt)

[Back to Top](#termhub-in-5-minutes-curl-tutorial)


### Get subset

Return a specific subset by its id. The UUID below is an example
that may or may not work.  The idea is to take one of the subset ids returned
by the previous call and you can then look up subset info specifically for that
UUID.

```
curl -H "Authorization: Bearer $token" "$API_URL/subset/57d8f6ee-a79c-4dba-b831-8ff6044cdfe6" | jq
```

See sample payload data from this call in [`samples/get-subset.txt`](samples/get-subset.txt)

[Back to Top](#termhub-in-5-minutes-curl-tutorial)


### Export subset

Export zip file of a subset in a particular format.  Currently only format=native is
supported.

```
curl -o SNOMEDCT_US-MODEL.zip -H "Authorization: Bearer $token" "$API_URL/project/sandbox/subset/SNOMEDCT_US-MODEL/export?format=native"
```

No payload sample as the output is a .zip file.

[Back to Top](#termhub-in-5-minutes-curl-tutorial)

### Get subset members for project subset

Return members of a specific subset by its id. The UUID below is an example
that may or may not work.  The idea is to take one of the subset ids returned
by the previous call and you can then look up subset info specifically for that
UUID.

```
curl -H "Authorization: Bearer $token" "$API_URL/project/sandbox/subset/2a545e12-04eb-48ee-b988-c17346b4e05f/member" | jq
```

See sample payload data from this call in [`samples/get-subset-members-for-project-subset.txt`](samples/get-subset-members-for-project-subset.txt)

[Back to Top](#termhub-in-5-minutes-curl-tutorial)

### Compute new codes since prior version (slow)

Compute the set of new concept codes in a terminology since a prior version date. This
operation can be slow for large terminologies.

```
curl -H "Authorization: Bearer $token" "$API_URL/terminology/33c1b4dc-bab4-4194-b79b-aafe5e07fd19/history/20250301/concepts/new" | jq
```

See sample payload data from this call in [`samples/get-terminology-history-new-concepts.txt`](samples/get-terminology-history-new-concepts.txt)

[Back to Top](#termhub-in-5-minutes-curl-tutorial)

### Compute retired codes since prior version (slow)

Compute the set of retired concept codes in a terminology since a prior version date. This
operation can be slow for large terminologies.

```
curl -H "Authorization: Bearer $token" "$API_URL/terminology/33c1b4dc-bab4-4194-b79b-aafe5e07fd19/history/20250301/concepts/retired" | jq
```

See sample payload data from this call in [`samples/get-terminology-history-retired-concepts.txt`](samples/get-terminology-history-retired-concepts.txt)

[Back to Top](#termhub-in-5-minutes-curl-tutorial)
