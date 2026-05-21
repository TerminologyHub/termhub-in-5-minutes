Termhub in 5 Minutes: python Tutorial
===================================================

This tutorial shows how to use Python programming language to access content from the TermHub Terminology API.
All the operations describes here perform a GET request.

Prerequisites
-------------

* Python 3.10+

* The generated Python client needs the libraries in `requirements.txt`.
    * From this directory, run `python -m pip install --user -r requirements.txt`.
    * From the project root, run `make python-deps`.

The various scripts make use of the `python-examples/config.ini` file to load necessary information that is uniform
across all tests.

Sample Python Calls
-----------------

The following examples are exhibited by various unit tests defined in the code in `python-examples`.
All commands to run these tests should be run from that directory.

- [Login](#login)
- [Get terminologies](#get-terminologies)
- [Get project terminologies](#get-project-terminologies)
- [Get specific terminology](#get-terminology)
- [Export terminology](#export-terminology)
- [Get concept by code](#get-concept-by-code)
- [Get concept by code with explicit include parameter](#get-concept-by-code-with-include)
- [Get concept relationships by code](#get-concept-relationships)
- [Get concept inverse relationships by code](#get-concept-inverse-relationships)
- [Get concept trees](#get-treepos)
- [Find concepts by search term (use paging to get only first 5 results)](#find-concepts)
- [Find concepts by search term with explicit include parameter](#find-concepts-include)
- [Find concepts by search term and expression](#find-concepts-expr)
- [Find terms by search term](#find-terms-by-search-term)
- [Support autocomplete/typeahead for first few characters typed](#support-autocompletetypeahead-for-first-few-characters-typed)
- [Get mapsets](#get-mapsets)
- [Get subsets](#get-subsets)
- [Get project mapsets](#get-project-mapsets)
- [Get project subsets](#get-project-subsets)
- [Get specific mapset](#get-specific-mapset)
- [Get specific subset](#get-specific-subset)
- [Export mapset](#export-mapset)
- [Export subset](#export-subset)
- [Get concept mappings by terminology and code](#get-concept-mappings-by-terminology-and-code)
- [Get subset members for project subset](#get-subset-members)
- [Find project mappings for mapset](#find-project-mappings-for-mapset)
- [Find project mappings](#find-project-mappings)
- [Find project subset members](#find-project-subset-members)
- [Compute new codes since prior version (slow)](#compute-new-codes-since-prior-version)
- [Compute retired codes since prior version (slow)](#compute-retired-codes-since-prior-version)

Run tests automatically
-----------------------

To automatically discover and run the pytest commands listed in this README, run the helper script from this directory:

```
python python_check.py
```

From the project root, this is also available as `make check-python`.
The helper writes the sample output emitted by each test to the named file under `samples/` linked below that test.

### Login [MUST BE RUN FIRST]

Login and acquire an access token for a username and password.
Set `TERMHUB_USER` and `TERMHUB_PASSWORD` in the environment, or set username and password in `config.ini`.
The test writes the token to `temp_token.txt` without printing it. The file is ignored by git, and later Python test commands automatically reuse it when `TERMHUB_TOKEN` or `TOKEN` is not already set.

To set credentials in the environment, open a terminal and run the two commands for your operating system. Replace `<username>` and `<password>` with your TermHub username and password, without the angle brackets. Then run the pytest command in that same terminal window.

```bash
export TERMHUB_USER=<username>
export TERMHUB_PASSWORD=<password>
```

On Windows PowerShell:

```powershell
$env:TERMHUB_USER="<username>"
$env:TERMHUB_PASSWORD="<password>"
```

```
pytest tests/test_login.py::TestLogin::test_login
```

See sample output from this test in [`samples/login.txt`](samples/login.txt).

If you already have a bearer token, set `TERMHUB_TOKEN` or `TOKEN` instead of running the login test.
If you run `python python_check.py`, the helper uses `temp_token.txt` during the run and removes it when the run finishes.

<a name="get-terminologies"/>

### Get terminologies

Return all loaded terminologies currently hosted by the API. This call also takes
search parameters such as query, limit, offset, sort, and ascending to allow searching
across available terminologies.

```
pytest tests/test_terminology_api.py::TestTerminologyApi::test_get_terminologies
```

See sample output from this test in [`samples/get-terminologies.txt`](samples/get-terminologies.txt).

[Back to Top](#termhub-in-5-minutes-python-tutorial)

<a name="get-project-terminologies"/>

### Get project terminologies

Return all terminologies for the specified project identified by either projectId or projectLabel.

```
pytest tests/test_terminology_api.py::TestTerminologyApi::test_get_project_terminologies
```

See sample output from this test in [`samples/get-terminologies-sandbox.txt`](samples/get-terminologies-sandbox.txt).

[Back to Top](#termhub-in-5-minutes-python-tutorial)

<a name="get-terminology"/>

### Get terminology

Return a specific terminology by its terminologyId. 

```
pytest tests/test_terminology_api.py::TestTerminologyApi::test_get_specific_terminology
```

See sample output from this test in [`samples/get-terminology.txt`](samples/get-terminology.txt).

[Back to Top](#termhub-in-5-minutes-python-tutorial)

<a name="export-terminology"/>

### Export terminology

Export zip file of a terminology in a particular format. Currently only format=native is
supported.

```
pytest tests/test_terminology_api.py::TestTerminologyApi::test_export_terminologies
```

See sample output from this test in [`samples/export-terminology.txt`](samples/export-terminology.txt).

[Back to Top](#termhub-in-5-minutes-python-tutorial)

<a name="get-concept-by-code"/>

### Get concept by code

Look up concept information for a given terminology and code.

```
pytest tests/test_concept_by_code_api.py::TestConceptByCodeApi::test_get_concept_by_code
```

See sample output from this test in [`samples/get-concept-by-code.txt`](samples/get-concept-by-code.txt).

[Back to Top](#termhub-in-5-minutes-python-tutorial)

<a name="get-concept-by-code-with-include"/>

### Get concept by code with explicit include parameter

Look up concept information for a given terminology and code and use an explicit include parameter to control how much
data to send back. The include parameter has a few helpful shortcut values
(minimal, summary, full) and also allows you to individually select parts of the full concept model
that you are interested in. For more information see [INCLUDE.md](../doc/INCLUDE.md "INCLUDE.md").

```
pytest tests/test_concept_by_code_api.py::TestConceptByCodeApi::test_get_concept_by_code_with_include_param
```

See sample output from this test in [`samples/get-concept-by-code-with-include.txt`](samples/get-concept-by-code-with-include.txt).

[Back to Top](#termhub-in-5-minutes-python-tutorial)

<a name="get-concept-relationships"/>

### Get concept relationships by code

Get concept relationships for a terminology and code. In this case it resolves
relationships that originate "from" this concept code and contains information about
the concepts those relationships point "to" on the other side. For example, a child
concept pointing to its parent.

```
pytest tests/test_concept_by_code_api.py::TestConceptByCodeApi::test_get_concept_relationships_by_code
```

See sample output from this test in [`samples/get-concept-relationships.txt`](samples/get-concept-relationships.txt).

[Back to Top](#termhub-in-5-minutes-python-tutorial)

<a name="get-concept-inverse-relationships"/>

### Get concept inverse relationships by code

Get concept inverse relationships for a terminology and code. In this case it resolves
relationships that point "to" this concept code and contains information about concepts
those relationships originate "from" on the other side. For example, a parent concept
being pointed to from a child.

```
pytest tests/test_concept_by_code_api.py::TestConceptByCodeApi::test_get_concept_inverse_relationships_by_code
```

See sample output from this test in [`samples/get-concept-inverse-relationships.txt`](samples/get-concept-inverse-relationships.txt).

[Back to Top](#termhub-in-5-minutes-python-tutorial)

<a name="get-treepos"/>

### Get concept tree positions

Get concept tree positions for a terminology and code. For classification
hierarchies, you would expect to see just a single tree position. But for
more complex poly-hierarchies you'd likely expect to see multiple tree positions -
each one with a different path to the root concept.

```
pytest tests/test_concept_by_code_api.py::TestConceptByCodeApi::test_get_concept_trees
```

See sample output from this test in [`samples/get-concept-treepos.txt`](samples/get-concept-treepos.txt).

[Back to Top](#termhub-in-5-minutes-python-tutorial)

<a name="find-concepts"/>

### Find concepts by search term

Find concepts matching a search term within a specified terminology. This
example uses paging to get only the first 5 results.

```
pytest tests/test_concept_api.py::TestConceptApi::test_get_concept_by_search_term
```

See sample output from this test in [`samples/find-concepts-by-search-term.txt`](samples/find-concepts-by-search-term.txt).

[Back to Top](#termhub-in-5-minutes-python-tutorial)

<a name="find-concepts"/>

### Find concepts by search term with explicit include parameter

This is the same as the example above but with the use of an explicit include
parameter to show that additional data can be loaded with searches.

```
pytest tests/test_concept_api.py::TestConceptApi::test_get_concept_by_query_and_include_param
```

See sample output from this test in [`samples/find-concepts-by-search-term-include.txt`](samples/find-concepts-by-search-term-include.txt).

[Back to Top](#termhub-in-5-minutes-python-tutorial)

<a name="find-concepts-expr"/>

### Find concepts by search term and expression

Find concepts matching a search term within a specified terminology and constrain
the search results by an expression. This example uses paging to get only the first
10 results.

NOTE: the expression we are using is <<64572001 (descendants-or-self of the "Disease"
concept in SNOMED).

```
pytest tests/test_concept_api.py::TestConceptApi::test_get_concept_from_query_and_expression
```

See sample output from this test in [`samples/find-concepts-by-search-term-expr.txt`](samples/find-concepts-by-search-term-expr.txt).

[Back to Top](#termhub-in-5-minutes-python-tutorial)

<a name="find-terms"/>

### Find terms by search term

Find terms matching a search term within a specified terminology. This
example uses paging to get only the first 5 results. While in many instances it
is most useful to directly find concepts with matching terms, this call allows
users to isolate exactly those terms that resolve from a search.

```
pytest tests/test_term_api.py::TestTermApi::test_find_terms_by_search_term
```

See sample output from this test in [`samples/find-terms-by-search-term.txt`](samples/find-terms-by-search-term.txt).

[Back to Top](#termhub-in-5-minutes-python-tutorial)

<a name="autocomplete"/>

### Support autocomplete/typeahead for first few characters typed

To support an autocomplete or typeahead user interface feature for terminology
searching, there is an autocomplete end point that supports taking a few characters
and finding possible matches with only a few starting characters. The background
algorithm is based on edge ngrams.

```
pytest tests/test_term_api.py::TestTermApi::test_autocomplete_and_typeahead
```

See sample output from this test in [`samples/autocomplete-search-term.txt`](samples/autocomplete-search-term.txt).

[Back to Top](#termhub-in-5-minutes-python-tutorial)

### Get mapsets

Return all loaded mapsets currently hosted by the API. This call also takes
search parameters such as query, limit, offset, sort, and ascending to allow searching
across available mapsets.

```
pytest tests/test_mapset_api.py::TestMapsetApi::test_find_mapsets
```

See sample output from this test in [`samples/get-mapsets.txt`](samples/get-mapsets.txt).

[Back to Top](#termhub-in-5-minutes-python-tutorial)

### Get subsets

Return all loaded subsets currently hosted by the API. This call also takes
search parameters such as query, limit, offset, sort, and ascending to allow searching
across available subsets.

```
pytest tests/test_subset_api.py::TestSubsetApi::test_find_subsets
```

See sample output from this test in [`samples/get-subsets.txt`](samples/get-subsets.txt).

[Back to Top](#termhub-in-5-minutes-python-tutorial)

### Get project mapsets

Return all mapsets for the specified project identified by either projectId or projectLabel.

```
pytest tests/test_mapset_api.py::TestMapsetApi::test_get_project_mapsets
```

See sample output from this test in [`samples/get-mapsets-sandbox.txt`](samples/get-mapsets-sandbox.txt).

[Back to Top](#termhub-in-5-minutes-python-tutorial)

### Get project subsets

Return all subsets for the specified project identified by either projectId or projectLabel.

```
pytest tests/test_subset_api.py::TestSubsetApi::test_get_project_subsets
```

See sample output from this test in [`samples/get-subsets-sandbox.txt`](samples/get-subsets-sandbox.txt).

[Back to Top](#termhub-in-5-minutes-python-tutorial)

### Get specific mapset

Return a specific mapset by its mapsetId (UUID) obtained from a previous call.

```
pytest tests/test_mapset_api.py::TestMapsetApi::test_get_mapset
```

See sample output from this test in [`samples/get-mapset-snomedct_us-icd10cm.txt`](samples/get-mapset-snomedct_us-icd10cm.txt).

[Back to Top](#termhub-in-5-minutes-python-tutorial)

### Get specific subset

Return a specific subset by its subsetId (UUID) obtained from a previous call.

```
pytest tests/test_subset_api.py::TestSubsetApi::test_get_subset
```

See sample output from this test in [`samples/get-subset.txt`](samples/get-subset.txt).

[Back to Top](#termhub-in-5-minutes-python-tutorial)

### Export mapset

Export zip file of a mapset in a particular format. Currently only format=native is
supported.

```
pytest tests/test_mapset_api.py::TestMapsetApi::test_export_project_mapset
```

See sample output from this test in [`samples/export-mapset.txt`](samples/export-mapset.txt).

[Back to Top](#termhub-in-5-minutes-python-tutorial)

### Export subset

Export zip file of a subset in a particular format. Currently only format=native is
supported.

```
pytest tests/test_subset_api.py::TestSubsetApi::test_export_project_subset
```

See sample output from this test in [`samples/export-subset.txt`](samples/export-subset.txt).

[Back to Top](#termhub-in-5-minutes-python-tutorial)

### Get concept mappings by terminology and code

Get mappings for a specific concept identified by terminology and code.

```
pytest tests/test_concept_by_code_api.py::TestConceptByCodeApi::test_get_concept_mappings
```

See sample output from this test in [`samples/get-concept-mappings.txt`](samples/get-concept-mappings.txt).

[Back to Top](#termhub-in-5-minutes-python-tutorial)

### Get subset members for project subset

Return members for a specified project subset.

```
pytest tests/test_subset_api.py::TestSubsetApi::test_find_project_subset_members
```

See sample output from this test in [`samples/get-subset-members-for-project-subset.txt`](samples/get-subset-members-for-project-subset.txt).

[Back to Top](#termhub-in-5-minutes-python-tutorial)

### Find project mappings for mapset

Search mappings within a project-scoped mapset using a query string and paging.

```
pytest tests/test_mapset_api.py::TestMapsetApi::test_find_project_mapset_mappings
```

See sample output from this test in [`samples/find-mapset-mappings-by-query.txt`](samples/find-mapset-mappings-by-query.txt).

[Back to Top](#termhub-in-5-minutes-python-tutorial)

### Find project mappings

Search mappings across a project using a query string and paging.

```
pytest tests/test_mapset_api.py::TestMapsetApi::test_find_project_mappings
```

See sample output from this test in [`samples/find-mappings-by-query.txt`](samples/find-mappings-by-query.txt).

[Back to Top](#termhub-in-5-minutes-python-tutorial)

### Find project subset members

Search members within a project subset using a query string and paging.

```
pytest tests/test_subset_api.py::TestSubsetApi::test_find_project_subset_members
```

See sample output from this test in [`samples/find-project-subset-members.txt`](samples/find-project-subset-members.txt).

[Back to Top](#termhub-in-5-minutes-python-tutorial)

### Compute new codes since prior version (slow)

WARNING: This call could take over a minute to complete. Test with caution.

Compute the set of new concept codes in a terminology since a prior version date. This
operation can be slow for large terminologies.

```
pytest tests/test_history_api.py::TestHistoryApi::test_get_terminology_history_new_concepts
```

See sample output from this test in [`samples/get-terminology-history-new-concepts.txt`](samples/get-terminology-history-new-concepts.txt).

[Back to Top](#termhub-in-5-minutes-python-tutorial)

### Compute retired codes since prior version (slow)

WARNING: This call could take over a minute to complete. Test with caution.

Compute the set of retired concept codes in a terminology since a prior version date. This
operation can be slow for large terminologies.

```
pytest tests/test_history_api.py::TestHistoryApi::test_get_terminology_history_retired_concepts
```

See sample output from this test in [`samples/get-terminology-history-retired-concepts.txt`](samples/get-terminology-history-retired-concepts.txt).

[Back to Top](#termhub-in-5-minutes-python-tutorial)
