import sys
sys.path.insert(0, "src")
import checkpoint_model

def no_save(*args):
    pass

def test_runs_returns_positive(monkeypatch):
    monkeypatch.setattr(checkpoint_model, "save_run", no_save)
    mean = checkpoint_model.run_once(1, "normal")
    assert mean > 0

def test_same_seed_same_results(monkeypatch):
    monkeypatch.setattr(checkpoint_model, "save_run", no_save)
    first = checkpoint_model.run_once(1, "normal")
    second = checkpoint_model.run_once(1, "normal")
    assert first == second

def test_no_wait_when_probability_zero(monkeypatch):
    monkeypatch.setattr(checkpoint_model, "save_run", no_save)
    monkeypatch.setattr(checkpoint_model, "P_PATDOWN", 0)
    checkpoint_model.run_once(1, "normal")
    for r in checkpoint_model.results:
        assert r["patdown_wait"] is None

def test_customers_leave_after_arriving(monkeypatch):
    monkeypatch.setattr(checkpoint_model, "save_run", no_save)

    checkpoint_model.run_once(1, "normal")

    for r in checkpoint_model.results:
        assert r["left_time"] >= r["arrival_time"]


