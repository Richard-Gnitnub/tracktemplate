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
CREATE_B8_COMMAND = "TrackTemplate_CreateB8Turnout"
BUILD_B8_COMMAND = "TrackTemplate_BuildB8ReferenceTurnout"
GENERATE_SET001_COMMAND = "TrackTemplate_CoreGenerateSet001"
EXPORT_XO001_COMMAND = "TrackTemplate_SelectedExportXo001"
COMMANDS = (
    CREATE_COMMAND, EDIT_COMMAND, VALIDATE_COMMAND, CREATE_B8_COMMAND,
    BUILD_B8_COMMAND, GENERATE_SET001_COMMAND, EXPORT_XO001_COMMAND,
)
MENU = ("TrackTemplate", COMMANDS)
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
    assert gui.addCommand.call_count == len(COMMANDS)
    commands = dict(call.args for call in gui.addCommand.call_args_list)
    assert set(commands) == set(COMMANDS)
    return commands


def _validate_menu_setup_failures(
    workbench, native, gui, *actions,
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
        for action in actions:
            action.assert_not_called()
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


def _check_b8_reporting(command, build, document, console, status):
    build.assert_not_called()
    console.PrintMessage.assert_not_called()
    status.showMessage.assert_not_called()

    def complete(target, *, command_enabled):
        assert target is document and command_enabled()
        assert not command.IsActive()
        command.Activated()
        return {"chair_count": 98}

    build.side_effect = complete
    command.Activated()
    build.assert_called_once()
    message = (
        "TrackTemplate Build B8 Reference Turnout: "
        "built 98 chairs in a separate document."
    )
    console.PrintMessage.assert_called_once_with(message + "\n")
    status.showMessage.assert_called_once_with(message, 10000)
    assert command.IsActive()
    console.PrintMessage.reset_mock()
    status.showMessage.reset_mock()
    build.reset_mock(side_effect=True)
    build.return_value = None
    command.Activated()
    build.assert_called_once()
    console.PrintMessage.assert_not_called()
    status.showMessage.assert_not_called()
    build.reset_mock()

    error = ValueError("The reviewed checkpoint hash changed.")
    error.add_note("B8 preview cleanup diagnostic.")
    build.side_effect = error
    command.Activated()
    message = f"TrackTemplate Build B8 Reference Turnout: {error}"
    console.PrintError.assert_called_once_with(
        message + "\nB8 preview cleanup diagnostic.\n",
    )
    status.showMessage.assert_called_once_with(message, 10000)
    console.PrintError.reset_mock()
    status.showMessage.reset_mock()
    build.reset_mock(side_effect=True)


def _check_b8_creation_reporting(
    command, create, qualification, document, console, status,
):
    def complete(profile, target, *, command_enabled):
        assert profile is qualification
        assert target is document and command_enabled()
        assert not command.IsActive()
        command.Activated()
        return SimpleNamespace(Label="REA B 1:8 turnout (research)")

    create.side_effect = complete
    command.Activated()
    create.assert_called_once()
    message = (
        "TrackTemplate Create B8 Turnout: created REA B 1:8 turnout (research). "
        "Select it in the tree to build the reference model."
    )
    console.PrintMessage.assert_called_once_with(message + "\n")
    status.showMessage.assert_called_once_with(message, 10000)
    assert command.IsActive()
    status.showMessage.reset_mock()

    error = RuntimeError("B8 host has other turnout or crossover records.")
    create.side_effect = error
    command.Activated()
    message = f"TrackTemplate Create B8 Turnout: {error}"
    console.PrintError.assert_called_once_with(message + "\n")
    status.showMessage.assert_called_once_with(message, 10000)
    assert command.IsActive()
    create.reset_mock(side_effect=True)
    console.PrintMessage.reset_mock()
    console.PrintError.reset_mock()
    status.showMessage.reset_mock()


def _check_core_generate_reporting(command, generate, qualification, document,
                                   console, status):
    title = "TrackTemplate Core Generate SET-001"

    def publish(profile, target, *, command_enabled):
        assert profile is qualification and target is document and command_enabled()
        assert not command.IsActive()
        command.Activated()
        return {
            "publication_state": "published", "successful_files": 2,
            "output_directory": "/reviewed/Core_Export_proof",
            "failure_details": [],
        }

    generate.side_effect = publish
    command.Activated()
    generate.assert_called_once()
    message = f"{title}: wrote 2 files to /reviewed/Core_Export_proof."
    console.PrintMessage.assert_called_once_with(message + "\n")
    console.PrintError.assert_not_called()
    status.showMessage.assert_called_once_with(message, 10000)
    assert command.IsActive()

    generate.reset_mock(side_effect=True)
    console.PrintMessage.reset_mock()
    status.showMessage.reset_mock()
    generate.return_value = None
    command.Activated()
    generate.assert_called_once()
    console.PrintMessage.assert_not_called()
    console.PrintError.assert_not_called()
    status.showMessage.assert_not_called()

    generate.reset_mock()
    generate.return_value = {
        "publication_state": "uncertain",
        "failure_details": ["Preserve the staging and destination for inspection."],
    }
    command.Activated()
    message = f"{title}: publication uncertain."
    status.showMessage.assert_called_once_with(message, 10000)
    console.PrintError.assert_called_once_with(
        message + "\nPreserve the staging and destination for inspection.\n",
    )
    console.PrintMessage.assert_not_called()
    assert command.IsActive()
    generate.reset_mock(return_value=True)
    console.PrintError.reset_mock()
    status.showMessage.reset_mock()


def _check_b8_composition():
    """Exercise live selected-source routing up to the native builder."""
    from validate_b8_selected_source import make_fixture

    fixture = make_fixture()
    source_doc = fixture.document
    output_doc = object()
    selected = fixture.record
    raw_selection = [SimpleNamespace(Object=selected)]
    app = fixture.app
    gui = ModuleType("FreeCADGui")
    gui.Selection = SimpleNamespace(
        getSelectionEx=Mock(return_value=raw_selection),
    )
    gui.getMainWindow = Mock()
    chooser = Mock(return_value="/reviewed/B8")
    qt = ModuleType("PySide6.QtWidgets")
    qt.QFileDialog = SimpleNamespace(getExistingDirectory=chooser)
    native = ModuleType("tracktemplate.adapters.freecad.b8_solid_preview")
    build = native.build_b8_reference_turnout_for_selected_host = Mock()
    enabled = Mock(return_value=True)

    def invoke():
        return freecad_composition.build_selected_b8_turnout(
            source_doc, command_enabled=enabled,
        )

    def reject(message):
        try:
            invoke()
        except (RuntimeError, ValueError) as error:
            assert message in str(error), str(error)
        else:
            raise AssertionError("Invalid B8 source reached the builder.")
        build.assert_not_called()

    with patch.dict(sys.modules, {
        "FreeCAD": app,
        "FreeCADGui": gui,
        "Part": fixture.part,
        "PySide6.QtWidgets": qt,
        "tracktemplate.compatibility": None,
        native.__name__: native,
    }):
        with patch.object(fixture.host, "Shape", None):
            assert freecad_composition.can_build_selected_b8_turnout(source_doc)
        gui.Selection.getSelectionEx.assert_called_once_with("*", 0)
        for entries in ([], raw_selection * 2, [
            SimpleNamespace(Object=SimpleNamespace(Document=object()))
        ]):
            gui.Selection.getSelectionEx.return_value = entries
            assert not freecad_composition.can_build_selected_b8_turnout(
                source_doc,
            )
        gui.Selection.getSelectionEx.return_value = raw_selection

        chooser.return_value = ""
        assert invoke() is None
        chooser.assert_called_once_with(
            gui.getMainWindow.return_value, "Select the B8 inputs folder", "",
        )
        build.assert_not_called()
        chooser.return_value = "/reviewed/B8"

        def change_settings(*_):
            fixture.settings.CurveRadius += 1
            return "/reviewed/B8"

        chooser.side_effect = change_settings
        reject("record, host or its settings changed")

        def switch_document(*_):
            app.ActiveDocument = output_doc
            return "/reviewed/B8"

        chooser.side_effect = switch_document
        reject("active document changed")
        chooser.side_effect = None
        app.ActiveDocument = source_doc
        enabled.side_effect = [True, False]
        reject("selection or Workbench changed")
        enabled.side_effect = None
        replacement = SimpleNamespace(Document=source_doc)
        different = [SimpleNamespace(Object=replacement)]
        gui.Selection.getSelectionEx.side_effect = [raw_selection, different]
        reject("selection or Workbench changed")
        gui.Selection.getSelectionEx.side_effect = None

        def complete(folder, verify_source):
            assert folder == "/reviewed/B8"
            verify_source()
            app.ActiveDocument = output_doc
            verify_source()
            fixture.settings.CurveRadius += 1
            try:
                verify_source()
            except RuntimeError as error:
                assert "record, host or its settings changed" in str(error)
            else:
                raise AssertionError("A late B8 source change passed.")
            return {"chair_count": 98, "document_name": "DetachedB8"}

        build.side_effect = complete
        assert invoke()["document_name"] == "DetachedB8"
        build.assert_called_once()


def _check_b8_create_then_build():
    """Create a real canonical record in the fake host and consume it in Build."""
    from validate_b8_selected_source import make_fixture
    from tracktemplate.adapters.freecad.b8_selected_source import (
        snapshot_b8_source,
    )

    fixture = make_fixture()
    document = fixture.document
    document.Objects.remove(fixture.record)
    original = tuple(document.Objects)
    host_state = vars(fixture.host).copy()
    settings_state = vars(fixture.settings).copy()
    app = fixture.app
    app.GuiUp = True
    app.Version = lambda: ("1", "1", "4")
    qualification = {
        "compatibility_evaluation": {
            "status": "qualified", "matched_profile_id": "offline-test",
        },
        "runtime": {"freecad": {"available": True, "version_info": (1, 1, 4)}},
    }
    selected_host = [SimpleNamespace(Object=fixture.host)]
    gui = ModuleType("FreeCADGui")
    gui.Selection = SimpleNamespace(
        getSelectionEx=Mock(return_value=selected_host),
    )
    gui.getMainWindow = Mock()
    qt = ModuleType("PySide6.QtWidgets")
    choose_folder = Mock(return_value="/reviewed/B8")
    qt.QFileDialog = SimpleNamespace(getExistingDirectory=choose_folder)
    native = ModuleType("tracktemplate.adapters.freecad.b8_solid_preview")
    build = native.build_b8_reference_turnout_for_selected_host = Mock()

    def invoke():
        return freecad_composition.create_selected_b8_turnout(
            qualification, document, command_enabled=lambda: True,
        )

    def reject(message):
        try:
            invoke()
        except (RuntimeError, ValueError) as error:
            assert message in str(error), str(error)
        else:
            raise AssertionError("Invalid B8 creation committed a record.")

    with patch.dict(sys.modules, {
        "FreeCAD": app,
        "FreeCADGui": gui,
        "Part": fixture.part,
        "PySide6.QtWidgets": qt,
        "tracktemplate.compatibility": None,
        native.__name__: native,
    }):
        eligible = freecad_composition.can_create_selected_b8_turnout
        with patch.object(fixture.host, "Shape", None):
            assert eligible(document)
        for selection in ([], selected_host * 2, [SimpleNamespace(
            Object=SimpleNamespace(Document=object()),
        )]):
            gui.Selection.getSelectionEx.return_value = selection
            assert not eligible(document)
        gui.Selection.getSelectionEx.return_value = selected_host
        assert not freecad_composition.can_build_selected_b8_turnout(document)

        # Inject a source change after the transaction opens. The second
        # check must refuse the now-stale record and abort its addition.
        add_object = document.addObject

        def add_and_change_settings(*args):
            record = add_object(*args)
            fixture.settings.CurveRadius += 1
            return record

        with patch.object(
            document, "addObject", side_effect=add_and_change_settings,
        ):
            reject("centreline or its settings changed")
        assert document.commits == 0 and tuple(document.Objects) == original
        assert vars(fixture.settings) == settings_state

        record = invoke()
        assert document.commits == 1
        assert tuple(document.Objects) == (*original, record)
        assert record.ViewObject.Proxy is None
        assert vars(fixture.host) == host_state
        assert vars(fixture.settings) == settings_state
        assert app.ActiveDocument is document
        assert gui.Selection.getSelectionEx("*", 0) is selected_host
        opens = document.opens
        reject("other turnout or crossover records")
        assert document.opens == opens and document.commits == 1
        choose_folder.assert_not_called()
        build.assert_not_called()

        intent = snapshot_b8_source(document, record).intent
        assert intent.host_names == (fixture.host.Name,)
        assert intent.template_set_id == fixture.host.TemplateSetID
        gui.Selection.getSelectionEx.return_value = [
            SimpleNamespace(Object=record),
        ]
        assert not eligible(document)
        assert freecad_composition.can_build_selected_b8_turnout(document)

        def consume(folder, verify_source):
            assert folder == "/reviewed/B8"
            verify_source()
            return {"document_name": "DetachedB8"}

        build.side_effect = consume
        assert freecad_composition.build_selected_b8_turnout(
            document, command_enabled=lambda: True,
        ) == {"document_name": "DetachedB8"}
        build.assert_called_once()
        assert tuple(document.Objects) == (*original, record)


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
        patch.object(
            freecad_composition, "can_build_selected_b8_turnout",
            return_value=False,
        ) as eligible_b8,
        patch.object(
            freecad_composition, "build_selected_b8_turnout",
        ) as build_b8,
        patch.object(
            freecad_composition, "can_create_selected_b8_turnout",
            return_value=False,
        ) as eligible_create_b8,
        patch.object(
            freecad_composition, "create_selected_b8_turnout",
        ) as create_b8,
        patch.object(
            freecad_composition, "can_generate_set001", return_value=False,
        ) as eligible_set001,
        patch.object(
            freecad_composition, "generate_set001_interactively",
        ) as generate_set001,
        patch.object(
            freecad_composition, "can_export_selected_xo001", return_value=False,
        ) as eligible_xo001,
        patch.object(
            freecad_composition, "export_selected_xo001_interactively",
            return_value=None,
        ) as export_xo001,
    ):
        runpy.run_path(str(ENTRY))
        gui.addWorkbench.assert_called_once()
        workbench, = gui.addWorkbench.call_args.args
        assert workbench.ToolTip == (
            "Create and edit model railway track templates."
        )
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
        create_b8_command = commands[CREATE_B8_COMMAND]
        b8_command = commands[BUILD_B8_COMMAND]
        generate_command = commands[GENERATE_SET001_COMMAND]
        selected_export = commands[EXPORT_XO001_COMMAND]
        assert command.GetResources()["MenuText"] == "Edit Transition"
        assert create_command.GetResources()["MenuText"] == "Create Transition"
        assert (
            validate_command.GetResources()["MenuText"]
            == "Validate Transition"
        )
        assert b8_command.GetResources()["MenuText"] == (
            "Build B8 Reference Turnout"
        )
        assert create_b8_command.GetResources()["MenuText"] == "Create B8 Turnout"
        assert generate_command.GetResources()["MenuText"] == "Core Generate SET-001"
        assert selected_export.GetResources()["MenuText"] == "Selected Export XO-001"
        assert native.menus == [MENU]
        assert native.visible_menus == native.menus
        assert native.reload_count == 1
        assert workbench.GetClassName() == "Gui::PythonWorkbench"
        assert workbench.qualification is qualification
        assert app.ActiveDocument is None
        assert not command.IsActive()
        assert not create_command.IsActive()
        assert not validate_command.IsActive()
        assert not b8_command.IsActive()
        assert not create_b8_command.IsActive()
        assert not generate_command.IsActive()
        assert not selected_export.IsActive()
        eligible_xo001.assert_not_called()
        eligible_set001.assert_not_called()
        eligible_create_b8.assert_not_called()
        eligible_b8.assert_not_called()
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

        assert not b8_command.IsActive()
        b8_command.Activated()
        build_b8.assert_not_called()
        eligible_b8.return_value = True
        assert b8_command.IsActive()
        eligible_b8.assert_called_with(document)
        _check_b8_reporting(
            b8_command, build_b8, document, app.Console, status_bar,
        )
        assert not create_b8_command.IsActive()
        create_b8_command.Activated()
        create_b8.assert_not_called()
        eligible_create_b8.return_value = True
        assert create_b8_command.IsActive()
        eligible_create_b8.assert_called_with(document)
        _check_b8_creation_reporting(
            create_b8_command, create_b8, qualification, document,
            app.Console, status_bar,
        )
        assert not generate_command.IsActive()
        generate_command.Activated()
        generate_set001.assert_not_called()
        eligible_set001.return_value = True
        assert generate_command.IsActive()
        eligible_set001.assert_called_with(document)
        _check_core_generate_reporting(
            generate_command, generate_set001, qualification, document,
            app.Console, status_bar,
        )
        selected_export.Activated()
        export_xo001.assert_not_called()
        eligible_xo001.return_value = True

        def export_selected(target, *, command_enabled):
            assert target is document and command_enabled()
            assert not selected_export.IsActive()
            selected_export.Activated()
            return None

        export_xo001.side_effect = export_selected
        assert selected_export.IsActive()
        selected_export.Activated()
        export_xo001.assert_called_once()
        export_xo001.reset_mock(side_effect=True)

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
        assert not b8_command.IsActive()
        assert not create_b8_command.IsActive()
        assert not generate_command.IsActive()
        assert not selected_export.IsActive()
        create_command.Activated()
        create.assert_not_called()
        validate_command.Activated()
        validation.assert_not_called()
        b8_command.Activated()
        build_b8.assert_not_called()
        create_b8_command.Activated()
        create_b8.assert_not_called()
        generate_command.Activated()
        generate_set001.assert_not_called()
        selected_export.Activated()
        export_xo001.assert_not_called()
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
            validation, build_b8, create_b8, generate_set001, export_xo001,
        )

    _check_b8_composition()
    _check_b8_create_then_build()
    print("Development Workbench command boundary checks passed")


if __name__ == "__main__":
    validate()
