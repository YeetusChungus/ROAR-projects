import json
import pytest
import orchestrator as orch

SPEC = {
    "room": {"width_m": 5, "length_m": 4},
    "door": {"wall": "south", "offset_m": 0.0, "width_m": 0.9},
    "objects": [{"id": "bed_queen", "x": -1.2, "y": 0.8, "yaw": 0.0},
                {"id": "desk", "x": 1.4, "y": -1.2, "yaw": 1.5708},
                {"id": "chair", "x": 0.3, "y": -1.3, "yaw": 3.1416}],
    "robot_start": {"x": 0.0, "y": -1.5, "yaw": 1.5708},
    "stations": [{"name": "bed_left", "x": -1.2, "y": -0.5}],
}
REFUSAL = {"refuse": "A king bed does not fit in a 2 x 2 m room."}
BUILD_OK = json.dumps({"xml_path": "x.xml", "validate": {"pass": True}, "render": {"top": "t.png", "angled": "a.png"}, "robot": {"pass": True}})
PASS = json.dumps({"pass": True, "problems": [], "fixes": []})
FAIL = json.dumps({"pass": False, "problems": ["chair in doorway"], "fixes": ["move chair to x=1.0"]})


class Fake:
    """Stands in for Claude: returns the next scripted reply for each role."""
    def __init__(self, replies):
        self.replies = {k: list(v) for k, v in replies.items()}
        self.calls = []

    def __call__(self, role, prompt, trace):
        self.calls.append(role)
        return {"text": self.replies[role].pop(0), "turns": 1, "seconds": 0.0,
                "model": orch.MODELS[role], "usage": None, "cost_usd": 0.0}


@pytest.fixture
def run_with(monkeypatch, tmp_path):
    def go(replies):
        fake = Fake(replies)
        monkeypatch.setattr(orch, "CALL", fake)
        monkeypatch.setattr(orch, "TRACES", tmp_path)
        return fake
    return go


def test_passes_first_time(run_with):
    fake = run_with({"planner": [json.dumps(SPEC)], "builder": [BUILD_OK], "verifier": [PASS]})
    result = orch.run("hotel room with a bed and a desk", "t1")
    assert result["outcome"] == "pass" and result["repairs"] == 0
    assert fake.calls == ["planner", "builder", "verifier"]


def test_refusal_never_reaches_the_builder(run_with):
    fake = run_with({"planner": [json.dumps(REFUSAL)]})
    result = orch.run("king bed in a 2 x 2 m room", "t9")
    assert result["outcome"] == "refused"
    assert fake.calls == ["planner"]


def test_repairs_until_the_verifier_passes(run_with):
    fake = run_with({"planner": [json.dumps(SPEC), json.dumps(SPEC)],
                     "builder": [BUILD_OK, BUILD_OK], "verifier": [FAIL, PASS]})
    result = orch.run("bed and desk", "t2")
    assert result["outcome"] == "pass" and result["repairs"] == 1
    assert fake.calls == ["planner", "builder", "verifier", "planner", "builder", "verifier"]


def test_stops_after_three_repairs(run_with):
    fake = run_with({"planner": [json.dumps(SPEC)] * 4, "builder": [BUILD_OK] * 4, "verifier": [FAIL] * 4})
    result = orch.run("bed and desk", "t3")
    assert result["outcome"] == "fail" and result["repairs"] == 3
    assert fake.calls.count("builder") == 4


def test_bad_planner_json_is_retried(run_with):
    fake = run_with({"planner": ["not json at all", json.dumps(SPEC)],
                     "builder": [BUILD_OK], "verifier": [PASS]})
    result = orch.run("bed and desk", "t4")
    assert result["outcome"] == "pass"
    assert fake.calls.count("planner") == 2


def test_planner_gives_up_after_its_retries(run_with):
    run_with({"planner": ["nope", "nope", "nope"]})
    result = orch.run("bed and desk", "t5")
    assert result["outcome"] == "error" and "no valid spec" in result["reason"]


def test_unknown_asset_is_caught_before_building(run_with):
    bad = json.loads(json.dumps(SPEC))
    bad["objects"][0]["id"] = "ufo"
    fake = run_with({"planner": [json.dumps(bad), json.dumps(SPEC)],
                     "builder": [BUILD_OK], "verifier": [PASS]})
    result = orch.run("bed and desk", "t6")
    assert result["outcome"] == "pass"
    assert fake.calls.count("planner") == 2 and fake.calls.count("builder") == 1


def test_trace_records_start_and_end(run_with, tmp_path):
    run_with({"planner": [json.dumps(SPEC)], "builder": [BUILD_OK], "verifier": [PASS]})
    result = orch.run("bed and desk", "t7")
    lines = [json.loads(l) for l in open(result["trace"])]
    assert lines[0]["event"] == "start" and lines[-1]["event"] == "end"
    assert [l["event"] for l in lines].count("role") == 3
