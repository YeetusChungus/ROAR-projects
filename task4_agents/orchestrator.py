"""Planner, builder and verifier loop.

Python runs the loop. Each role is one headless Claude Code call (call_claude). The model decides;
the simtools MCP tools do the work. Every step goes to traces/<run>.jsonl.
"""
import datetime as dt
import json
import pathlib
import subprocess
import time

from simtools import core, gate, layout
from simtools import spec as spec_module

ROOT = pathlib.Path(__file__).resolve().parent
PROMPTS = ROOT / "prompts"
TRACES = ROOT / "traces"

MAX_REPAIRS = 3
MAX_SPEC_RETRIES = 2
MODELS = {"planner": "haiku", "builder": "haiku", "verifier": "haiku"}
ROLE_TOOLS = {
    "planner": ["mcp__simtools__list_assets", "mcp__simtools__get_asset_info"],
    "builder": ["mcp__simtools__compose_scene", "mcp__simtools__validate_scene",
                "mcp__simtools__render_preview", "mcp__simtools__run_robot_check"],
    "verifier": ["Read"],
}


class OrchestrationError(Exception):
    pass


def log(trace, event, **fields):
    line = {"time": dt.datetime.now().isoformat(timespec="seconds"), "event": event, **fields}
    with trace.open("a") as f:
        f.write(json.dumps(line) + "\n")


def call_claude(role, prompt, trace):
    """One headless Claude Code call. Raw stream-json lines go to the trace file."""
    cmd = ["claude", "-p", prompt,
           "--append-system-prompt", (PROMPTS / f"{role}.md").read_text(),
           "--model", MODELS[role],
           "--allowedTools", ",".join(ROLE_TOOLS[role]),
           "--disallowedTools", "Bash,Edit,Write",
           "--max-turns", "15",
           "--output-format", "stream-json", "--verbose"]
    t0 = time.time()
    try:
        out = subprocess.run(cmd, capture_output=True, text=True, timeout=900, cwd=ROOT)
    except subprocess.TimeoutExpired as e:
        raise OrchestrationError(f"{role} timed out after 900 s") from e
    lines = [l for l in out.stdout.splitlines() if l.strip()]
    with trace.open("a") as f:
        for l in lines:
            f.write(l + "\n")
    try:
        final = json.loads(lines[-1])
    except (IndexError, json.JSONDecodeError) as e:
        raise OrchestrationError(
            f"{role} gave no result line (exit {out.returncode}): {out.stderr[-300:]}") from e
    if final.get("is_error"):
        raise OrchestrationError(f"{role} failed: {str(final.get('result', ''))[:300]}")
    return {"text": final.get("result", ""), "turns": final.get("num_turns"),
            "seconds": round(time.time() - t0, 1), "model": MODELS[role],
            "usage": final.get("usage"), "cost_usd": final.get("total_cost_usd")}


CALL = call_claude  # tests replace this so no model runs


def ask(role, prompt, trace):
    res = CALL(role, prompt, trace)
    log(trace, "role", role=role, model=res["model"], turns=res["turns"], seconds=res["seconds"],
        usage=res["usage"], cost_usd=res["cost_usd"])
    return res


def extract_json(text):
    """Parse the first {...} block in a reply, so stray prose or code fences are tolerated."""
    start, end = text.find("{"), text.rfind("}")
    if start < 0 or end < start:
        raise ValueError("no JSON object in reply")
    return json.loads(text[start:end + 1])


def asset_text():
    return "\n".join(f'{a["id"]}: {a["category"]}, size_m {a["size_m"]}, static={a["static"]}'
                     for a in core.list_assets())


def planner_prompt(request):
    return (f"Request: {request}\n\nAvailable assets (use only these ids):\n{asset_text()}\n\n"
            "Reply with one scene spec as JSON, or {\"refuse\": reason} if it cannot be built.")


def revise_prompt(request, spec, problems, fixes):
    return (planner_prompt(request)
            + f"\n\nCurrent spec:\n{json.dumps(spec)}"
            + "\n\nProblems found in the last build:\n" + ("\n".join(f"- {p}" for p in problems) or "- none given")
            + "\n\nSuggested fixes:\n" + ("\n".join(f"- {f}" for f in fixes) or "- none given")
            + "\n\nReply with the corrected spec as JSON only.")


def get_spec(base_prompt, trace):
    """Ask the planner until it returns a valid spec, or a refusal. Schema and layout are checked
    in code, so a bad spec never reaches the builder."""
    feedback = ""
    for attempt in range(MAX_SPEC_RETRIES + 1):
        prompt = base_prompt + (f"\n\nYour last reply was rejected: {feedback}\nReply with corrected JSON only."
                                if feedback else "")
        res = ask("planner", prompt, trace)
        try:
            spec = extract_json(res["text"])
            spec_module.validate_spec(spec)
            if "refuse" not in spec:
                problems = layout.check_layout(spec)
                if problems:
                    raise ValueError("; ".join(problems))
            return spec
        except ValueError as e:
            feedback = str(e)
            log(trace, "spec_rejected", attempt=attempt, reason=feedback)
    raise OrchestrationError(f"planner gave no valid spec after {MAX_SPEC_RETRIES + 1} tries: {feedback}")


def build(spec, trace):
    prompt = ("Scene spec (JSON):\n" + json.dumps(spec)
              + "\n\nBuild it: compose_scene, then validate_scene and render_preview on the xml_path, "
                "then run_robot_check. Reply with JSON only: {\"xml_path\", \"validate\", \"render\", \"robot\"}.")
    return extract_json(ask("builder", prompt, trace)["text"])


def verify(request, spec, report, trace):
    render = report.get("render", {})
    prompt = (f"Request: {request}\n\nScene spec:\n{json.dumps(spec)}\n\nBuilder report:\n{json.dumps(report)}\n\n"
              f"Read the preview images at {render.get('plan') or render.get('top')} and {render.get('angled')}. "
              "Reply with JSON only: {\"pass\": true|false, \"problems\": [...], \"fixes\": [...]}.")
    verdict = extract_json(ask("verifier", prompt, trace)["text"])
    if not isinstance(verdict.get("pass"), bool):
        raise ValueError("verifier reply has no boolean pass")
    verdict.setdefault("problems", [])
    verdict.setdefault("fixes", [])
    return verdict


def finish(trace, outcome, **fields):
    log(trace, "end", outcome=outcome, **fields)
    return {"outcome": outcome, "trace": str(trace), **fields}


def _run(request, trace):
    spec = get_spec(planner_prompt(request), trace)
    if "refuse" in spec:
        return finish(trace, "refused", reason=spec["refuse"])
    repairs = 0
    while True:
        try:
            gate.normalize(request, spec)
            checks = gate.gate(request, spec)   # code checks first; no model runs if they fail
            log(trace, "gate", checks=checks)
            if not checks["pass"]:
                report = None
                verdict = {"pass": False, "problems": checks["problems"],
                           "fixes": ["change the spec so every object is inside the walls with a gap of at "
                                     "least 2 cm to its neighbours, the robot start is inside the doorway, "
                                     "and every station is at least 0.35 m from objects and walls"]}
            else:
                report = build(spec, trace)
                report["checks"] = checks
                verdict = verify(request, spec, report, trace)
        except (ValueError, KeyError, TypeError) as e:
            report = None
            verdict = {"pass": False, "problems": [f"build step failed: {e}"],
                       "fixes": ["make the spec buildable with the listed tools"]}
        log(trace, "verdict", verdict=verdict, report=report)
        if verdict["pass"]:
            return finish(trace, "pass", repairs=repairs, spec=spec, report=report)
        if repairs == MAX_REPAIRS:
            return finish(trace, "fail", repairs=repairs, reason=f"{MAX_REPAIRS} repair rounds used",
                          problems=verdict["problems"])
        repairs += 1
        spec = get_spec(revise_prompt(request, spec, verdict["problems"], verdict["fixes"]), trace)
        if "refuse" in spec:
            return finish(trace, "refused", repairs=repairs, reason=spec["refuse"])


def run(request, prompt_id):
    TRACES.mkdir(exist_ok=True)
    trace = TRACES / f"{dt.datetime.now():%Y%m%d-%H%M%S}_{prompt_id}.jsonl"
    log(trace, "start", request=request, prompt_id=prompt_id)
    try:
        return _run(request, trace)
    except OrchestrationError as e:
        return finish(trace, "error", reason=str(e))


if __name__ == "__main__":
    import sys
    if len(sys.argv) != 3:
        sys.exit('usage: python orchestrator.py "<request>" <prompt-id>')
    print(json.dumps(run(sys.argv[1], sys.argv[2]), indent=2))
