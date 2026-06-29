# Query Catalog

This catalog maps each notebook example to the reusable query builder in
`src/queries.py`.

| # | Notebook topic | Query builder | SPARQL concept |
|---|---|---|---|
| 1 | List movies with title and release year | `list_movies()` | Basic `SELECT`, labels, optional dates |
| 2 | Find movies directed by Steven Spielberg | `movies_by_director()` | Resource relationships and text filters |
| 3 | Find movies released after 2020 | `movies_released_after()` | Numeric filtering |
| 4 | Count total movies | `count_movies()` | `COUNT(DISTINCT ...)` |
| 5 | List runtime and genre | `movies_with_runtime_and_genre()` | Optional metadata |
| 6 | Retrieve French abstracts | `movies_with_french_abstracts()` | Language-tagged literals |
| 7 | Sort movies by release year | `movies_sorted_by_release_year()` | `ORDER BY DESC` |
| 8 | Count movies per year | `count_movies_per_year()` | `GROUP BY` |
| 9 | Retrieve budget and gross revenue | `movies_with_budget_and_gross()` | Multiple DBpedia vocabularies |
| 10 | Find movies by genre | `movies_by_genre()` | Keyword filtering |
| 11 | Find high-budget movies | `movies_with_min_budget()` | Cleaning mixed literal values |
| 12 | Retrieve main actors | `movies_with_main_actors()` | Actor relationships |
| 13 | Director or producer search | `movies_by_director_or_producer()` | `UNION` |
| 14 | Country and original language | `movies_with_country_and_language()` | Production metadata |
| 15 | Count movies per director | `count_movies_per_director()` | Aggregation |
| 16 | Search titles with regex | `search_titles()` | `REGEX` |
| 17 | Pagination | `paginated_movies()` | `LIMIT` and `OFFSET` |
| 18 | Compute average runtime | `average_runtime()` | `BIND`, numeric conversion, `AVG` |
| 19 | Directors with more than five movies | `prolific_directors()` | `HAVING` |
| 20 | Build a recent-film subgraph | `construct_recent_films_subgraph()` | `CONSTRUCT` |
| 21 | Retrieve rating and votes | `movies_with_rating_and_votes()` | Optional infobox properties |
| 22 | Discover film properties | `discover_film_properties()` | Schema discovery |
| 23 | Find subclasses of Film | `subclasses_of_film()` | Class hierarchy traversal |
| 24 | List movie genres | `list_movie_genres()` | Controlled vocabulary discovery |
| 25 | Geographic coverage | `geographic_coverage()` | Country-level aggregation |

