import os
import sys
import shutil
import subprocess

CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
if CURRENT_DIR not in sys.path:
    sys.path.insert(0, CURRENT_DIR)

from params import EXPORT_DIR, PART_IDS, SCALED_PARTS

SCALE_256 = 1.0
SCALE_180 = 180.0 / 256.0


def find_freecad_cmd():
    # 1. Respect explicit environment variable override
    env_cmd = os.environ.get("FREECAD_CMD")
    if env_cmd and (shutil.which(env_cmd) or os.path.exists(env_cmd)):
        return env_cmd
    # 2. Check system PATH (including snap's freecad.cmd)
    for candidate in ["freecadcmd", "FreeCADCmd", "freecad.cmd", "freecad"]:
        found = shutil.which(candidate)
        if found:
            return found
    return "freecadcmd"


FREECAD_CMD = find_freecad_cmd()


def clear_exports():
    os.makedirs(EXPORT_DIR, exist_ok=True)
    removed = 0
    for entry in os.listdir(EXPORT_DIR):
        full_path = os.path.join(EXPORT_DIR, entry)
        if os.path.isdir(full_path):
            shutil.rmtree(full_path)
        else:
            os.remove(full_path)
        removed += 1
    print(f"Cleared {removed} old export item(s) from: {EXPORT_DIR}")


def run_script(script_path, scale):
    rel_path = os.path.relpath(script_path, CURRENT_DIR)
    bed_mm = round(256.0 * scale)
    print(f"\n--- Building {rel_path} ({bed_mm}mm, SCALE={scale:.6f}) ---")
    sys.stdout.flush()
    try:
        env = os.environ.copy()
        # Strip python path overrides so child freecadcmd uses its own bundled python
        env.pop("PYTHONHOME", None)
        env.pop("PYTHONPATH", None)
        env["FABRICA_SCALE"] = str(scale)
        env["FABRICA_EXPORT_DIR"] = EXPORT_DIR
        result = subprocess.run(
            [FREECAD_CMD, script_path],
            env=env,
            capture_output=True,
            text=True,
            check=False,
        )
        print(result.stdout)
        if result.stderr.strip():
            print(result.stderr)
        has_error = (
            result.returncode != 0
            or "Exception while processing file:" in result.stdout
            or "Traceback (most recent call last):" in result.stdout
            or "Error:" in result.stderr
            or "Exception:" in result.stderr
        )
        if not has_error:
            print(f"  [SUCCESS] {rel_path} ({bed_mm}mm)")
            return True
        else:
            print(f"  [FAILED] {rel_path} ({bed_mm}mm, Exit code: {result.returncode})")
            return False
    except Exception as e:
        print(f"  [FAILED] {rel_path} ({bed_mm}mm): {e}")
        return False


def main():
    print("=== Starting Fabrica CAD Export All ===")
    print(f"Export directory: {EXPORT_DIR}")
    print(f"FreeCAD command:  {FREECAD_CMD}")

    all_parts = [f"{prefix}_{name}.py" for name, prefix in PART_IDS.items()]
    scaled_parts = [f"{prefix}_{name}.py" for name, prefix in PART_IDS.items() if name in SCALED_PARTS]
    assembly_scripts = [
        "motorized_assembly.py",
        "follower_assembly.py",
        "motor_follower_assembly.py",
        "interface_assembly.py",
        "assembly.py",
    ]

    custom_scale = os.environ.get("FABRICA_SCALE")
    if custom_scale:
        scale_val = float(custom_scale)
        jobs = [(os.path.join(CURRENT_DIR, script), scale_val) for script in all_parts]
        jobs += [(os.path.join(CURRENT_DIR, script), scale_val) for script in assembly_scripts]
        os.makedirs(EXPORT_DIR, exist_ok=True)
        print(f"Custom FABRICA_SCALE={scale_val:.6f}: exporting {len(jobs)} part(s) and assembly(ies) without clearing existing files.")
    else:
        clear_exports()
        jobs = [(os.path.join(CURRENT_DIR, script), SCALE_256) for script in all_parts]
        jobs += [(os.path.join(CURRENT_DIR, script), SCALE_180) for script in scaled_parts]
        jobs += [(os.path.join(CURRENT_DIR, script), SCALE_256) for script in assembly_scripts]

    passed = 0
    total = len(jobs)

    for script_path, scale in jobs:
        if not os.path.exists(script_path):
            print(f"  [MISSING] {script_path}")
            continue
        if run_script(script_path, scale):
            passed += 1

    print("\n==========================================")
    print(f"Export All Summary: {passed}/{total} builds completed successfully.")
    print(f"Output directory:   {EXPORT_DIR}")
    print("==========================================")
    if passed < total:
        sys.exit(1)


if __name__ == "__main__":
    main()
