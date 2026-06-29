"""Reusable helpers for querying the DBpedia SPARQL endpoint."""

from __future__ import annotations

from pathlib import Path
from typing import Optional

import pandas as pd
from rdflib import Graph
from SPARQLWrapper import JSON, RDFXML, SPARQLWrapper

from .config import DBPEDIA_ENDPOINT, DEFAULT_TIMEOUT, PREFIXES, USER_AGENT


class SPARQLQueryError(RuntimeError):
    """Raised when a SPARQL query cannot be completed."""


def _query_with_prefixes(query: str, prefixes: str = PREFIXES) -> str:
    cleaned = query.strip()
    if cleaned.upper().startswith("PREFIX"):
        return cleaned
    return f"{prefixes}\n\n{cleaned}"


def _ensure_query_type(query: str, expected: str) -> None:
    cleaned = query.lstrip().upper()
    if cleaned.startswith("PREFIX"):
        # Find the first non-prefix SPARQL operation in prefixed queries.
        for keyword in ("SELECT", "CONSTRUCT", "ASK", "DESCRIBE"):
            position = cleaned.find(keyword)
            if position != -1:
                cleaned = cleaned[position:]
                break

    if not cleaned.startswith(expected):
        raise ValueError(f"Expected a {expected} query.")


def _make_wrapper(endpoint: str, query: str, timeout: int) -> SPARQLWrapper:
    sparql = SPARQLWrapper(endpoint, agent=USER_AGENT)
    sparql.setQuery(_query_with_prefixes(query))
    sparql.setTimeout(timeout)
    return sparql


def run_sparql(
    query: str,
    endpoint: str = DBPEDIA_ENDPOINT,
    timeout: int = DEFAULT_TIMEOUT,
    export_path: Optional[str | Path] = None,
) -> pd.DataFrame:
    """Run a SELECT query and return the result bindings as a DataFrame.

    Parameters
    ----------
    query:
        SPARQL SELECT query body. Common DBpedia prefixes are added
        automatically unless the query already starts with PREFIX.
    endpoint:
        SPARQL endpoint URL.
    timeout:
        Endpoint timeout in seconds.
    export_path:
        Optional CSV destination for the returned DataFrame.
    """

    _ensure_query_type(query, "SELECT")
    sparql = _make_wrapper(endpoint, query, timeout)
    sparql.setReturnFormat(JSON)

    try:
        result = sparql.query().convert()
    except Exception as exc:  # SPARQLWrapper raises several endpoint-specific errors.
        raise SPARQLQueryError(
            "DBpedia query failed. Try again later, reduce LIMIT, or increase timeout."
        ) from exc

    columns = result.get("head", {}).get("vars", [])
    rows: list[dict[str, str | None]] = []

    for binding in result.get("results", {}).get("bindings", []):
        rows.append(
            {
                column: binding[column]["value"] if column in binding else None
                for column in columns
            }
        )

    dataframe = pd.DataFrame(rows, columns=columns)

    if export_path is not None:
        path = Path(export_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        dataframe.to_csv(path, index=False)

    return dataframe


def run_construct(
    query: str,
    endpoint: str = DBPEDIA_ENDPOINT,
    timeout: int = DEFAULT_TIMEOUT,
    export_path: Optional[str | Path] = None,
) -> Graph:
    """Run a CONSTRUCT query and return the result as an RDFLib graph."""

    _ensure_query_type(query, "CONSTRUCT")
    sparql = _make_wrapper(endpoint, query, timeout)
    sparql.setReturnFormat(RDFXML)

    try:
        result = sparql.query().convert()
    except Exception as exc:
        raise SPARQLQueryError(
            "DBpedia CONSTRUCT query failed. Try again later, reduce LIMIT, or increase timeout."
        ) from exc

    graph = result if isinstance(result, Graph) else Graph()
    if not isinstance(result, Graph):
        rdf_text = result.decode("utf-8") if isinstance(result, bytes) else str(result)
        graph.parse(data=rdf_text, format="xml")

    if export_path is not None:
        path = Path(export_path)
        path.parent.mkdir(parents=True, exist_ok=True)
        graph.serialize(destination=str(path), format="turtle")

    return graph
