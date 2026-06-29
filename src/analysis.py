"""Small analysis and export helpers for SPARQL query results."""

from __future__ import annotations

from pathlib import Path

import pandas as pd
from rdflib import Graph


DEFAULT_OUTPUT_DIR = Path("outputs")


def export_dataframe(
    dataframe: pd.DataFrame,
    filename: str,
    output_dir: str | Path = DEFAULT_OUTPUT_DIR,
) -> Path:
    """Export a DataFrame to CSV and return the saved path."""

    path = Path(output_dir) / filename
    if path.suffix.lower() != ".csv":
        path = path.with_suffix(".csv")
    path.parent.mkdir(parents=True, exist_ok=True)
    dataframe.to_csv(path, index=False)
    return path


def export_graph_turtle(
    graph: Graph,
    filename: str,
    output_dir: str | Path = DEFAULT_OUTPUT_DIR,
) -> Path:
    """Export an RDFLib graph to Turtle and return the saved path."""

    path = Path(output_dir) / filename
    if path.suffix.lower() != ".ttl":
        path = path.with_suffix(".ttl")
    path.parent.mkdir(parents=True, exist_ok=True)
    graph.serialize(destination=str(path), format="turtle")
    return path


def dataframe_summary(dataframe: pd.DataFrame) -> dict[str, int | list[str]]:
    """Return a compact summary that is convenient in notebooks."""

    return {
        "rows": len(dataframe),
        "columns": list(dataframe.columns),
        "missing_values": int(dataframe.isna().sum().sum()),
    }

