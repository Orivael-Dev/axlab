from research_lab.core import Budget, ResearchStore, run_one

def test_budget_caps():
    b = Budget(max_seconds=100, max_tokens=10, max_dollars=.001, max_experiments=1,
               input_price_per_million=1000)
    assert b.allowed(input_tokens=1)
    b.charge(input_tokens=1)
    assert not b.allowed(input_tokens=1)

def test_persistent_job(tmp_path):
    path = tmp_path / "jobs.sqlite"
    s = ResearchStore(path)
    s.enqueue("math", "two plus two equals four")
    assert run_one(s, Budget(max_experiments=1), lambda t, h: {"ok": True})
    assert s.report()[0]["status"] == "completed"
    s.db.close()
    assert ResearchStore(path).report()[0]["result"]["ok"] is True

def test_failure_recorded(tmp_path):
    s = ResearchStore(tmp_path / "jobs.sqlite")
    s.enqueue("math", "test")
    def fail(*args):
        raise ValueError("simulated")
    assert run_one(s, Budget(), fail)
    assert s.report()[0]["status"] == "failed"
