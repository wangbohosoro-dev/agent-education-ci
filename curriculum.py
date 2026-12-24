import json
import re
import unicodedata
from functools import lru_cache
from pathlib import Path

INDEX_PATH = Path(__file__).resolve().parent / "corpus" / "index.json"


def normalize(value):
    value = unicodedata.normalize("NFKD", value or "")
    value = "".join(char for char in value if not unicodedata.combining(char))
    return value.lower()


def tokenize(value):
    return set(re.findall(r"[a-z0-9]+", normalize(value)))


@lru_cache(maxsize=1)
def load_index():
    if not INDEX_PATH.exists():
        return []
    return json.loads(INDEX_PATH.read_text(encoding="utf-8"))["chunks"]


def search_curriculum(query, matiere=None, niveau_serie=None, limit=5):
    query_tokens = tokenize(query)
    if not query_tokens:
        return []
    normalized_query = normalize(query)
    results = []
    for chunk in load_index():
        if matiere and normalize(matiere) not in normalize(chunk["matiere"]):
            continue
        if niveau_serie and normalize(niveau_serie) not in normalize(chunk["niveau_serie"]):
            continue
        chunk_tokens = tokenize(chunk["text"])
        overlap = len(query_tokens & chunk_tokens)
        if not overlap:
            continue
        score = overlap / len(query_tokens)
        if normalized_query in normalize(chunk["text"]):
            score += 1
        results.append((score, chunk))
    results.sort(key=lambda item: item[0], reverse=True)
    output = []
    for score, chunk in results[:limit]:
        text = chunk["text"]
        if len(text) > 2000:
            text = text[:2000] + "…"
        output.append(
            {
                "score": round(score, 3),
                "text": text,
                "matiere": chunk["matiere"],
                "niveau_serie": chunk["niveau_serie"],
                "annee_scolaire": chunk["annee_scolaire"],
                "source_url": chunk["source_url"],
                "nom_fichier": chunk["nom_fichier"],
                "page": chunk["page"],
            }
        )
    return output
