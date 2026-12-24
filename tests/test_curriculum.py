from curriculum import load_index, search_curriculum


def test_index_contains_official_corpus():
    assert len(load_index()) > 3000


def test_search_filters_by_subject_and_level():
    results = search_curriculum("addition", matiere="Mathematiques", niveau_serie="6e")
    assert results
    assert all(result["matiere"] == "Mathematiques" for result in results)
    assert all(result["niveau_serie"] == "6e" for result in results)
    assert all(result["source_url"].startswith("https://dpfc-ci.net/") for result in results)


def test_search_without_match_returns_empty_list():
    assert search_curriculum("zzzqqqxxxyyy") == []
