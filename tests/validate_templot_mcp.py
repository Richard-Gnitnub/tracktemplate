#!/usr/bin/env python3
"""Test Templot MCP offline. Only --live starts a disposable Wine session."""

import argparse
import base64
from contextlib import contextmanager
import hashlib
import itertools
import json
from pathlib import Path
import select
import struct
import subprocess
import sys
import tempfile
import time
import tomllib


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools import templot_menus  # noqa: E402


SERVER = Path("tools/templot_mcp.py")
EXE = Path("Templot/Templot/drive_c/TEMPLOT_DEV/templot_5.exe")
EXPECTED_SHA256 = (
    "3df2cb480f828876967e5f7b5172111f5a1f1a159529c52a16456ebb627731f5"
)
VERSION = "2025-11-25"
TOOLS = {
    "status",
    "start",
    "inspect",
    "menu",
    "key",
    "click",
    "screenshot",
    "stop",
}


@contextmanager
def _session(home, command=None):
    """Drive one stdio server. Offline tests never inherit the user home."""
    env = None if home is None else {"HOME": home, "PATH": home}
    with subprocess.Popen(
        command or [sys.executable, "-I", "-B", SERVER],
        cwd=ROOT / "tests" if command else ROOT,
        env=env,
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
    ) as process:
        ids = itertools.count()

        def receive(number):
            timeout = 100 if home is None else 5
            if not select.select([process.stdout], [], [], timeout)[0]:
                raise TimeoutError(f"No MCP reply for request {number}")
            reply = json.loads(process.stdout.readline())
            assert reply["jsonrpc"] == "2.0" and reply["id"] == number
            return reply

        def request(method, **params):
            message = {"jsonrpc": "2.0", "method": method, "params": params}
            if method != "notifications/initialized":
                message["id"] = next(ids)
            process.stdin.write(json.dumps(message).encode() + b"\n")
            process.stdin.flush()
            if "id" in message:
                return receive(message["id"])

        def call(name, reject=False, **arguments):
            reply = request(
                "tools/call", name="templot_" + name, arguments=arguments
            )
            result = reply["result"]
            assert result.get("isError", False) is reject, (name, result)
            (item,) = result["content"]
            if reject:
                return item["text"]
            if name == "screenshot":
                return item
            return json.loads(item["text"])

        try:
            process.stdin.write(b"{\n")
            process.stdin.flush()
            assert receive(None)["error"]["code"] == -32700
            handshake = request(
                "initialize",
                protocolVersion=VERSION,
                capabilities={},
                clientInfo={"name": "test", "version": "1"},
            )["result"]
            assert handshake["protocolVersion"] == VERSION
            assert "tools" in handshake["capabilities"]
            request("notifications/initialized")
            assert request("ping")["result"] == {}
            tools = request("tools/list")["result"]["tools"]
            assert all(t["inputSchema"]["type"] == "object" for t in tools)
            assert {t["name"] for t in tools} == {
                "templot_" + t for t in TOOLS
            }
            assert request("unknown")["error"]["code"] == -32601
            unknown = request("tools/call", name="templot_unknown")
            assert unknown["error"]["code"] == -32602
            yield call
        finally:
            process.stdin.close()
            try:
                assert process.wait(timeout=10) == 0
            except subprocess.TimeoutExpired:
                process.kill()
                raise


def _menu_resources():
    # Original Lazarus form with one menu and two nested commands.
    data = (
        b"TPF0\x05TDemo\x04Demo\0\x09TMainMenu\x04Main\0"
        b"\x09TMenuItem\x03top\x07Caption\x06\x05&View\0"
        b"\x09TMenuItem\x03inc\x07Caption\x06\x07Zoom in\0\0"
        b"\x09TMenuItem\x03dec\x07Caption\x06\x08Zoom out"
        b"\x07OnClick\x07\x05Reset\0\0\0\0"
    )
    for invalid in (b"", data[:-1]):
        try:
            templot_menus.search(invalid, "zoom")
        except ValueError:
            continue
        raise AssertionError("Accepted a missing or truncated menu")

    first = templot_menus.search(data, "view ZOOM", limit=1)
    assert first["total"] == 2 and first["next_offset"] == 1
    assert first["matches"][0]["path"] == ["View", "Zoom in"]
    end = templot_menus.search(data, "view ZOOM", offset=1, limit=1)
    (match,) = end["matches"]
    assert end["next_offset"] is None
    assert match["path"] == ["View", "Zoom out"]
    assert match["handler"] == "Reset"


def _offline(home):
    # No runnable executable or Wine runner exists in these homes.
    for case in ("missing", "directory", "damaged"):
        root = home / case
        root.mkdir()
        path = root / EXE
        if case == "directory":
            path.mkdir(parents=True)
        elif case == "damaged":
            path.parent.mkdir(parents=True)
            path.write_bytes(b"MZ invalid build")
        with _session(root) as call:
            status = call("status")
            assert status["available"] is False and status["running"] is False
            assert status["reason"]
            assert call("start", reject=True) == status["reason"]
            assert (
                call("menu", query="timber", reject=True) == status["reason"]
            )
            assert call("status")["running"] is False
            if case != "missing":
                continue
            for name, args in (
                ("inspect", {}),
                ("screenshot", {}),
                ("key", {"key": "Escape"}),
                ("click", {"x": 1279, "y": 899}),
            ):
                assert "templot_start" in call(name, reject=True, **args)
            # Check argument rejection before a stopped session can mask it.
            for name, args in (
                ("status", {"path": "/tmp/other.exe"}),
                ("click", {"x": True, "y": 1}),
                ("click", {"x": -1, "y": 0}),
                ("click", {"x": 1280, "y": 0}),
                ("click", {"x": 0, "y": 900}),
                ("click", {"x": 0}),
                ("inspect", {"window": "12"}),
                ("key", {"key": "Alt+F4"}),
                ("menu", {"query": 3}),
                ("menu", {"query": "timber", "offset": -1}),
            ):
                error = call(name, reject=True, **args)
                assert "schema" in error or "arguments" in error
            assert call("stop")["running"] is False


def _wait_window(call, *labels):
    deadline = time.monotonic() + 30
    while time.monotonic() < deadline:
        windows = call("inspect")["items"]
        for label in labels:
            for item in windows:
                if item["enabled"] and label in item["label"].casefold():
                    return item
        time.sleep(0.3)
    raise TimeoutError(f"Expected enabled window matching {labels}")


def _press(call, window, caption):
    controls = call("inspect", window=window["hwnd"])["items"]
    (button,) = [
        c for c in controls if c["enabled"] and c["label"].strip() == caption
    ]
    left, top, right, bottom = button["rect"]
    assert left < right and top < bottom and button["kind"]
    call("click", x=(left + right) // 2, y=(top + bottom) // 2)


def _original_files():
    """Fingerprint the original installation without reading saved layouts."""
    bottle = (Path.home() / EXE).parents[2]
    for file in ("bottle.yml", "system.reg", "user.reg", "userdef.reg"):
        yield file, hashlib.sha256((bottle / file).read_bytes()).digest()
    folder = (Path.home() / EXE).parent
    for path in sorted(folder.rglob("*")):
        stat = path.lstat()
        yield path.relative_to(folder), stat.st_size, stat.st_mtime_ns


def _live(command):
    original = list(_original_files())
    with _session(None, command) as call:
        status = call("status")
        assert status["available"] is True and status["running"] is False, (
            status
        )
        assert status["sha256"] == EXPECTED_SHA256
        assert status["welcome_version"] == "5.57.a"
        assert status["historical_marker"] == "5.55.a"
        assert status["oracle_556b"] is False
        matches = call("menu", query="timber")["matches"]
        assert matches and all("timber" in str(m).casefold() for m in matches)
        chair = call("menu", query="curvi_match_chairs_menu_entry")
        (entry,) = chair["matches"]
        assert entry["form"] == "pad_form"
        assert entry["path"] == [
            "real",
            "timbering",
            "curviform timbering",
            "match prototype chair spacing",
        ]
        assert call("status")["running"] is False
        try:
            assert call("start")["items"]
            assert call("status")["running"] is True
            _press(call, _wait_window(call, "welcome"), "GO")
            _press(call, _wait_window(call, "printer"), "O K")
            # The trackpad can appear briefly before this second dialog.
            _press(call, _wait_window(call, "linux", "wine"), "OK")
            _wait_window(call, "trackpad")
            _press(call, _wait_window(call, "program panel"), "&trackpad")
            # The verified build shows "real" here on our 1280x900 screen.
            call("click", x=458, y=33)
            items = call("inspect")["items"]
            assert any(w["kind"] == "#32768" for w in items), items
            image = call("screenshot")
            assert (
                image["type"] == "image" and image["mimeType"] == "image/png"
            )
            png = base64.b64decode(image["data"], validate=True)
            assert png.startswith(b"\x89PNG\r\n\x1a\n")
            assert struct.unpack(">II", png[16:24]) == (1280, 900)
            call("key", key="Escape")
            items = call("inspect")["items"]
            assert not any(w["kind"] == "#32768" for w in items), items
        finally:
            assert call("stop")["running"] is False
            assert list(_original_files()) == original
        assert call("status")["running"] is False


def validate():
    """Check registration and offline failures, then optional live use."""
    if not __debug__:
        raise RuntimeError("Run validation with Python assertions enabled.")
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--live", action="store_true")
    args = parser.parse_args()
    config = tomllib.loads((ROOT / ".codex/config.toml").read_text())
    launch = config["mcp_servers"]["templot"]
    assert any(SERVER.as_posix() in arg for arg in launch["args"])
    _menu_resources()
    with tempfile.TemporaryDirectory() as directory:
        _offline(Path(directory))
    print("Templot MCP offline validation passed")
    if args.live:
        _live([launch["command"], *launch["args"]])
        print("Templot MCP live validation passed")


if __name__ == "__main__":
    validate()
