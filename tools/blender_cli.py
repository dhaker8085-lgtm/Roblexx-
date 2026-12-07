"""Minimal `blender` command-line emulation on top of the bpy module.
Supports: --version, -b, --factory-startup, <file.blend>, -P script, --python-expr, and args after `--`."""
import sys, runpy
argv = sys.argv[1:]
if "--version" in argv or "-v" in argv:
    import bpy; print("Blender " + bpy.app.version_string); sys.exit(0)
pre, post = (argv[:argv.index("--")], argv[argv.index("--"):]) if "--" in argv else (argv, [])
import bpy
scripts, exprs, i = [], [], 0
while i < len(pre):
    t = pre[i]
    if t in ("-b", "--background", "--factory-startup", "-noaudio", "--noaudio"):
        if t == "--factory-startup": bpy.ops.wm.read_factory_settings(use_empty=False)
    elif t in ("-P", "--python"): i += 1; scripts.append(pre[i])
    elif t == "--python-expr": i += 1; exprs.append(pre[i])
    elif t.endswith(".blend"): bpy.ops.wm.open_mainfile(filepath=t)
    i += 1
sys.argv = ["blender"] + pre + post
code = 0
try:
    for e in exprs: exec(e, {"__name__": "__main__"})
    for s in scripts: runpy.run_path(s, run_name="__main__")
except SystemExit as ex:
    code = ex.code if isinstance(ex.code, int) else (0 if ex.code is None else 1)
    if ex.code not in (None, 0) and not isinstance(ex.code, int): print(ex.code)
except Exception:
    import traceback; traceback.print_exc(); code = 1
sys.stdout.flush(); sys.stderr.flush()
import os; os._exit(code)
