"""Private worker for the Templot MCP server. Run only inside bubblewrap."""

import base64
import hashlib
import io
import json
import os
from pathlib import Path
import select
import subprocess
import sys
import tempfile
import time


def _run(*args, timeout=8):
    # Wine services can inherit stderr and outlive the command. Pipes
    # would keep communicate() waiting for EOF after the command exits.
    with tempfile.TemporaryFile() as output, tempfile.TemporaryFile() as log:
        result = subprocess.run(
            args,
            stdin=subprocess.DEVNULL,
            stdout=output,
            stderr=log,
            timeout=timeout,
        )
        if result.returncode:
            log.seek(0)
            print(log.read(1024).decode(errors="replace"), file=sys.stderr)
            result.check_returncode()
        output.seek(0)
        return output.read()


def _start(digest):
    # This worker's filesystem and display exist only in the sandbox.
    if Path(__file__) != Path("/desktop.py") or os.environ["DISPLAY"] != ":77":
        raise RuntimeError("The private Templot desktop is required.")
    from Xlib.display import Display

    data = Path("/templot_5.exe").read_bytes()
    if hashlib.sha256(data).hexdigest() != digest:
        raise ValueError("The Templot copy changed before launch.")
    Path(".X11-unix").mkdir(mode=0o1777)
    stdio = dict(
        stdin=subprocess.DEVNULL,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    display = subprocess.Popen(
        [
            "/xvfb",
            ":77",
            "-screen",
            "0",
            "1280x900x24",
            "-nolisten",
            "tcp",
            "-noreset",
        ],
        env={**os.environ, "LD_LIBRARY_PATH": "/xlibs"},
        **stdio,
    )

    # This Bottles winegcc invokes "ccache gcc". Use the compiler
    # directly, without a cache, inside the disposable build directory.
    Path("ccache").write_text('#!/bin/sh\nexec "$@"\n')
    Path("ccache").chmod(0o700)
    _run(
        "winegcc",
        "-m64",
        "-Wall",
        "-o",
        "inspect.exe",
        "/inspect.c",
        "-luser32",
        timeout=20,
    )
    if display.poll() is not None:
        raise RuntimeError("Xvfb did not start.")
    screen = Display(":77")
    _run("wine64", "wineboot.exe", "-i", timeout=45)
    app = Path("/tmp/.wine/drive_c/TEMPLOT_DEV")
    app.mkdir()
    (app / "templot_5.exe").write_bytes(data)
    for folder in (
        "BOX-FILES",
        "SHAPE-FILES",
        "CUSTOM-3D-FILES",
        "STL-FILES-RAW",
        "STL-FILES-FIXED",
        "IMAGE-FILES",
        "EMF-FILES",
        "PDF-FILES",
        "SKETCHBOARD-FILES",
        "internal/dpi",
        "internal/dxf",
        "internal/pre",
        "internal/hlp",
        "internal/fview",
        "internal/tile",
    ):
        (app / folder).mkdir(parents=True)
    process = subprocess.Popen(
        ["wine64", "templot_5.exe"],
        cwd=app,
        **stdio,
    )
    return screen, process


def _inspect(window=None):
    args = [] if window is None else [str(window)]
    # During a dialog handover Wine can fail to enumerate the desktop.
    # Retry a read once. Never repeat a click or retarget a stale handle.
    for attempt in range(2):
        try:
            raw = _run("wine64", "/tmp/inspect.exe.so", *args)
            break
        except subprocess.CalledProcessError as error:
            if window is not None or attempt:
                raise ValueError(
                    "Window unavailable. Inspect again."
                ) from error
            time.sleep(0.2)
    items = []
    for line in raw.decode("utf-8").splitlines():
        hwnd, enabled, left, top, right, bottom, kind, label = line.split("\t")
        items.append(
            {
                "hwnd": int(hwnd),
                "kind": kind,
                "label": " ".join(label.split()),
                "enabled": enabled == "1",
                "rect": [int(left), int(top), int(right), int(bottom)],
            }
        )
    return items


def _capture(display):
    from PIL import Image
    from Xlib import X

    root = display.screen().root
    pixels = root.get_image(0, 0, 1280, 900, X.ZPixmap, 0xFFFFFFFF)
    image = Image.frombytes("RGB", (1280, 900), pixels.data, "raw", "BGRX")
    output = io.BytesIO()
    image.save(output, "PNG")
    return base64.b64encode(output.getvalue()).decode("ascii")


def _action(display, name, args):
    from Xlib import X
    from Xlib import XK
    from Xlib.ext import xtest

    if name == "screenshot":
        return {"png": _capture(display)}
    if name == "inspect":
        return {"items": _inspect(args.get("window"))}
    if name == "click":
        xtest.fake_input(display, X.MotionNotify, x=args["x"], y=args["y"])
        xtest.fake_input(display, X.ButtonPress, 1)
        xtest.fake_input(display, X.ButtonRelease, 1)
    elif name == "key":
        key = display.keysym_to_keycode(XK.string_to_keysym(args["key"]))
        if not key:
            raise ValueError("Unknown key.")
        xtest.fake_input(display, X.KeyPress, key)
        xtest.fake_input(display, X.KeyRelease, key)
    else:
        raise ValueError("Unknown desktop action.")
    display.sync()
    time.sleep(0.3)
    return {"items": _inspect()}


def main():
    """Process one request at a time for this disposable desktop."""
    display, app = _start(sys.argv[1])
    deadline = time.monotonic() + 20
    while app.poll() is None and time.monotonic() < deadline:
        items = _inspect()
        if any("welcome" in item["label"].casefold() for item in items):
            print(json.dumps({"items": items}), flush=True)
            break
        time.sleep(0.3)
    else:
        raise RuntimeError("No Templot window appeared.")

    while app.poll() is None:
        if not select.select([sys.stdin], [], [], 0.5)[0]:
            continue
        line = sys.stdin.readline()
        if not line:
            return
        name, args = json.loads(line)
        try:
            result = _action(display, name, args)
        except ValueError as error:
            result = {"error": str(error)}
        print(json.dumps(result), flush=True)


if __name__ == "__main__":
    main()
