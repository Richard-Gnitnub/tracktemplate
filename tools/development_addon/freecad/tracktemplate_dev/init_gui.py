"""Register the internal TrackTemplate development Workbench."""

from importlib.util import find_spec
from pathlib import Path

import FreeCADGui


def _require_installed_module(name, expected):
    spec = find_spec(name)
    origin = spec.origin if spec else None
    if origin is None or Path(origin).resolve() != expected:
        raise RuntimeError(
            f"TrackTemplate resolved {name} to {origin!r}."
            f" Expected {expected}."
        )


class TrackTemplateDevelopmentWorkbench(FreeCADGui.Workbench):
    """Qualify the installed modular package when FreeCAD selects it."""

    MenuText = "TrackTemplate (Development)"
    ToolTip = "Check TrackTemplate development startup."
    qualification = None

    def Initialize(self):
        """Check installed module origins and qualify the runtime."""
        self.qualification = None
        addon_root = Path(__file__).resolve().parents[2]
        package = addon_root / "tracktemplate"
        _require_installed_module("tracktemplate", package / "__init__.py")
        _require_installed_module(
            "tracktemplate.bootstrap", package / "bootstrap.py",
        )
        from tracktemplate.bootstrap import require_qualified_runtime

        contract = addon_root / "reference/contracts/phase1-compatibility.json"
        self.qualification = require_qualified_runtime(contract)

    def GetClassName(self):
        """Expose the FreeCAD Workbench type after runtime qualification."""
        # FreeCAD checks again after Initialize. An earlier type would cache
        # the Workbench even if Initialize failed.
        if self.qualification is None:
            return ""
        return "Gui::PythonWorkbench"


FreeCADGui.addWorkbench(TrackTemplateDevelopmentWorkbench())
