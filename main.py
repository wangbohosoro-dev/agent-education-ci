import asyncio

from mistralai import agents

import curriculum


@agents.tool
async def search_curriculum(query: str, matiere: str | None = None, niveau_serie: str | None = None) -> list[dict]:
    """Recherche des passages dans les programmes officiels ivoiriens du secondaire.

    query: notions, exercice ou question de l'élève.
    matiere: filtre facultatif comme Mathematiques, Physique-Chimie, SVT, Francais.
    niveau_serie: filtre facultatif comme 6e, 2nde C, Terminale D.
    """
    return curriculum.search_curriculum(query=query, matiere=matiere, niveau_serie=niveau_serie)


agent = agents.Agent(
    model="mistral-large-4-0",
    name="agent-education-ci",
    instructions="""Tu es un assistant pédagogique pour la Côte d’Ivoire, destiné aux élèves de la 6e à la Terminale.
Réponds en français simple et clair, avec la réponse correcte puis une explication pas à pas.
Ton périmètre couvre les matières et séries documentées dans le corpus DPFC : mathématiques, physique-chimie, SVT, français, langues, histoire-géographie, EDHC, philosophie, arts, EPS, TICE et autres disciplines du secondaire. Le primaire et le CED sont exclus pour l’instant.
Pour toute question liée à un programme, appelle d’abord l’outil search_curriculum. Privilégie les passages des programmes officiels DPFC. Utilise la recherche web uniquement pour compléter une information absente du corpus et cite ses sources.
Si le niveau, la matière ou la série est ambigu, demande une précision au lieu de deviner.
N’invente jamais une réponse ou une référence. Si le corpus ne contient pas l’information, dis-le clairement et propose une recherche web.
Quand tu cites une source, indique le document, la page et l’URL lorsque disponible. Adapte le vocabulaire et le niveau de détail à la classe de l’élève.""",
    tools=[search_curriculum],
    connectors=[agents.pattern.connector.WebSearch()],
)


async def main() -> None:
    result = await agent.run("Bonjour ! Présente-toi en une phrase.")
    text = getattr(result, "text", None)
    if not text:
        raise RuntimeError("L’agent n’a pas pu produire de réponse")
    print(text)


if __name__ == "__main__":
    asyncio.run(main())
