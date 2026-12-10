"""Check the installed Workbench command boundary without FreeCAD."""

from pathlib import Path
import runpy
import sys
from types import ModuleType, SimpleNamespace
from unittest.mock import Mock, patch


ROOT = Path(__file__).resolve().parents[1]
ADDON = ROOT / "tools" / "development_addon"
ENTRY = ADDON / "freecad" / "tracktemplate_dev" / "init_gui.py"
CREATE_COMMAND = "TrackTemplate_CreateTransition"
EDIT_COMMAND = "TrackTemplate_EditTransition"
VALIDATE_COMMAND = "TrackTemplate_ValidateTransition"
MENU = ("TrackTemplate", (CREATE_COMMAND, EDIT_COMMAND, VALIDATE_COMMAND))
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


def _registered_commands(gui):
    assert gui.addCommand.call_count == 3
    commands = dict(call.args for call in gui.addCommand.call_args_list)
    assert set(commands) == {CREATE_COMMAND, EDIT_COMMAND, VALIDATE_COMMAND}
    return commands


def _validate_menu_setup_failures(
    workbench, native, gui, activate, create, validation,
):
    for method in ("appendMenu", "reloadActive"):
        message = f"injected {method} failure"
        with patch.object(native, method, side_effect=RuntimeError(message)):
            try:
                _activate_workbench(workbench, native)
            except RuntimeError as error:
                assert str(error) == message
            else:
                raise AssertionError(f"Expected {method} failure")
        commands = _registered_commands(gui)
        for command in commands.values():
            assert not command.IsActive()
            command.Activated()
        activate.assert_not_called()
        create.assert_not_called()
        validation.assert_not_called()
        assert not native.visible_menus
        workbench.Deactivated()

    _activate_workbench(workbench, native)
    commands = _registered_commands(gui)
    assert native.menus == [MENU]
    assert native.visible_menus == native.menus
    assert native.reload_count == 1
    assert all(command.IsActive() for command in commands.values())


def _validate_create_command(command, create, qualification, document):
    def exercise_pending_creation(profile, target, *, command_enabled):
        assert profile is qualification
        assert target is document
        assert command_enabled()
        assert not command.IsActive()
        command.Activated()

    create.side_effect = exercise_pending_creation
    command.Activated()
    create.assert_called_once()
    assert command.IsActive()
    create.reset_mock(side_effect=True)


def _check_validation_reporting(command, validation, document, console, status):
    receipt = SimpleNamespace(polyline_length_mm=359.9954)

    def exercise_pending_validation(target):
        assert target is document
        assert not command.IsActive()
        command.Activated()
        return receipt

    validation.side_effect = exercise_pending_validation
    command.Activated()
    validation.assert_called_once_with(document)
    console.PrintError.assert_not_called()
    message = (
        "TrackTemplate Validate Transition: PASS. Centreline length 359.995 mm."
    )
    console.PrintMessage.assert_called_once_with(message + "\n")
    status.showMessage.assert_called_once_with(message, 10000)
    assert command.IsActive()

    validation.reset_mock(side_effect=True)
    status.showMessage.reset_mock()
    detail = "exact-geometry-cleanup-failed: temporary document remained open"
    validation.side_effect = RuntimeError(detail)
    command.Activated()
    validation.assert_called_once_with(document)
    console.PrintMessage.assert_called_once()
    message = f"TrackTemplate Validate Transition: {detail}"
    console.PrintError.assert_called_once_with(message + "\n")
    status.showMessage.assert_called_once_with(message, 10000)
    assert command.IsActive()

    validation.reset_mock(side_effect=True)
    console.PrintMessage.reset_mock()
    console.PrintError.reset_mock()
    status.showMessage.reset_mock()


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
        patch.object(
            freecad_composition, "create_transition_interactively",
        ) as create,
        patch.object(
            freecad_composition, "validate_selected_transition",
        ) as validation,
        patch.object(
            freecad_composition, "can_validate_selected_transition",
        ) as eligible,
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
        commands = _registered_commands(gui)
        command = commands[EDIT_COMMAND]
        create_command = commands[CREATE_COMMAND]
        validate_command = commands[VALIDATE_COMMAND]
        assert command.GetResources()["MenuText"] == "Edit Transition"
        assert create_command.GetResources()["MenuText"] == "Create Transition"
        assert (
            validate_command.GetResources()["MenuText"]
            == "Validate Transition"
        )
        assert native.menus == [MENU]
        assert native.visible_menus == native.menus
        assert native.reload_count == 1
        assert workbench.GetClassName() == "Gui::PythonWorkbench"
        assert workbench.qualification is qualification
        assert app.ActiveDocument is None
        assert not command.IsActive()
        assert not create_command.IsActive()
        assert not validate_command.IsActive()
        eligible.assert_not_called()
        create_command.Activated()
        create.assert_not_called()
        validate_command.Activated()
        validation.assert_not_called()

        activate.assert_not_called()
        assert not command.IsActive()
        document = SimpleNamespace(Name="EntryExit")
        app.ActiveDocument = document
        assert command.IsActive()
        assert create_command.IsActive()
        _validate_create_command(
            create_command, create, qualification, document,
        )
        eligible.return_value = False
        assert not validate_command.IsActive()
        validate_command.Activated()
        validation.assert_not_called()
        eligible.return_value = True
        assert validate_command.IsActive()
        eligible.assert_called_with(document)
        status_bar = gui.getMainWindow.return_value.statusBar.return_value
        _check_validation_reporting(
            validate_command, validation, document, app.Console, status_bar,
        )
        eligible.return_value = False
        assert not validate_command.IsActive()
        validate_command.Activated()
        validation.assert_not_called()
        eligible.return_value = True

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
        assert not create_command.IsActive()
        assert not validate_command.IsActive()
        create_command.Activated()
        create.assert_not_called()
        validate_command.Activated()
        validation.assert_not_called()
        app.Console.PrintError.assert_not_called()

        _activate_workbench(workbench, native)
        assert native.menus == [MENU]
        assert native.visible_menus == native.menus
        assert native.reload_count == 1
        _registered_commands(gui)
        activate.side_effect = RuntimeError("No canonical transitions")
        command.Activated()
        app.Console.PrintError.assert_called_once_with(
            "TrackTemplate Edit Transition: No canonical transitions\n",
        )
        status_bar.showMessage.assert_called_once()

        app.Console.PrintError.reset_mock()
        status_bar.showMessage.reset_mock()
        create.side_effect = RuntimeError("FreeCAD document UndoMode")
        create_command.Activated()
        app.Console.PrintError.assert_called_once_with(
            "TrackTemplate Create Transition: FreeCAD document UndoMode\n",
        )
        status_bar.showMessage.assert_called_once()
        assert create_command.IsActive()

        gui.addCommand.reset_mock()
        activate.reset_mock()
        create.reset_mock(side_effect=True)
        _validate_menu_setup_failures(
            type(workbench)(), _NativeWorkbench(), gui, activate, create,
            validation,
        )

    print("Development Workbench command boundary checks passed")


if __name__ == "__main__":
    validate()
