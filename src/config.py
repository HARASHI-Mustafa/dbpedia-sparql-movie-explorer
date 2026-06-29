"""Project configuration for DBpedia SPARQL access."""

from __future__ import annotations

DBPEDIA_ENDPOINT = "https://dbpedia.org/sparql"
DEFAULT_TIMEOUT = 60
USER_AGENT = "DBpedia-SPARQL-Movie-Explorer/1.0"

PREFIXES = """
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX dbo: <http://dbpedia.org/ontology/>
PREFIX dbp: <http://dbpedia.org/property/>
PREFIX foaf: <http://xmlns.com/foaf/0.1/>
PREFIX dct: <http://purl.org/dc/terms/>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
""".strip()

