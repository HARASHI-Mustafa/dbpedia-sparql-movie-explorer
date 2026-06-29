"""SPARQL query builders for DBpedia movie exploration."""

from __future__ import annotations


def _positive_int(value: int, name: str) -> int:
    integer = int(value)
    if integer <= 0:
        raise ValueError(f"{name} must be a positive integer.")
    return integer


def _non_negative_int(value: int, name: str) -> int:
    integer = int(value)
    if integer < 0:
        raise ValueError(f"{name} must be a non-negative integer.")
    return integer


def _limit_clause(limit: int | None) -> str:
    if limit is None:
        return ""
    return f"\nLIMIT {_positive_int(limit, 'limit')}"


def _limit_offset_clause(limit: int, offset: int = 0) -> str:
    return (
        f"\nLIMIT {_positive_int(limit, 'limit')} "
        f"OFFSET {_non_negative_int(offset, 'offset')}"
    )


def _sparql_string(value: str) -> str:
    escaped = str(value).replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def list_movies(limit: int = 10) -> str:
    return f"""
SELECT DISTINCT ?film ?title ?year WHERE {{
  ?film rdf:type dbo:Film ;
        rdfs:label ?title .

  OPTIONAL {{
    ?film dbo:releaseDate ?releaseDate .
    BIND(xsd:integer(SUBSTR(STR(?releaseDate), 1, 4)) AS ?yearFromDate)
  }}
  OPTIONAL {{
    ?film dbp:year ?yearRaw .
    BIND(SUBSTR(STR(?yearRaw), 1, 4) AS ?yearText)
    FILTER(REGEX(?yearText, "^[0-9]{{4}}$"))
    BIND(xsd:integer(?yearText) AS ?yearFromRaw)
  }}
  BIND(COALESCE(?yearFromDate, ?yearFromRaw) AS ?year)
  FILTER(langMatches(lang(?title), "EN"))
}}{_limit_clause(limit)}
""".strip()


def movies_by_director(director_name: str = "Steven Spielberg", limit: int = 200) -> str:
    name = _sparql_string(director_name.lower())
    return f"""
SELECT DISTINCT ?film ?title ?year WHERE {{
  ?film rdf:type dbo:Film ;
        dbo:director ?director ;
        rdfs:label ?title .
  ?director rdfs:label ?directorName .

  OPTIONAL {{
    ?film dbo:releaseDate ?releaseDate .
    BIND(xsd:integer(SUBSTR(STR(?releaseDate), 1, 4)) AS ?year)
  }}

  FILTER(langMatches(lang(?title), "EN"))
  FILTER(langMatches(lang(?directorName), "EN"))
  FILTER(CONTAINS(LCASE(STR(?directorName)), {name}))
}}{_limit_clause(limit)}
""".strip()


def movies_released_after(year: int = 2020, limit: int = 200) -> str:
    year = int(year)
    return f"""
SELECT DISTINCT ?film ?title ?year WHERE {{
  ?film rdf:type dbo:Film ;
        rdfs:label ?title .

  OPTIONAL {{
    ?film dbo:releaseDate ?releaseDate .
    BIND(xsd:integer(SUBSTR(STR(?releaseDate), 1, 4)) AS ?yearFromDate)
  }}
  OPTIONAL {{
    ?film dbp:year ?yearRaw .
    BIND(SUBSTR(STR(?yearRaw), 1, 4) AS ?yearText)
    FILTER(REGEX(?yearText, "^[0-9]{{4}}$"))
    BIND(xsd:integer(?yearText) AS ?yearFromRaw)
  }}
  BIND(COALESCE(?yearFromDate, ?yearFromRaw) AS ?year)

  FILTER(langMatches(lang(?title), "EN"))
  FILTER(BOUND(?year) && ?year > {year})
}}
ORDER BY DESC(?year)
{_limit_clause(limit).strip()}
""".strip()


def count_movies() -> str:
    return """
SELECT (COUNT(DISTINCT ?film) AS ?count) WHERE {
  ?film rdf:type dbo:Film .
}
""".strip()


def movies_with_runtime_and_genre(limit: int = 200) -> str:
    return f"""
SELECT DISTINCT ?film ?title ?runtime ?genreLabel WHERE {{
  ?film rdf:type dbo:Film ;
        rdfs:label ?title .
  OPTIONAL {{ ?film dbo:runtime ?runtime . }}
  OPTIONAL {{
    ?film dbo:genre ?genre .
    ?genre rdfs:label ?genreLabel .
    FILTER(langMatches(lang(?genreLabel), "EN"))
  }}
  FILTER(langMatches(lang(?title), "EN"))
}}{_limit_clause(limit)}
""".strip()


def movies_with_french_abstracts(limit: int = 200) -> str:
    return f"""
SELECT DISTINCT ?film ?title ?abstractFR WHERE {{
  ?film rdf:type dbo:Film ;
        rdfs:label ?title ;
        dbo:abstract ?abstractFR .
  FILTER(langMatches(lang(?title), "EN"))
  FILTER(langMatches(lang(?abstractFR), "FR"))
}}{_limit_clause(limit)}
""".strip()


def movies_sorted_by_release_year(limit: int = 200) -> str:
    return f"""
SELECT DISTINCT ?film ?title ?year ?directorName WHERE {{
  ?film rdf:type dbo:Film ;
        rdfs:label ?title .

  OPTIONAL {{
    ?film dbo:director ?director .
    ?director rdfs:label ?directorName .
    FILTER(langMatches(lang(?directorName), "EN"))
  }}
  OPTIONAL {{
    ?film dbo:releaseDate ?releaseDate .
    BIND(xsd:integer(SUBSTR(STR(?releaseDate), 1, 4)) AS ?year)
  }}

  FILTER(langMatches(lang(?title), "EN"))
}}
ORDER BY DESC(?year)
{_limit_clause(limit).strip()}
""".strip()


def count_movies_per_year(limit: int | None = None) -> str:
    return f"""
SELECT ?year (COUNT(DISTINCT ?film) AS ?count) WHERE {{
  ?film rdf:type dbo:Film .

  OPTIONAL {{
    ?film dbo:releaseDate ?releaseDate .
    BIND(xsd:integer(SUBSTR(STR(?releaseDate), 1, 4)) AS ?yearFromDate)
  }}
  OPTIONAL {{
    ?film dbp:year ?yearRaw .
    BIND(SUBSTR(STR(?yearRaw), 1, 4) AS ?yearText)
    FILTER(REGEX(?yearText, "^[0-9]{{4}}$"))
    BIND(xsd:integer(?yearText) AS ?yearFromRaw)
  }}
  BIND(COALESCE(?yearFromDate, ?yearFromRaw) AS ?year)
  FILTER(BOUND(?year))
}}
GROUP BY ?year
ORDER BY ?year
{_limit_clause(limit).strip()}
""".strip()


def movies_with_budget_and_gross(limit: int = 200) -> str:
    return f"""
SELECT DISTINCT ?film ?title ?budget ?gross WHERE {{
  ?film rdf:type dbo:Film ;
        rdfs:label ?title .

  OPTIONAL {{ ?film dbo:budget ?budgetDbo . }}
  OPTIONAL {{ ?film dbp:budget ?budgetDbp . }}
  OPTIONAL {{ ?film dbo:gross ?grossDbo . }}
  OPTIONAL {{ ?film dbp:gross ?grossDbp . }}

  BIND(COALESCE(?budgetDbo, ?budgetDbp) AS ?budget)
  BIND(COALESCE(?grossDbo, ?grossDbp) AS ?gross)

  FILTER(langMatches(lang(?title), "EN"))
}}{_limit_clause(limit)}
""".strip()


def movies_by_genre(genre_keyword: str = "science", limit: int = 200) -> str:
    keyword = _sparql_string(genre_keyword.lower())
    return f"""
SELECT DISTINCT ?film ?title ?genreLabel WHERE {{
  ?film rdf:type dbo:Film ;
        rdfs:label ?title ;
        dbo:genre ?genre .
  ?genre rdfs:label ?genreLabel .

  FILTER(langMatches(lang(?title), "EN"))
  FILTER(langMatches(lang(?genreLabel), "EN"))
  FILTER(CONTAINS(LCASE(STR(?genreLabel)), {keyword}))
}}{_limit_clause(limit)}
""".strip()


def movies_with_min_budget(min_budget: int = 100_000_000, limit: int = 200) -> str:
    min_budget = int(min_budget)
    return f"""
SELECT DISTINCT ?film ?title ?cleanBudget WHERE {{
  ?film rdf:type dbo:Film ;
        rdfs:label ?title .

  OPTIONAL {{ ?film dbo:budget ?budgetDbo . }}
  OPTIONAL {{ ?film dbp:budget ?budgetDbp . }}
  BIND(COALESCE(?budgetDbo, ?budgetDbp) AS ?budget)

  FILTER(langMatches(lang(?title), "EN"))
  FILTER(BOUND(?budget))

  BIND(REPLACE(STR(?budget), "[^0-9]", "") AS ?digits)
  FILTER(STRLEN(?digits) > 0)
  BIND(xsd:integer(?digits) AS ?cleanBudget)
  FILTER(?cleanBudget > {min_budget})
}}{_limit_clause(limit)}
""".strip()


def movies_with_main_actors(limit: int = 200) -> str:
    return f"""
SELECT DISTINCT ?film ?title ?actorName WHERE {{
  ?film rdf:type dbo:Film ;
        rdfs:label ?title ;
        dbo:starring ?actor .
  ?actor rdfs:label ?actorName .

  FILTER(langMatches(lang(?title), "EN"))
  FILTER(langMatches(lang(?actorName), "EN"))
}}{_limit_clause(limit)}
""".strip()


def movies_by_director_or_producer(name_keyword: str = "nolan", limit: int = 200) -> str:
    keyword = _sparql_string(name_keyword.lower())
    return f"""
SELECT DISTINCT ?film ?title WHERE {{
  ?film rdf:type dbo:Film ;
        rdfs:label ?title .

  {{
    ?film dbo:director ?person .
    ?person rdfs:label ?personName .
    FILTER(langMatches(lang(?personName), "EN"))
    FILTER(CONTAINS(LCASE(STR(?personName)), {keyword}))
  }}
  UNION
  {{
    ?film dbo:producer ?person .
    ?person rdfs:label ?personName .
    FILTER(langMatches(lang(?personName), "EN"))
    FILTER(CONTAINS(LCASE(STR(?personName)), {keyword}))
  }}

  FILTER(langMatches(lang(?title), "EN"))
}}{_limit_clause(limit)}
""".strip()


def movies_with_country_and_language(limit: int = 200) -> str:
    return f"""
SELECT DISTINCT ?film ?title ?countryLabel ?languageLabel WHERE {{
  ?film rdf:type dbo:Film ;
        rdfs:label ?title .

  OPTIONAL {{
    ?film dbo:country ?country .
    ?country rdfs:label ?countryLabel .
    FILTER(langMatches(lang(?countryLabel), "EN"))
  }}

  OPTIONAL {{
    ?film dbo:language ?language .
    ?language rdfs:label ?languageLabel .
    FILTER(langMatches(lang(?languageLabel), "EN"))
  }}

  FILTER(langMatches(lang(?title), "EN"))
}}{_limit_clause(limit)}
""".strip()


def count_movies_per_director(limit: int = 200) -> str:
    return f"""
SELECT ?directorName (COUNT(DISTINCT ?film) AS ?count) WHERE {{
  ?film rdf:type dbo:Film ;
        dbo:director ?director .
  ?director rdfs:label ?directorName .
  FILTER(langMatches(lang(?directorName), "EN"))
}}
GROUP BY ?directorName
ORDER BY DESC(?count)
{_limit_clause(limit).strip()}
""".strip()


def search_titles(keyword: str = "love", limit: int = 200) -> str:
    pattern = _sparql_string(keyword)
    return f"""
SELECT DISTINCT ?film ?title WHERE {{
  ?film rdf:type dbo:Film ;
        rdfs:label ?title .
  FILTER(langMatches(lang(?title), "EN"))
  FILTER(REGEX(STR(?title), {pattern}, "i"))
}}{_limit_clause(limit)}
""".strip()


def paginated_movies(limit: int = 50, offset: int = 0) -> str:
    return f"""
SELECT DISTINCT ?film ?title WHERE {{
  ?film rdf:type dbo:Film ;
        rdfs:label ?title .
  FILTER(langMatches(lang(?title), "EN"))
}}{_limit_offset_clause(limit, offset)}
""".strip()


def average_runtime() -> str:
    return """
SELECT (AVG(?runtimeMinutes) AS ?avgRuntimeMinutes) WHERE {
  ?film rdf:type dbo:Film ;
        dbo:runtime ?runtime .
  BIND(xsd:decimal(REPLACE(STR(?runtime), "[^0-9.]", "")) AS ?runtimeSeconds)
  FILTER(?runtimeSeconds > 0)
  BIND(?runtimeSeconds / 60 AS ?runtimeMinutes)
}
""".strip()


def prolific_directors(min_movies: int = 5, limit: int | None = None) -> str:
    min_movies = int(min_movies)
    return f"""
SELECT ?directorName (COUNT(DISTINCT ?film) AS ?count) WHERE {{
  ?film rdf:type dbo:Film ;
        dbo:director ?director .
  ?director rdfs:label ?directorName .
  FILTER(langMatches(lang(?directorName), "EN"))
}}
GROUP BY ?directorName
HAVING(COUNT(DISTINCT ?film) > {min_movies})
ORDER BY DESC(?count)
{_limit_clause(limit).strip()}
""".strip()


def construct_recent_films_subgraph(since_date: str = "2020-01-01", limit: int = 200) -> str:
    date_literal = _sparql_string(since_date)
    return f"""
CONSTRUCT {{
  ?film a dbo:Film ;
        rdfs:label ?title ;
        dbo:releaseDate ?releaseDate ;
        dbo:director ?director .
}}
WHERE {{
  ?film rdf:type dbo:Film ;
        rdfs:label ?title ;
        dbo:releaseDate ?releaseDate .

  FILTER(?releaseDate >= {date_literal}^^xsd:date)
  OPTIONAL {{ ?film dbo:director ?director . }}
  FILTER(langMatches(lang(?title), "EN"))
}}{_limit_clause(limit)}
""".strip()


def movies_with_rating_and_votes(limit: int = 200) -> str:
    return f"""
SELECT DISTINCT ?film ?title ?rating ?votes WHERE {{
  ?film rdf:type dbo:Film ;
        rdfs:label ?title .
  OPTIONAL {{ ?film dbp:imdbRating ?rating . }}
  OPTIONAL {{ ?film dbp:imdbVotes ?votes . }}
  FILTER(langMatches(lang(?title), "EN"))
}}{_limit_clause(limit)}
""".strip()


def discover_film_properties(limit: int = 200) -> str:
    return f"""
SELECT DISTINCT ?property (COUNT(?film) AS ?count) WHERE {{
  ?film rdf:type dbo:Film ;
        ?property ?value .
}}
GROUP BY ?property
ORDER BY DESC(?count)
{_limit_clause(limit).strip()}
""".strip()


def subclasses_of_film() -> str:
    return """
SELECT DISTINCT ?subclass WHERE {
  ?subclass rdfs:subClassOf* dbo:Film .
}
ORDER BY ?subclass
""".strip()


def list_movie_genres(limit: int = 500) -> str:
    return f"""
SELECT DISTINCT ?genre ?label WHERE {{
  ?film rdf:type dbo:Film ;
        dbo:genre ?genre .
  ?genre rdfs:label ?label .
  FILTER(langMatches(lang(?label), "EN"))
}}
ORDER BY ?label
{_limit_clause(limit).strip()}
""".strip()


def geographic_coverage(limit: int = 200) -> str:
    return f"""
SELECT ?countryLabel (COUNT(DISTINCT ?film) AS ?count) WHERE {{
  ?film rdf:type dbo:Film ;
        dbo:country ?country .
  ?country rdfs:label ?countryLabel .
  FILTER(langMatches(lang(?countryLabel), "EN"))
}}
GROUP BY ?countryLabel
ORDER BY DESC(?count)
{_limit_clause(limit).strip()}
""".strip()

