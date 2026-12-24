# agent-education-ci

Assistant d’aide scolaire pour la Côte d’Ivoire : réponses expliquées pas à pas à partir des programmes officiels du secondaire, avec prise en charge du texte, des images et des notes vocales.

## Périmètre

- Niveaux : 6e, 5e, 4e, 3e, 2nde, 1ère et Terminale.
- Sources : 93 programmes éducatifs et guides d’exécution de la DPFC.
- Le primaire, la maternelle, le CAFOP et le CED sont exclus pour l’instant.

## Développement local

```bash
uv sync
uv run uvicorn api:app --reload
```

L’interface web est servie sur `http://localhost:8000`.

Pour tester l’agent directement :

```bash
uv run python main.py
```

## API pour l’application mobile

- `POST /api/questions` avec un JSON `{ "question": "...", "matiere": "...", "niveau_serie": "..." }`.
- `POST /api/questions/image` avec les champs multipart `image`, `question`, `matiere` et `niveau_serie`.
- `POST /api/questions/audio` avec les champs multipart `audio`, `question`, `matiere` et `niveau_serie`.
- `GET /api/health` pour vérifier le service.

## Corpus

Les PDF sources ne sont pas versionnés. L’index de recherche et les métadonnées sont versionnés dans `corpus/index.json` et `corpus/metadata.csv`.

Pour reconstruire l’index à partir des PDF téléchargés :

```bash
uv run python scripts/build_corpus_index.py
```

## Tests

```bash
uv run pytest
```
