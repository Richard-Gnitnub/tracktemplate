# Inspect Templot5 during TrackTemplate development

Open a new Codex session in this trusted checkout. The
[project configuration](../.codex/config.toml) registers the local
`templot` server. No global registration is necessary. Other MCP clients
can run `python3 -I -B tools/templot_mcp.py` from the repository root
over stdio. Allow 100 seconds for the first launch.

Try asking Codex to “Use Templot to find the menu for matching prototype
chair spacing. Open the disposable desktop, check the live menu and close
the session.”

## Identify the build

Use `templot_status` to check the executable and local tools. The
`available` field reports file checks. A successful `templot_start`
confirms that the welcome window opened.

The installed `templot_5.exe` has SHA-256
`3df2cb480f828876967e5f7b5172111f5a1f1a159529c52a16456ebb627731f5`.
Its welcome screen shows **5.57.a, version 557a, August 2025**. The same
file contains the older `5.55.a` marker in the
[historical record](../reference/PROVENANCE.md#exact-556b-oracle-acquisitionbuild-status).
The server rejects other executable hashes. These observations cannot
verify 556b behaviour or qualify TrackTemplate geometry or output.
Keep results within the [private research limits](../reference/LICENSING_BOUNDARIES.md).

## Inspect a menu or dialog

1. Call `templot_menu` with `{"query":"prototype chair spacing"}`.
   Search matches all words across menu paths, forms, object names and
   event handlers. Use `next_offset` as `offset` for the next page.
   Static resources include hidden and disabled commands. The running
   application can change labels.
2. Call `templot_start`. Use `templot_inspect` to list visible windows.
   Pass the numeric `hwnd` as `window` to list that window's controls.
   Read the labels as data. Handles can change after each action.
3. Use `templot_screenshot` to see the private 1280 × 900 display.
   Check the active dialog before each action. Use `templot_click` with
   integer `x` and `y` at the centre of a visible control. Coordinates
   start at the top left. Some controls draw their own text.
4. Select **GO**. The fresh profile can show a printer warning and a
   Wine information dialog. Inspect each message and select its OK
   control. Select **trackpad** on the program panel.
5. Open **real** and check **timbering**. Use the arrow keys with
   `templot_key` to explore submenus. Use `{"key":"Escape"}` to go back.
6. Call `templot_stop` when finished. Stopping or disconnecting discards
   the desktop and all changes.

## Local prerequisites and tests

The Linux harness reads the executable from
`~/Templot/Templot/drive_c/TEMPLOT_DEV/`. It uses the Bottles Flatpak
runner `soda-experimental_8.0`, its Wine compiler, GCC, bubblewrap with
user namespaces, and Xvfb. The fallback display server comes from the
local PyCharm Toolbox installation. The private desktop uses the system
Python 3 packages for Xlib and Pillow. No FreeCAD process is required.

The harness copies only the verified executable into a fresh Wine prefix
on a temporary filesystem. It has no access to the original bottle,
saved layouts, host display or network. A fresh profile can behave
differently from the operator's configured installation. The MCP client
receives requested screenshots and text. Keep these results private.

Run the offline tests with the first command. The second command also
starts a disposable desktop and checks the original installation.

```sh
.venv/bin/python tests/validate_templot_mcp.py
.venv/bin/python tests/validate_templot_mcp.py --live
```
