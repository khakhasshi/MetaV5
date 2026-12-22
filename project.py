"""Run from a working copy. Rebuild, reports and video replace their outputs."""
from pathlib import Path
import argparse
import os
import shutil
import subprocess
import sys

ROOT = Path(__file__).resolve().parent
BLENDER = os.getenv("BLENDER") or shutil.which("blender") or "/Applications/Blender.app/Contents/MacOS/Blender"
FFMPEG = os.getenv("FFMPEG", "ffmpeg")


def run(*args):
    print("+", *args, flush=True)
    subprocess.run(args, cwd=ROOT, check=True)


def blend(script, scene=None, *args):
    load = [scene] if scene else []
    run(BLENDER, "-b", "--factory-startup", "--disable-autoexec",
        "--python-exit-code", "1", *load, "-P", script, "--", *args)


def verify():
    for scene in SCENES:
        blend("tools/inspect_scene.py", scene)
    for path, test in TESTS:
        blend(test, path)


RIG = "MetaV5_Rig.blend"
FILM = "Motion/MetaV5_Motion.blend"
SCENES = ["MetaV5.blend","MetaV5_Bike.blend", RIG, FILM,"MetaV5_Idler.blend"]
TESTS = [("MetaV5_Idler.blend","verify_rig.py"), (RIG, "verify_rig.py"), (RIG, "fork_check.py"),
         (FILM, "Motion/verify.py"), (FILM, "fork_check.py"), (RIG, "sweep.py"), ("MetaV5_Idler.blend", "sweep.py")]


def rebuild():
    (ROOT / "gallery").mkdir(exist_ok=True)
    (ROOT / "Motion/.work").mkdir(exist_ok=True)
    blend("frame.py")
    blend("bike.py")
    blend("rig_bike.py")
    blend("rig_bike.py",None,"--idler")
    blend("Motion/direct.py", RIG)


def reports():
    blend("measure.py", RIG)
    blend("compare.py", RIG)
    blend("compare.py", "MetaV5_Idler.blend")
    run(sys.executable, "report.py")
    blend("gallery.py", RIG, "profile", "perspective", "reverse", "transmission", "cockpit")
    blend("gallery.py", "MetaV5_Idler.blend", "transmission")
    blend("dark_studio.py", "MetaV5_Bike.blend")


def video():
    (ROOT / "Motion/.work").mkdir(exist_ok=True)
    blend("Motion/render.py", FILM, "1", "390")
    blend("Motion/fork_close.py", FILM)
    run(sys.executable, "Motion/compose.py")
    run(sys.executable, "Motion/fork_finish.py")


if __name__ == "__main__":
    commands = (verify, rebuild, reports, video)
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("command", choices=[c.__name__ for c in commands])
    args = parser.parse_args()
    (ROOT / ".work").mkdir(exist_ok=True)
    os.environ["FFMPEG"] = FFMPEG
    next(c for c in commands if c.__name__ == args.command)()
