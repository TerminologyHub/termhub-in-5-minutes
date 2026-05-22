# Termhub in 5 minutes: Java Tutorial

This tutorial shows how to use a locally defined Java client to interact with the EVSREST API.

## Prerequisites

- JDK 11+ must be installed
- Gradle (7.2+)

The API URL for the TermHub is:

`export API_URL=https://api.terminologyhub.com`

Run this command before the sample curl calls below as they expect $API_URL to be set.

## Building the Code

It is possible that your file permissions may not be set up correctly to run the ./gradlew commands. If you run into any errors regarding permissions, run the following command from the `java-examples` directory:

```
chmod 755 ./gradlew
```

This should explicitly set read, write, and execute permissions for running the ./gradlew commands.

Once permissions are set, building the java-examples should be as simple as running the following command from
this directory.

```
./gradlew clean build
```

This will invoke Gradle to build the model objects and the clients themselves and then
will also run the unit tests which demonstrate use of the client to make actual API
calls against Termhub.

If you only want to build (for example to run the tests separately) then run:

```
./gradlew clean build -x test
```

This will build the model objects and clients, while not running the tests.

### Authentication

IMPORTANT: Termhub API requires a Bearer Token authentication. Set credentials in the environment before running tests. This means opening a terminal, running the two commands for your operating system, and then running the Gradle test command in that same terminal window. Replace `<username>` and `<password>` with your TermHub username and password, without the angle brackets. These settings only apply to the current terminal session, so set them again if you open a new terminal.

```bash
export TERMHUB_USER=<username>
export TERMHUB_PASSWORD=<password>
```

On Windows PowerShell:

```powershell
$env:TERMHUB_USER="<username>"
$env:TERMHUB_PASSWORD="<password>"
```

Gradle project properties `-Pusername=... -Ppassword=...` are still accepted for ad hoc local runs so older commands keep working. Prefer the environment variables above because passwords passed as command-line arguments can be visible to local process-list tools.

Do not put real credentials into `build.gradle`. The Java tests fail fast when credentials are missing instead of using editable default username/password placeholders.

Note that failure to properly set up this authentication <b>will result in all calls to the Termhub API failing with a 403 error.</b>

## Run Checks and Samples

To automatically run the Gradle test commands listed in this README and refresh sample output files:

```bash
python java_check.py
```

From the project root, this is also available as `make check-java` or as part of `make resample`.
The helper uses `gradlew.bat` on Windows and `./gradlew` on macOS/Linux.

### Sample Java tests
-----------------

The following examples can be typed into the command line of any terminal that has Java and Gradle available. They assume credentials are set in the environment.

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
- [Find project concepts by search term (use paging to get only first 5 results)](#find-project-concepts-by-search-term)
- [Find project concepts by search term with explicit include parameter](#find-project-concepts-by-search-term-with-explicit-include-parameter)
- [Find project concepts by search term and expression](#find-project-concepts-by-search-term-and-expression)
- [Find terms by search term](#find-terms-by-search-term)
- [Support autocomplete/typeahead for first few characters typed](#support-autocomplete-typeahead-for-first-few-characters-typed)
- [Get mapsets](#get-mapsets)
- [Get subsets](#get-subsets)
- [Get project mapsets](#get-project-mapsets)
- [Get project subsets](#get-project-subsets)
- [Get specific mapset](#get-specific-mapset)
- [Get specific subset](#get-specific-subset)
- [Export mapset](#export-mapset)
- [Export subset](#export-subset)
- [Get concept mappings by terminology and code](#get-concept-mappings-by-terminology-and-code)
- [Get subset members for project subset](#get-subset-members-for-project-subset)
- [Find project mappings for mapset](#find-project-mappings-for-mapset)
- [Find project mappings](#find-project-mappings)
- [Find project subset members](#find-project-subset-members)
- [Compute new codes since prior version (slow)](#compute-new-codes-since-prior-version)
- [Compute retired codes since prior version (slow)](#compute-retired-codes-since-prior-version)

### Login

Login and acquire an access token for a username and password. This test validates
that authentication works, but it does not print or save the token. The other Java
tests authenticate themselves from the same environment credentials.

```
./gradlew test --tests api.AuthApiTest.authTest
```

[Back to Top](#termhub-in-5-minutes-java-tutorial)

### Get terminologies

Return all loaded terminologies currently hosted by the API.  This call also takes
search parameters such as query, limit, offset, sort, and ascending to allow searching
across available terminologies.

```
./gradlew test --tests api.TerminologyApiTest.findTerminologiesTest
```

See sample payload data from this call in [`samples/get-terminologies.txt`](samples/get-terminologies.txt)

[Back to Top](#termhub-in-5-minutes-java-tutorial)

### Get project terminologies

Return all terminologies for the specified project identified by either projectId or projectLabel.

```
./gradlew test --tests api.TerminologyApiTest.getProjectTerminologiesTest
```

See sample payload data from this call in [`samples/get-terminologies-sandbox.txt`](samples/get-terminologies-sandbox.txt)

[Back to Top](#termhub-in-5-minutes-java-tutorial)

### Get terminology

Return a specific terminology by its terminologyId. The UUID below is an example
that may or may not work.  The idea is to take one of the terminology ids returned
by the previous call and you can then look up terminology info specifically for that
UUID.

```
./gradlew test --tests api.TerminologyApiTest.getTerminologyTest
```

See sample payload data from this call in [`samples/get-terminology-snomedct.txt`](samples/get-terminology-snomedct.txt)

[Back to Top](#termhub-in-5-minutes-java-tutorial)

### Export terminology

Export zip file of a terminology in a particular format.  Currently only format=native is
supported.

```
./gradlew test --tests api.TerminologyApiTest.exportTerminologyTest
```

No payload sample as the output is a .zip file.

[Back to Top](#termhub-in-5-minutes-java-tutorial)

### Get concept by code

Look up concept information for a given terminology and code. This call will return only the most basic information on the concept.

```
./gradlew test --tests api.ConceptByCodeApiTest.getMinimalConceptTest
```

See sample payload data from this call in [`samples/get-concept-by-code.txt`](samples/get-concept-by-code.txt)

[Back to Top](#termhub-in-5-minutes-java-tutorial)

### Get concept by code with explicit include parameter

Look up concept information for a given terminology and code and use an explicit include parameter to control how much data to send back.  The include parameter has a few helpful shortcut values
(minimal, summary, full) and also allows you to individually select parts of the full concept model
that you are interested in.  For more information see [INCLUDE.md](../doc/INCLUDE.md "INCLUDE.md").

```
./gradlew test --tests api.ConceptByCodeApiTest.getFullConceptTest
```

See sample payload data from this call in [`samples/get-concept-by-code-with-include.txt`](samples/get-concept-by-code-with-include.txt)

[Back to Top](#termhub-in-5-minutes-java-tutorial)

### Get concept relationships by code

Get concept relationships for a terminology and code. In this case it resolves
relationships that originate "from" this concept code and contains information about
the concepts those relationships point "to" on the other side. For example, a child
concept pointing to its parent.

```
./gradlew test --tests api.ConceptByCodeApiTest.findConceptRelationshipsTest
```

See sample payload data from this call in [`samples/get-concept-relationships.txt`](samples/get-concept-relationships.txt)

[Back to Top](#termhub-in-5-minutes-java-tutorial)

### Get concept inverse relationships by code

Get concept inverse relationships for a terminology and code. In this case it resolves
relationships that point "to" this concept code and contains information about concepts
those relationships originate "from" on the other side.  For example, a parent concept
being pointed to from a child.

```
./gradlew test --tests api.ConceptByCodeApiTest.findConceptInverseRelationshipsTest
```

See sample payload data from this call in [`samples/get-concept-inverse-relationships.txt`](samples/get-concept-inverse-relationships.txt)

[Back to Top](#termhub-in-5-minutes-java-tutorial)

### Get concept trees

Get concept tree positions for a terminology and code. For classification
hierarchies, you would expect to see just a single tree position.  But for
more complex poly-hierarchies you'd likely expect to see multiple tree positions -
each one with a different path to the root concept.

```
./gradlew test --tests api.ConceptByCodeApiTest.findTreePositionsTest
```

See sample payload data from this call in [`samples/get-concept-treepos.txt`](samples/get-concept-treepos.txt)

[Back to Top](#termhub-in-5-minutes-java-tutorial)

### Find project concepts by search term

Find concepts matching a search term within a specified terminology. This 
example uses paging to get only the first 5 results.

```
./gradlew test --tests api.ConceptApiTest.findProjectConceptsTest
```

See sample payload data from this call in [`samples/find-concepts-by-search-term.txt`](samples/find-concepts-by-search-term.txt)

[Back to Top](#termhub-in-5-minutes-java-tutorial)

### Find project concepts by search term with explicit include parameter

This is the same as the example above but with the use of an explicit include
parameter to show that additional data can be loaded with searches.

```
./gradlew test --tests api.ConceptApiTest.findProjectConceptsIncludeParentsTest
```

See sample payload data from this call in [`samples/find-concepts-by-search-term-include.txt`](samples/find-concepts-by-search-term-include.txt)

[Back to Top](#termhub-in-5-minutes-java-tutorial)

### Find project concepts by search term and expression

Find concepts matching a search term within a specified terminology and constrain
the search results by an expression. This example uses paging to get only the first 
10 results.

NOTE: the expression we are using is <<64572001 (descendants-or-self of the "Disease"
concept in SNOMED).  To work properly, the expression value has to be url encoded 
(See https://www.urlencoder.org/ for an online URL encoder):

```
./gradlew test --tests api.ConceptApiTest.findProjectConceptsWithExpressionTest
```

See sample payload data from this call in [`samples/find-concepts-by-search-term-expr.txt`](samples/find-concepts-by-search-term-expr.txt)

[Back to Top](#termhub-in-5-minutes-java-tutorial)

### Find terms by search term

Find terms matching a search term within a specified terminology. This 
example uses paging to get only the first 5 results.  While in many instances it
is most useful to directly find concepts with matching terms, this call allows
users to isolate exactly those terms that resolve from a search.

```
./gradlew test --tests api.TermApiTest.findTermsTest
```

See sample payload data from this call in [`samples/find-terms-by-search-term.txt`](samples/find-terms-by-search-term.txt)

[Back to Top](#termhub-in-5-minutes-java-tutorial)

### Support autocomplete/typeahead for first few characters typed

To support an autocomplete or typeahead user interface feature for terminology
searching, there is an autocomplete end point that supports taking a few characters
and finding possible matches with only a few starting characters. The background
algorithm is based on edge ngrams.

```
./gradlew test --tests api.TermApiTest.autocompleteTest
```

See sample payload data from this call in [`samples/autocomplete-search-term.txt`](samples/autocomplete-search-term.txt)

[Back to Top](#termhub-in-5-minutes-java-tutorial)

### Get mapsets

Return all loaded mapsets currently hosted by the API.  This call also takes
search parameters such as query, limit, offset, sort, and ascending to allow searching
across available mapsets.

```
./gradlew test --tests api.MapsetApiTest.findMapsetsTest
```

See sample payload data from this call in [`samples/get-mapsets.txt`](samples/get-mapsets.txt)

[Back to Top](#termhub-in-5-minutes-java-tutorial)

### Get subsets

Return all loaded subsets currently hosted by the API. This call also takes
search parameters such as query, limit, offset, sort, and ascending to allow searching
across available subsets.

```
./gradlew test --tests api.SubsetApiTest.findSubsetsTest
```

[Back to Top](#termhub-in-5-minutes-java-tutorial)

### Get project mapsets

Return all mapsets for the specified project identified by either projectId or projectLabel.

```
./gradlew test --tests api.MapsetApiTest.getProjectMapsetsTest
```

See sample payload data from this call in [`samples/get-mapsets-sandbox.txt`](samples/get-mapsets-sandbox.txt)

[Back to Top](#termhub-in-5-minutes-java-tutorial)

### Get project subsets

Return all subsets for the specified project identified by either projectId or projectLabel.

```
./gradlew test --tests api.SubsetApiTest.getProjectSubsetsTest
```

See sample payload data from this call in [`samples/get-subsets-sandbox.txt`](samples/get-subsets-sandbox.txt)

[Back to Top](#termhub-in-5-minutes-java-tutorial)


### Get specific mapset

Return a specific mapset by its id. The UUID below is an example
that may or may not work.  The idea is to take one of the mapset ids returned
by the previous call and you can then look up mapset info specifically for that
UUID.

```
./gradlew test --tests api.MapsetApiTest.getMapsetTest
```

See sample payload data from this call in [`samples/get-mapset-snomedct_us-icd10cm.txt`](samples/get-mapset-snomedct_us-icd10cm.txt)

[Back to Top](#termhub-in-5-minutes-java-tutorial)

### Get specific subset

Return a specific subset by its subsetId (UUID).

```
./gradlew test --tests api.SubsetApiTest.getSubsetTest
```

See sample payload data form this call in [`samples/get-subset.txt`](samples/get-subset.txt)

### Export mapset

Export zip file of a mapset in a particular format.  Currently only format=native is
supported.

```
./gradlew test --tests api.MapsetApiTest.exportMapsetTest
```

No payload sample as the output is a .zip file.

[Back to Top](#termhub-in-5-minutes-java-tutorial)

### Export mapset

Export zip file of a subset in a particular format.  Currently only format=native is
supported.

```
./gradlew test --tests api.SubsetApiTest.exportSubsetTest
```

No payload sample as the output is a .zip file.

[Back to Top](#termhub-in-5-minutes-java-tutorial)

### Get concept mappings by terminology and code

Get concept mappings for a terminology and code. In this case it resolves
mappings that originate "from" this concept code and contains information about
the concepts those mappings point "to" on the other side.

```
./gradlew test --tests api.ConceptByCodeApiTest.getConceptMappingsTest
```

See sample payload data from this call in [`samples/get-concept-mappings.txt`](samples/get-concept-mappings.txt)

[Back to Top](#termhub-in-5-minutes-java-tutorial)

### Get subset members for project subset

Return members for a specified project subset.

```
./gradlew test --tests api.SubsetApiTest.getSubsetMembersTest
```

[Back to Top](#termhub-in-5-minutes-java-tutorial)

### Find project mappings for mapset

Find mappings matching a query within a specified project and specified mapset. This 
example uses paging to get only the first 5 results.

```
./gradlew test --tests api.MapsetApiTest.findMapsetMappingsTest
```

See sample payload data from this call in [`samples/find-mapset-mappings-by-query.txt`](samples/find-mapset-mappings-by-query.txt)

[Back to Top](#termhub-in-5-minutes-java-tutorial)

### Find project mappings

Find mappings matching a query within a specified project across all mapsets. This 
example uses paging to get only the first 5 results.

```
./gradlew test --tests api.MapsetApiTest.findMappingsTest
```

See sample payload data from this call in [`samples/find-mappings-by-query.txt`](samples/find-mappings-by-query.txt)

[Back to Top](#termhub-in-5-minutes-java-tutorial)

### Find project subset members

Search members within a project subset using a query string and paging. This 
example uses paging to get only the first 5 results.

```
./gradlew test --tests api.SubsetApiTest.findProjectSubsetMembersTest
```

[Back to Top](#termhub-in-5-minutes-java-tutorial)

### Compute new codes since prior version (slow)

Compute the set of new concept codes in a terminology since a prior version date. This
operation can be slow for large terminologies.

```
./gradlew test --tests api.HistoryApiTest.getTerminologyHistoryNewConceptsTest
```

[Back to Top](#termhub-in-5-minutes-java-tutorial)

### Compute retired codes since prior version (slow)

Compute the set of retired concept codes in a terminology since a prior version date. This
operation can be slow for large terminologies.

```
./gradlew test --tests api.HistoryApiTest.getTerminologyHistoryRetiredConceptsTest
```

[Back to Top](#termhub-in-5-minutes-java-tutorial)
