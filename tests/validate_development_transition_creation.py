"""Verify Create Transition with the accepted analytical inputs offline."""

from dataclasses import replace
from pathlib import Path
import sys
from types import ModuleType, SimpleNamespace
from unittest.mock import Mock, patch


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools.phase5_transition_representative_workload import (  # noqa: E402
    ENTRY_TRANSITION_LENGTH_MM,
    EXIT_TRANSITION_LENGTH_MM,
    state_for_end,
)
from tracktemplate import freecad_composition  # noqa: E402
from tracktemplate.ui import transition_creation  # noqa: E402


def _qt_widgets():
    widgets = Mock()
    widgets.QLineEdit.side_effect = [Mock() for _ in range(5)]
    widgets.QDialog.DialogCode.Accepted = 1
    widgets.QDialogButtonBox.StandardButton = SimpleNamespace(Ok=1, Cancel=2)
    return widgets


def _fill_form(form, intent):
    form.track_name.text.return_value = intent.track_name
    form.end.currentText.return_value = intent.end_name
    for field, value in (
        (form.circle_centre_y, intent.circle_centre_y_mm),
        (form.radius, intent.radius_mm),
        (form.signed_offset, intent.target_signed_offset_mm),
        (form.total_angle, intent.total_angle_rad),
    ):
        field.text.return_value = str(value)


def _validate_form():
    expected_entry = state_for_end("Entry", ENTRY_TRANSITION_LENGTH_MM)
    expected_exit = state_for_end("Exit", EXIT_TRANSITION_LENGTH_MM)
    identities = set()
    for expected in (expected_entry, expected_exit):
        form = transition_creation._TransitionCreationDialog(
            _qt_widgets(), None,
        )
        _fill_form(form, expected.intent)
        form._on_create()
        form.dialog.accept.assert_called_once_with()
        identity = form.state.intent.transition_id
        assert identity and identity != expected.intent.transition_id
        identities.add(identity)
        assert form.state == replace(
            expected,
            intent=replace(expected.intent, transition_id=identity),
        )
    assert len(identities) == 2

    for field, invalid_text in (
        ("track_name", ""),
        ("end", ""),
        ("circle_centre_y", "invalid"),
        ("radius", "-1"),
        ("signed_offset", "1000000"),
        ("total_angle", "nan"),
    ):
        form = transition_creation._TransitionCreationDialog(
            _qt_widgets(), None,
        )
        _fill_form(form, expected_entry.intent)
        widget = getattr(form, field)
        if field == "end":
            widget.currentText.return_value = invalid_text
        else:
            widget.text.return_value = invalid_text
        form._on_create()
        assert form.state is None
        form.dialog.accept.assert_not_called()
        assert form.status.setText.call_args.args[0]

    widgets = _qt_widgets()
    widgets.QDialog.return_value.exec.return_value = 0
    assert transition_creation.prompt_transition_state(widgets) is None
    widgets.QDialog.return_value.deleteLater.assert_called_once_with()


def _require_runtime_error(call):
    try:
        call()
    except RuntimeError:
        return
    raise AssertionError("Expected creation to stop before the write")


def _validate_creation():
    document = object()
    qualification = object()
    enabled = Mock(return_value=True)
    state = state_for_end("Entry", ENTRY_TRANSITION_LENGTH_MM)
    app = ModuleType("FreeCAD")
    app.ActiveDocument = document
    gui = ModuleType("FreeCADGui")
    gui.getMainWindow = Mock()
    qt = ModuleType("PySide6")
    qt.QtWidgets = _qt_widgets()
    adapter = ModuleType("tracktemplate.adapters.freecad.transition_state")
    adapter.FreeCADTransitionStore = Mock()
    store = adapter.FreeCADTransitionStore.return_value

    def create():
        return freecad_composition.create_transition_interactively(
            qualification, document, command_enabled=enabled,
        )

    with (
        patch.dict(sys.modules, {
            "FreeCAD": app,
            "FreeCADGui": gui,
            "PySide6": qt,
            adapter.__name__: adapter,
        }),
        patch.object(
            transition_creation, "prompt_transition_state",
        ) as prompt,
    ):
        for active, command_enabled in ((object(), True), (document, False)):
            app.ActiveDocument = active
            enabled.return_value = command_enabled
            _require_runtime_error(create)
        prompt.assert_not_called()
        adapter.FreeCADTransitionStore.assert_not_called()

        app.ActiveDocument = document
        enabled.return_value = True
        prompt.return_value = None
        assert create() is None
        adapter.FreeCADTransitionStore.assert_not_called()

        def switch_document(*_args):
            app.ActiveDocument = object()
            return state

        prompt.side_effect = switch_document
        _require_runtime_error(create)
        adapter.FreeCADTransitionStore.assert_not_called()

        def deactivate_workbench(*_args):
            enabled.return_value = False
            return state

        app.ActiveDocument = document
        prompt.side_effect = deactivate_workbench
        _require_runtime_error(create)
        adapter.FreeCADTransitionStore.assert_not_called()

        enabled.return_value = True
        prompt.reset_mock(side_effect=True)
        prompt.return_value = state
        assert create() is store.create.return_value
        prompt.assert_called_once_with(
            qt.QtWidgets, gui.getMainWindow.return_value,
        )
        adapter.FreeCADTransitionStore.assert_called_once_with(qualification)
        store.create.assert_called_once_with(document, state)

        store.create.reset_mock()
        failure = RuntimeError("write failed")
        store.create.side_effect = failure
        try:
            create()
        except RuntimeError as error:
            assert error is failure
        else:
            raise AssertionError("Expected the store failure to propagate")
        store.create.assert_called_once_with(document, state)
        assert not any(
            name.startswith(("_tracktemplate_b15", "tracktemplate.compatibility"))
            for name in sys.modules
        )


if __name__ == "__main__":
    _validate_form()
    _validate_creation()
    print("Development transition creation boundary checks passed")
