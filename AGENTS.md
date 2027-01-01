# Fabrica Workspace Rules

## Mandatory FreeCAD Visual Validation

Whenever any FreeCAD Python file under `cad-designs/` is created or modified (part scripts `P1_*.py`–`P12_*.py`, `params.py`, or assembly scripts such as `assembly.py`, `motor_follower_assembly.py`, `motorized_assembly.py`, `follower_assembly.py`, `interface_assembly.py`):

1. **Read and follow** `/home/vikram/.gemini/config/plugins/freecad/skills/freecad-visual-validation/SKILL.md` (`freecad-visual-validation`).
2. **Run visual validation on the touched parts/assemblies** using the `freecad` MCP tools (`render_freecad_script`, `inspect_freecad_assembly`, `section_freecad_model`, and `check_interference` for assemblies) before finishing the task.
3. **Return the structured `VISUAL VALIDATION REPORT`** with clickable `file://` links to all rendered images.
4. If the `freecad` MCP renderer is unavailable or fails (e.g., connection EOF), state that explicitly and fall back to CLI export (`/snap/bin/freecad.cmd`) plus STL bounding-box verification so geometry checks are still reported.
