#!/usr/bin/env python3
"""Evaluate pretrained and self-trained G1 policies using three metrics."""

import argparse
import csv
import os
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path("/data/projects/sprint_dec26/task2_wbc_policy")
REPO = ROOT / "ProtoMotions_v3.1"
OUTPUT = ROOT / "final_results/metrics/g1_policy_comparison.csv"

MOTION = "examples/data/g1_random_subset_tiny.pt"

POLICIES = {
    "pretrained": "data/pretrained_models/motion_tracker/g1-amass/last.ckpt",
    "self_trained": "results/g1_tiny_v1/last.ckpt",
}

REQUIRED = {
    "success_rate_percent": "eval/tracking_success_rate",
    "mean_joint_error_rad": "eval_mean/joint_angle_error_rad",
    "mean_root_error_cm": "eval_mean/root_position_error_cm",
}


def parse_args():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--policy",
        required=True,
        choices=POLICIES.keys(),
    )
    return parser.parse_args()


def evaluate(policy):
    checkpoint = REPO / POLICIES[policy]
    motion_file = REPO / MOTION

    if not checkpoint.is_file():
        raise FileNotFoundError(checkpoint)

    if not motion_file.is_file():
        raise FileNotFoundError(motion_file)

    command = [
        sys.executable,
        "protomotions/inference_agent.py",
        "--checkpoint", POLICIES[policy],
        "--motion-file", MOTION,
        "--simulator", "isaaclab",
        "--num-envs", "16",
        "--headless",
        "--full-eval",
    ]

    print(f"Evaluating {policy}...", flush=True)

    env = os.environ.copy()
    env["OMNI_KIT_ACCEPT_EULA"] = "YES"
    env["HEADLESS"] = "1"

    process = subprocess.Popen(
        command,
        cwd=REPO,
        env=env,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
    )

    results = {}
    completed = False

    for line in process.stdout:
        print(line, end="", flush=True)

        if "EVALUATION RESULTS" in line:
            completed = True

        for output_name, metric_name in REQUIRED.items():
            match = re.search(
                rf"^\s*{re.escape(metric_name)}:\s*([0-9.eE+-]+)",
                line,
            )
            if match:
                results[output_name] = float(match.group(1))

        if completed and "Overall Score:" in line:
            break

    # Isaac Sim can hang during shutdown after printing results.
    if process.poll() is None:
        process.terminate()
        try:
            process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()

    missing = set(REQUIRED) - set(results)

    if missing:
        raise RuntimeError(
            f"Missing evaluation metrics: {sorted(missing)}"
        )

    results["success_rate_percent"] *= 100.0

    return {
        "policy": policy,
        "checkpoint": POLICIES[policy],
        "motions": 56,
        "success_rate_percent": round(results["success_rate_percent"], 4),
        "mean_joint_error_rad": round(results["mean_joint_error_rad"], 6),
        "mean_root_error_cm": round(results["mean_root_error_cm"], 6),
    }


def save_csv(result):
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)

    rows = []

    if OUTPUT.exists():
        with OUTPUT.open(newline="") as file:
            reader = csv.DictReader(file)
            if reader.fieldnames == list(result.keys()):
                rows = list(reader)

    rows = [
        row for row in rows
        if row["policy"] != result["policy"]
    ]

    rows.append(result)

    order = {"pretrained": 0, "self_trained": 1}
    rows.sort(key=lambda row: order[row["policy"]])

    with OUTPUT.open("w", newline="") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=list(result.keys()),
        )
        writer.writeheader()
        writer.writerows(rows)


def main():
    args = parse_args()
    result = evaluate(args.policy)
    save_csv(result)

    print("\n===== THREE-METRIC RESULTS =====")
    for key, value in result.items():
        print(f"{key}: {value}")

    print(f"\nCSV saved: {OUTPUT}")


if __name__ == "__main__":
    main()
