from pathlib import Path

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
from tensorboard.backend.event_processing.event_accumulator import EventAccumulator

BASE = Path("/data/projects/sprint_dec26/task2_wbc_policy")
RESULTS = BASE / "ProtoMotions_v3.1/results"
OUTPUT = BASE / "final_results/training_curves"

POLICIES = ["g1_tiny_v1", "g1_lab_v1"]

METRICS = {
    "reward": (
        "info/episode_reward",
        "Mean episode reward",
    ),
    "episode_length": (
        "info/episode_length",
        "Mean episode length (steps)",
    ),
    "tracking_error": (
        "eval_mean/gt_err",
        "Mean global translation tracking error (m)",
    ),
}

OUTPUT.mkdir(parents=True, exist_ok=True)

for policy in POLICIES:
    event_files = sorted(
        (RESULTS / policy).rglob("events.out.tfevents*")
    )

    if not event_files:
        raise FileNotFoundError(
            f"No TensorBoard events found for {policy}"
        )

    accumulator = EventAccumulator(
        str(event_files[-1]),
        size_guidance={"scalars": 0},
    )
    accumulator.Reload()

    available = set(accumulator.Tags().get("scalars", []))

    for name, (tag, ylabel) in METRICS.items():
        if tag not in available:
            raise RuntimeError(
                f"Missing metric {tag} for {policy}"
            )

        events = accumulator.Scalars(tag)

        steps = [event.step for event in events]
        values = [event.value for event in events]

        if not values:
            raise RuntimeError(
                f"No values for {tag} in {policy}"
            )

        plt.figure(figsize=(10, 5))
        plt.plot(steps, values, linewidth=1.5)
        plt.title(f"{policy} — {ylabel}")
        plt.xlabel("Training step")
        plt.ylabel(ylabel)
        plt.grid(True, alpha=0.3)
        plt.tight_layout()

        output_path = OUTPUT / f"{policy}_{name}.png"

        plt.savefig(output_path, dpi=200)
        plt.close()

        print(f"Saved: {output_path}")

print("All six training curves generated successfully.")
