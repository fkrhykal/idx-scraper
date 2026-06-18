from emiten_scrapper import get_emitens


def test_get_emitens():
    length = 3
    res = get_emitens(length = length)
    assert len(res['data']) == length