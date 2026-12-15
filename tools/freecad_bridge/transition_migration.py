"""Launch the copied-target migration fixture in a guarded GUI session."""

from runpy import run_path


def run_gui_migration(path):
    """Run the existing fixture with the host's GUI binding."""
    import FreeCAD as App

    if not App.GuiUp:
        raise RuntimeError("The FreeCAD GUI is required")
    import FreeCADGui as Gui

    # run_path temporarily replaces the module used by FreeCAD callbacks.
    return run_path(str(path), run_name="__main__", init_globals={"Gui": Gui})
