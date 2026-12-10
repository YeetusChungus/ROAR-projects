import os
import xml.etree.ElementTree as ET
import mujoco

PKG_DIR = os.path.join("robot", "r1pro_description", "r1pro_g1z_2026_description")
SRC_URDF = os.path.join(PKG_DIR, "r1pro_clean.urdf")
MOB_URDF = os.path.join(PKG_DIR, "r1pro_mobile.urdf")
MOB_XML = os.path.join(PKG_DIR, "r1pro_mobile.xml")

tree = ET.parse(SRC_URDF)
root = tree.getroot()

# 1. Detect the original root link (a link that is never a <child> of any <joint>)
all_links = {el.attrib["name"] for el in root.findall("link")}
child_links = {j.find("child").attrib["link"] for j in root.findall("joint")}
root_links = sorted(all_links - child_links)
base_link_name = root_links[0]
print(f"Detected root link: {base_link_name}")

# 2. Freeze every wheel, steering, and 0-range gripper joint -> type="fixed"
frozen = []
for j in root.findall("joint"):
    jname = j.attrib["name"].lower()
    if any(k in jname for k in ("wheel", "steer", "gripper_finger")):
        j.attrib["type"] = "fixed"
        frozen.append(j.attrib["name"])
print(f"Froze {len(frozen)} joints to type='fixed': {frozen}")

# 3. Append the 3-joint virtual omnidirectional base chain
virtual_xml = f"""
<wrapper>
  <link name="world_anchor"/>
  <link name="base_x_link">
    <inertial>
      <mass value="0.01"/>
      <inertia ixx="1e-4" iyy="1e-4" izz="1e-4" ixy="0" ixz="0" iyz="0"/>
    </inertial>
  </link>
  <link name="base_y_link">
    <inertial>
      <mass value="0.01"/>
      <inertia ixx="1e-4" iyy="1e-4" izz="1e-4" ixy="0" ixz="0" iyz="0"/>
    </inertial>
  </link>
  <joint name="base_x" type="prismatic">
    <parent link="world_anchor"/><child link="base_x_link"/>
    <axis xyz="1 0 0"/><limit lower="-5" upper="5" effort="1000" velocity="1.5"/>
  </joint>
  <joint name="base_y" type="prismatic">
    <parent link="base_x_link"/><child link="base_y_link"/>
    <axis xyz="0 1 0"/><limit lower="-5" upper="5" effort="1000" velocity="1.5"/>
  </joint>
  <joint name="base_yaw" type="continuous">
    <parent link="base_y_link"/><child link="{base_link_name}"/>
    <origin xyz="0 0 0.0" rpy="0 0 0"/>
    <axis xyz="0 0 1"/><limit effort="1000" velocity="1.5"/>
  </joint>
</wrapper>
"""

for elem in ET.fromstring(virtual_xml):
    root.append(elem)

ET.indent(tree, space="  ")
tree.write(MOB_URDF, encoding="utf-8", xml_declaration=True)
print(f"Saved mobile URDF: {MOB_URDF}")

# 4. Compile in MuJoCo & inspect
model = mujoco.MjModel.from_xml_path(MOB_URDF)
mujoco.mj_saveLastXML(MOB_XML, model)
print(f"Compiled mobile MJCF: {MOB_XML}")
print(f"Stats -> nbody={model.nbody}, njnt={model.njnt}, nq={model.nq}, nv={model.nv}")
print("First 5 joints:", [mujoco.mj_id2name(model, mujoco.mjtObj.mjOBJ_JOINT, i) for i in range(min(5, model.njnt))])