import csv
import json
import re
import unicodedata
from pathlib import Path
from urllib.parse import unquote

from pypdf import PdfReader

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "corpus" / "manifeste_programmes_secondaires.csv"
OUTPUT = ROOT / "corpus" / "index.json"
METADATA = ROOT / "corpus" / "metadata.csv"


def normalize(value):
    value = unicodedata.normalize("NFKD", value)
    return "".join(char for char in value if not unicodedata.combining(char)).lower()


def subject_from_url(url):
    value = normalize(unquote(url))
    rules = [
        ("Mathematiques", ["/maths/"]),
        ("Physique-Chimie", ["/physique_chimie/", "/pc/"]),
        ("SVT", ["/svt/", "programme_seconde_", "programme_premiere_"]),
        ("Allemand", ["/allemand/"]),
        ("Anglais", ["/anglais/"]),
        ("Arts plastiques", ["/arts_plastiques/"]),
        ("EDHC", ["/edhc/"]),
        ("Education musicale", ["/education_musicale/"]),
        ("EPS", ["/eps/"]),
        ("Espagnol", ["/espagnol/"]),
        ("Francais", ["/fran/"]),
        ("Histoire-Géographie", ["/histoire_geographie/"]),
        ("Philosophie", ["/philo/", "/philosophie/"]),
        ("TICE", ["/tice/"]),
    ]
    for subject, markers in rules:
        if any(marker in value for marker in markers):
            return subject
    return "À classifier"


def level_from_label(label):
    value = re.sub(r"^pdf\s*", "", label, flags=re.IGNORECASE)
    value = value.replace("↗", "").strip()
    value = re.sub(r"\bTLE\b", "Terminale", value, flags=re.IGNORECASE)
    value = re.sub(r"\b([1-9])è\b", r"\1e", value)
    return value


def year_from_url(url):
    value = unquote(url)
    for year in ["2018-2019", "2019-2020", "2017-2018"]:
        if year in value:
            return year
    if "/2022/" in value:
        return "2022"
    return "à vérifier"


def main():
    with MANIFEST.open(encoding="utf-8-sig") as handle:
        rows = list(csv.DictReader(handle))

    chunks = []
    metadata = []
    for row in rows:
        if row["status"] not in {"téléchargé", "déjà téléchargé"}:
            continue
        path = ROOT / row["file"]
        subject = subject_from_url(row["url"])
        level = level_from_label(row["label"])
        year = year_from_url(row["url"])
        try:
            reader = PdfReader(path)
            page_count = len(reader.pages)
            for page_number, page in enumerate(reader.pages, 1):
                text = page.extract_text() or ""
                text = re.sub(r"\s+", " ", text).strip()
                if len(text) < 40:
                    continue
                chunks.append(
                    {
                        "text": text,
                        "matiere": subject,
                        "niveau_serie": level,
                        "annee_scolaire": year,
                        "source_url": row["url"],
                        "nom_fichier": path.name,
                        "page": page_number,
                    }
                )
            metadata.append(
                {
                    "nom_fichier": path.name,
                    "organisme": "DPFC / Ministère de l’Éducation nationale",
                    "niveau": level,
                    "serie": "",
                    "matiere": subject,
                    "annee_scolaire": year,
                    "type_document": "Programme éducatif / guide d’exécution",
                    "statut": "à vérifier",
                    "url_source": row["url"],
                    "pages": page_count,
                    "droits_utilisation": "Usage pédagogique interne ; redistribution à vérifier",
                    "notes": row["label"],
                }
            )
            print(f"OK {path.name}: {page_count} pages")
        except Exception as exc:
            metadata.append(
                {
                    "nom_fichier": path.name,
                    "organisme": "DPFC / Ministère de l’Éducation nationale",
                    "niveau": level,
                    "serie": "",
                    "matiere": subject,
                    "annee_scolaire": year,
                    "type_document": "Programme éducatif / guide d’exécution",
                    "statut": f"erreur extraction: {exc}",
                    "url_source": row["url"],
                    "pages": "",
                    "droits_utilisation": "Usage pédagogique interne ; redistribution à vérifier",
                    "notes": row["label"],
                }
            )
            print(f"ERREUR {path.name}: {exc}")

    OUTPUT.write_text(json.dumps({"chunks": chunks}, ensure_ascii=False), encoding="utf-8")
    with METADATA.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(metadata[0].keys()), lineterminator="\n")
        writer.writeheader()
        writer.writerows(metadata)
    print(f"Index: {len(chunks)} passages, {len(metadata)} documents")
    print(f"Taille: {OUTPUT.stat().st_size} octets")


if __name__ == "__main__":
    main()
