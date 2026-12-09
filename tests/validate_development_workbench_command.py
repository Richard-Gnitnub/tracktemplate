"""Check the installed Workbench command boundary without FreeCAD."""

from pathlib import Path
import runpy
import sys
from types import ModuleType, SimpleNamespace
from unittest.mock import Mock, patch


ROOT = Path(__file__).resolve().parents[1]
ADDON = ROOT / "tools" / "development_addon"
ENTRY = ADDON / "freecad" / "tracktemplate_dev" / "init_gui.py"
COMMAND = "TrackTemplate_EditTransition"
sys.path.insert(0, str(ROOT))

from tracktemplate import bootstrap, freecad_composition  # noqa: E402


class _NativeWorkbench:
    """Distinguish configured menus from the last rendered menus."""

    def __init__(self):
        self.menus = []
        self.visible_menus = []
        self.reload_count = 0

    def appendMenu(self, name, commands):
        self.menus.append((name, tuple(commands)))

    def activate(self):
        self.visible_menus = self.menus.copy()

    def reloadActive(self):
        self.reload_count += 1
        self.activate()


class Workbench:
    """Delegate menu operations only after the native object is bound."""

    def appendMenu(self, name, commands):
        self.__Workbench__.appendMenu(name, commands)

    def reloadActive(self):
        self.__Workbench__.reloadActive()


def _activate_workbench(workbench, native):
    """Match FreeCAD 1.1.4 Application::activateWorkbench binding order."""
    if not hasattr(workbench, "__Workbench__"):
        native_type = workbench.GetClassName()
        if native_type == "Gui::PythonWorkbench":
            workbench.__Workbench__ = native
        workbench.Initialize()
        if not native_type:
            native_type = workbench.GetClassName()
        assert native_type == "Gui::PythonWorkbench"

    native.activate()
    workbench.__Workbench__ = native
    workbench.Activated()


def _validate_menu_setup_failures(workbench, native, gui, activate):
    for method in ("appendMenu", "reloadActive"):
        message = f"injected {method} failure"
        with patch.object(native, method, side_effect=RuntimeError(message)):
            try:
                _activate_workbench(workbench, native)
            except RuntimeError as error:
                assert str(error) == message
            else:
                raise AssertionError(f"Expected {method} failure")
        command = gui.addCommand.call_args.args[1]
        assert not command.IsActive()
        command.Activated()
        activate.assert_not_called()
        assert not native.visible_menus
        workbench.Deactivated()

    _activate_workbench(workbench, native)
    gui.addCommand.assert_called_once()
    assert native.menus == [("TrackTemplate", (COMMAND,))]
    assert native.visible_menus == native.menus
    assert native.reload_count == 1
    assert command.IsActive()


def validate():
    gui = ModuleType("FreeCADGui")
    gui.Workbench = Workbench
    gui.addWorkbench = Mock()
    gui.addCommand = Mock()
    gui.getMainWindow = Mock()
    app = ModuleType("FreeCAD")
    app.ActiveDocument = None
    app.Console = Mock()
    delete_on_close = object()
    qt_core = ModuleType("PySide6.QtCore")
    qt_core.Qt = SimpleNamespace(
        WidgetAttribute=SimpleNamespace(WA_DeleteOnClose=delete_on_close),
    )
    qualification = object()
    origins = {
        "tracktemplate": ADDON / "tracktemplate" / "__init__.py",
        "tracktemplate.bootstrap": ADDON / "tracktemplate" / "bootstrap.py",
        "tracktemplate.freecad_composition": (
            ADDON / "tracktemplate" / "freecad_composition.py"
        ),
    }

    def installed_spec(name):
        return Mock(origin=str(origins[name]))

    with (
        patch.dict(sys.modules, {
            "FreeCAD": app,
            "FreeCADGui": gui,
            "PySide6.QtCore": qt_core,
        }),
        patch("importlib.util.find_spec", side_effect=installed_spec),
        patch.object(bootstrap, "require_qualified_runtime") as qualify,
        patch.object(
            freecad_composition, "activate_transition_editing",
        ) as activate,
    ):
        runpy.run_path(str(ENTRY))
        gui.addWorkbench.assert_called_once()
        workbench, = gui.addWorkbench.call_args.args
        native = _NativeWorkbench()
        gui.addCommand.assert_not_called()
        assert not hasattr(workbench, "__Workbench__")
        assert not workbench.GetClassName()

        qualify.side_effect = RuntimeError("runtime not qualified")
        try:
            _activate_workbench(workbench, native)
        except RuntimeError as error:
            assert str(error) == "runtime not qualified"
        else:
            raise AssertionError("The Workbench accepted an unqualified runtime")
        gui.addCommand.assert_not_called()
        assert not native.menus
        assert not hasattr(workbench, "__Workbench__")
        assert not workbench.GetClassName()

        qualify.side_effect = None
        qualify.return_value = qualification
        _activate_workbench(workbench, native)
        gui.addCommand.assert_called_once()
        name, command = gui.addCommand.call_args.args
        assert name == COMMAND
        assert command.GetResources()["MenuText"] == "Edit Transition"
        assert native.menus == [("TrackTemplate", (COMMAND,))]
        assert native.visible_menus == native.menus
        assert native.reload_count == 1
        assert workbench.GetClassName() == "Gui::PythonWorkbench"
        assert workbench.qualification is qualification
        assert app.ActiveDocument is None
        assert not command.IsActive()

        activate.assert_not_called()
        assert not command.IsActive()
        document = SimpleNamespace(Name="EntryExit")
        app.ActiveDocument = document
        assert command.IsActive()

        lifecycle = activate.return_value
        lifecycle.active = True
        lifecycle.state = "active"
        command.Activated()
        activate.assert_called_once_with(
            qualification, document, follow_gui=True,
        )
        lifecycle.show_editor.assert_called_once()
        command.Activated()
        activate.assert_called_once()
        assert lifecycle.show_editor.call_count == 2

        # Command dismissal retires the explicit session. Start a fresh one
        # before switching Workbenches to exercise the other cleanup entry.
        dialog = lifecycle.show_editor.return_value.dialog
        dialog.setAttribute.assert_called_once_with(delete_on_close)
        finished = dialog.finished
        finished.connect.assert_called_once()
        callback, = finished.connect.call_args.args
        callback(0)
        lifecycle.deactivate.assert_called_once()
        lifecycle.reset_mock()
        activate.reset_mock()
        command.Activated()
        activate.assert_called_once()
        workbench.Deactivated()
        lifecycle.deactivate.assert_called_once()
        assert not command.IsActive()
        app.Console.PrintError.assert_not_called()

        _activate_workbench(workbench, native)
        assert native.menus == [("TrackTemplate", (COMMAND,))]
        assert native.visible_menus == native.menus
        assert native.reload_count == 1
        gui.addCommand.assert_called_once()
        activate.side_effect = RuntimeError("No canonical transitions")
        command.Activated()
        app.Console.PrintError.assert_called_once_with(
            "TrackTemplate Edit Transition: No canonical transitions\n",
        )
        status_bar = gui.getMainWindow.return_value.statusBar.return_value
        status_bar.showMessage.assert_called_once()

        gui.addCommand.reset_mock()
        activate.reset_mock()
        _validate_menu_setup_failures(
            type(workbench)(), _NativeWorkbench(), gui, activate,
        )

    print("Development Workbench command boundary checks passed")


if __name__ == "__main__":
    validate()
