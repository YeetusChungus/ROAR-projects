import math
import os
import yourdfpy

URDF_PATH = os.path.join(
    "robot", "r1pro_description", "r1pro_g1z_2026_description", "r1pro_clean.urdf"
)

# Official FiveAges W2 vendor limits (radians) from Task 3 spec
W2_LIMITS = {
    "torso_joint1": (-1.3526, 0.5627),
    "torso_joint2": (-2.6601, 1.6050),
    "torso_joint3": (-1.7453, 1.7453),
    "torso_joint4": (-3.1416, 3.1416),
    "arm_j1": (-3.1067, 3.1067),
    "arm_j2": (-2.0595, 2.0595),
    "arm_j3": (-2.9322, 2.9322),
    "arm_j4": (-2.4958, 1.0123),
    "arm_j5": (-2.9322, 2.9322),
    "arm_j6": (-1.0123, 1.0123),
    "arm_j7": (-1.3614, 1.3614),
}


def match_w2(jname):
    jn = jname.lower()
    if jn in W2_LIMITS:
        return W2_LIMITS[jn]
    for k in range(1, 8):
        if "arm" in jn and jn.endswith(f"joint{k}"):
            return W2_LIMITS[f"arm_j{k}"]
    return None


def main():
    robot = yourdfpy.URDF.load(URDF_PATH, load_meshes=False)

    md = ["# Robot Joint & Mass Audit (Galaxea R1 Pro vs. FiveAges W2)\n"]
    md.append("## 1. Actuated / Movable Joints\n")
    md.append("| Joint | Type | Lower (rad) | Upper (rad) | Span (deg) | Effort (Nm) | Vel (rad/s) | W2 Vendor Limit (rad) |")
    md.append("| :--- | :---: | :---: | :---: | :---: | :---: | :---: | :---: |")

    print("=== MOVABLE JOINTS ===")
    movable = [j for j in robot.robot.joints if j.type != "fixed"]
    for j in movable:
        lo = j.limit.lower if (j.limit and j.limit.lower is not None) else None
        hi = j.limit.upper if (j.limit and j.limit.upper is not None) else None
        eff = j.limit.effort if (j.limit and j.limit.effort is not None) else None
        vel = j.limit.velocity if (j.limit and j.limit.velocity is not None) else None

        lo_s = f"{lo:.4f}" if lo is not None else "none"
        hi_s = f"{hi:.4f}" if hi is not None else "none"
        span_s = f"{math.degrees(hi - lo):.1f}°" if (lo is not None and hi is not None) else "∞"
        eff_s = f"{eff:.1f}" if eff is not None else "none"
        vel_s = f"{vel:.2f}" if vel is not None else "none"

        w2 = match_w2(j.name)
        w2_s = f"[{w2[0]:.4f}, {w2[1]:.4f}]" if w2 else "—"

        print(f"{j.name:<30} {j.type:<11} [{lo_s:>7}, {hi_s:>7}] ({span_s:>7})  eff={eff_s:>6}  vel={vel_s:>5}  W2={w2_s}")
        md.append(f"| `{j.name}` | {j.type} | {lo_s} | {hi_s} | {span_s} | {eff_s} | {vel_s} | {w2_s} |")

    md.append("\n## 2. Link Masses\n")
    md.append("| Link | Mass (kg) | Flag |")
    md.append("| :--- | :---: | :--- |")

    print("\n=== LINK MASS AUDIT ===")
    total_mass = 0.0
    flagged = []
    for link in robot.robot.links:
        mass = float(link.inertial.mass) if (link.inertial and link.inertial.mass is not None) else 0.0
        total_mass += mass
        flag = ""
        if mass <= 0.0:
            flag = "⚠️ ZERO MASS"
            flagged.append((link.name, mass, flag))
        elif mass < 0.01:
            flag = "⚠️ VERY TINY"
            flagged.append((link.name, mass, flag))
        elif mass > 50.0:
            flag = "⚠️ HUGE MASS"
            flagged.append((link.name, mass, flag))
        md.append(f"| `{link.name}` | {mass:.4f} | {flag} |")

    print(f"Total links: {len(robot.robot.links)} | Total robot mass: {total_mass:.2f} kg")
    print(f"Flagged links (zero/tiny/huge mass): {len(flagged)}")
    for name, m, fl in flagged[:10]:
        print(f"  {name:<32} mass={m:.5f} kg  {fl}")

    with open("JOINT_TABLE.md", "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")
    print("\nSaved full table to JOINT_TABLE.md!")


if __name__ == "__main__":
    main()