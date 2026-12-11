import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from mcp.server.fastmcp import FastMCP
from simtools import core, compose, validate, render, robot

mcp = FastMCP("simtools")


@mcp.tool()
def list_assets(category: str | None = None) -> list[dict]:
    """List simulation-ready assets with id, category, size_m [x, y, z] in metres, mass and static flag."""
    return core.list_assets(category)


@mcp.tool()
def get_asset_info(asset_id: str) -> dict:
    """Size [x, y, z] in metres, mass, friction, category and static flag for one asset id."""
    return core.get_asset_info(asset_id)


@mcp.tool()
def compose_scene(scene_spec: dict) -> dict:
    """Write a MuJoCo XML file from a scene spec. Returns the xml path and warnings.
    Rejects unknown asset ids, objects outside the room and doors that do not fit."""
    return compose.compose_scene(scene_spec)


@mcp.tool()
def validate_scene(xml_path: str) -> dict:
    """Load the scene, check overlaps, run 2 s of physics (stable if every object moves under 1 cm)
    and check the door is wide enough for the robot. Returns pass, problems and numbers."""
    return validate.validate_scene(xml_path)


@mcp.tool()
def render_preview(xml_path: str) -> dict:
    """Render a top-down and an angled PNG of the scene. Returns the two file paths."""
    return render.render_preview(xml_path)


@mcp.tool()
def run_robot_check(xml_path: str) -> dict:
    """Plan a route for the robot from its start to each station around walls and furniture.
    Returns reached or blocked per station, with the path length in metres."""
    return robot.run_robot_check(xml_path)


if __name__ == "__main__":
    mcp.run()
