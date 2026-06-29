# DBpedia SPARQL Movie Explorer

A reproducible Python project for exploring movie-related knowledge graph data from DBpedia using SPARQL.

The project started as an educational Jupyter notebook and has been reorganized into a clean GitHub-ready structure with reusable Python modules, a documented notebook workflow, and optional CSV/Turtle exports.

## Objectives

- Query RDF knowledge graphs with SPARQL from Python.
- Retrieve DBpedia movie metadata such as titles, release years, directors, genres, runtime, budget, gross revenue, actors, countries, and languages.
- Demonstrate core SPARQL patterns including `SELECT`, `FILTER`, `GROUP BY`, `HAVING`, `UNION`, `LIMIT`, `OFFSET`, and `CONSTRUCT`.
- Discover DBpedia film properties, genres, and subclasses.
- Export tabular query results to CSV and RDF subgraphs to Turtle.

## Technologies Used

- Python
- Jupyter Notebook
- pandas
- SPARQLWrapper
- RDFLib
- DBpedia SPARQL endpoint

## Project Structure

```text
dbpedia-sparql-movie-explorer/
├── README.md
├── requirements.txt
├── .gitignore
├── docs/
│   └── query_catalog.md
├── notebooks/
│   └── dbpedia_sparql_movie_explorer.ipynb
├── outputs/
│   └── .gitkeep
└── src/
    ├── __init__.py
    ├── analysis.py
    ├── config.py
    ├── queries.py
    └── sparql_client.py
```

## Installation

From the project root:

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

On Windows PowerShell:

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements.txt
```

## How to Run the Notebook

```bash
jupyter notebook notebooks/dbpedia_sparql_movie_explorer.ipynb
```

Run the cells from top to bottom. The notebook imports reusable code from `src/` and sends live queries to the public DBpedia SPARQL endpoint.

## Example Queries

```python
from src.sparql_client import run_sparql
from src import queries

movies = run_sparql(queries.list_movies(limit=10))
movies
```

```python
spielberg = run_sparql(queries.movies_by_director("Steven Spielberg", limit=25))
spielberg[["title", "year"]].head()
```

```python
from src.sparql_client import run_construct

graph = run_construct(queries.construct_recent_films_subgraph(since_date="2020-01-01"))
len(graph)
```

## Example Outputs

Typical `SELECT` queries return pandas DataFrames. For example:

| Query | Main columns |
|---|---|
| `list_movies()` | `film`, `title`, `year` |
| `movies_with_runtime_and_genre()` | `film`, `title`, `runtime`, `genreLabel` |
| `movies_with_budget_and_gross()` | `film`, `title`, `budget`, `gross` |
| `geographic_coverage()` | `countryLabel`, `count` |

Optional exports:

```python
from src.analysis import export_dataframe, export_graph_turtle

export_dataframe(movies, "movies_sample.csv")
export_graph_turtle(graph, "recent_films_subgraph.ttl")
```

Generated CSV and Turtle files are written to `outputs/` and ignored by Git.

## Limitations

- Results depend on the public DBpedia endpoint, which may be temporarily slow, unavailable, or rate limited.
- DBpedia movie data is community-curated and can be incomplete, duplicated, multilingual, or inconsistently typed.
- Some infobox properties, such as budget, gross revenue, rating, and votes, may appear under `dbo:` or `dbp:` and may require cleaning.
- Runtime values are stored as RDF literals and are converted into minutes in the average-runtime query.
- This project uses DBpedia only and does not add external datasets.

## Future Improvements

- Add automated tests for query builders and result parsing.
- Add a command-line interface for running named queries.
- Cache selected query results locally for offline classroom demonstrations.
- Add charts for release-year trends, director counts, and geographic coverage.
- Add optional Wikidata comparison queries for data quality discussion.

## Author

- Name:  Mustapha HARRACHI
- Purpose: Academic portfolio, CV project, and knowledge graph learning resource