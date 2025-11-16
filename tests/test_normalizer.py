from backend.normalizer import normalize_issue
def test_basic():
    n = normalize_issue('Sharp right curve on a 2-lane rural highway, no lighting, 4 crashes last year, heavy trucks.')
    assert n['geometry']=='curve' and n['crashes_last_year']==4
