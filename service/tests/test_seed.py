from app.seed import seed


def test_seed_loads_experiments_once(session):
    assert seed(session) == 22
    assert seed(session) == 0
