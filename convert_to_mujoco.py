import os
import re
import glob
import mujoco
import trimesh

PKG_DIR = os.path.join("robot", "r1pro_description", "r1pro_g1z_2026_description")
SRC_URDF = os.path.join(PKG_DIR, "urdf", "r1pro_2026.urdf")
CLEAN_URDF = os.path.join(PKG_DIR, "r1pro_clean.urdf")
OUT_XML = os.path.join(PKG_DIR, "r1pro.xml")

# 1. Read original URDF (never overwrite original!)
with open(SRC_URDF, "r", encoding="utf-8") as f:
    text = f.read()

# 2. Rule 1: Strip ROS 'package://<pkg>/' prefixes -> relative paths
text = re.sub(r"package://[^/]+/", "", text)

# 3. Rule 2: Convert any .dae meshes to .obj (MuJoCo only reads STL & OBJ)
dae_files = glob.glob(os.path.join(PKG_DIR, "**", "*.dae"), recursive=True)
for dae in dae_files:
    obj = os.path.splitext(dae)[0] + ".obj"
    print(f"Converting {dae} -> {obj}")
    trimesh.load(dae, force="mesh").export(obj)
if dae_files:
    text = re.sub(r"\.dae", ".obj", text, flags=re.IGNORECASE)
else:
    print("No .dae files found (all meshes are already STL/OBJ!).")

# 4. Rule 3: Inject <mujoco><compiler .../></mujoco> right after <robot ...>
mujoco_tag = '\n  <mujoco>\n    <compiler meshdir="." balanceinertia="true" discardvisual="false"/>\n  </mujoco>\n'
if "<mujoco>" not in text:
    text = re.sub(r"(<robot[^>]*>)", r"\1" + mujoco_tag, text, count=1)

with open(CLEAN_URDF, "w", encoding="utf-8") as f:
    f.write(text)
print(f"Wrote cleaned URDF: {CLEAN_URDF}")

# 5. Rule 4: Compile URDF in MuJoCo & export native MJCF (.xml)
model = mujoco.MjModel.from_xml_path(CLEAN_URDF)
mujoco.mj_saveLastXML(OUT_XML, model)
print(f"Compiled & saved MuJoCo XML: {OUT_XML}")
print(f"Stats -> nbody={model.nbody}, njnt={model.njnt}, nq={model.nq}, nv={model.nv}, ngeom={model.ngeom}")

print("\nTorso joints found:")
for i in range(model.njnt):
    name = mujoco.mj_id2name(model, mujoco.mjtObj.mjOBJ_JOINT, i)
    if "torso" in name.lower():
        axis = model.jnt_axis[i]
        lo, hi = model.jnt_range[i]
        print(f"  {name:<20} axis={axis.round(2)}  range=[{lo:.3f}, {hi:.3f}] rad")