import json
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import report  # noqa: E402


def trace(tmp_path, outcome="pass", with_verdict=True):
    use = {"input_tokens": 2, "cache_creation_input_tokens": 10, "cache_read_input_tokens": 5,
           "output_tokens": 7}
    lines = [
        {"time": "2026-12-08T14:00:00", "event": "start", "request": "a room", "prompt_id": "1"},
        {"type": "system", "subtype": "init"},
        {"type": "assistant", "message": {"content": [
            {"type": "tool_use", "id": "t1", "name": "mcp__simtools__list_assets", "input": {}}]}},
        {"type": "user", "message": {"content": [
            {"type": "tool_result", "tool_use_id": "t1", "content": [{"type": "text", "text": "bed, desk"}]}]}},
        {"type": "result", "result": '{"room": {}}', "usage": use},
        {"time": "2026-12-08T14:00:10", "event": "role", "role": "planner", "model": "haiku",
         "turns": 2, "seconds": 9.5, "usage": use, "cost_usd": 0.004},
        {"time": "2026-12-08T14:00:10", "event": "gate", "checks": {
            "pass": outcome == "pass", "problems": [] if outcome == "pass" else ["bed pokes 5 cm through a wall"],
            "min_wall_clearance_cm": 5.0, "min_gap_cm": 15.0, "robot_door": {"in_doorway": True}}},
    ]
    if with_verdict:
        lines.append({"time": "2026-12-08T14:00:20", "event": "verdict",
                      "verdict": {"pass": True, "problems": [], "fixes": []},
                      "report": {"render": {"plan": "/x/scenes/s_plan.png", "angled": "/x/scenes/s_angled.png"}}})
    lines.append({"time": "2026-12-08T14:00:21", "event": "end", "outcome": outcome, "repairs": 0})
    p = tmp_path / "20261208-140000_1.jsonl"
    p.write_text("\n".join(json.dumps(l) for l in lines) + "\n")
    return p


def test_report_has_summary_steps_and_images(tmp_path):
    md = report.render_md(trace(tmp_path), tmp_path / "reports")
    assert "**pass**" in md and "21.0 s" in md
    assert "Tokens in / out | 17 / 7" in md
    assert "`list_assets`" in md and "bed, desk" in md
    assert "Code gate - PASS" in md and "Verdict - PASS" in md
    assert "![plan](" in md and "s_plan.png" in md


def test_failed_gate_and_missing_verdict_still_render(tmp_path):
    md = report.render_md(trace(tmp_path, outcome="fail", with_verdict=False), tmp_path / "reports")
    assert "Code gate - FAIL" in md and "bed pokes 5 cm through a wall" in md
    assert "**fail**" in md


def test_bad_lines_are_skipped(tmp_path):
    p = trace(tmp_path)
    p.write_text(p.read_text() + "not json\n")
    assert "Run report" in report.render_md(p, tmp_path / "reports")


def test_tool_steps_ignores_string_messages():
    import report
    assert report.tool_steps([{"message": "plain text"}, {"type": "system"}]) == []
