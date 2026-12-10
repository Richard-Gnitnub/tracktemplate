"""Exercise the native Create proof's input driver without starting FreeCAD."""

from pathlib import Path
import sys
from types import SimpleNamespace
from unittest.mock import Mock, call, patch


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

import freecad_gui_validate_development_transition_editor as driver  # noqa: E402
from tools.phase5_transition_representative_workload import (  # noqa: E402
    EXIT_TRANSITION_LENGTH_MM,
    state_for_end,
)


class _Field:
    isVisible = None
    isEnabled = None


class _LineEdit(_Field):
    setText = None


class _ComboBox(_Field):
    findText = None
    setCurrentIndex = None


class _Label:
    text = None


class _Dialog:
    DialogCode = SimpleNamespace(Accepted=1, Rejected=0)


class _FormLayout:
    ItemRole = SimpleNamespace(LabelRole=0, FieldRole=1)


class _ButtonBox:
    StandardButton = SimpleNamespace(Ok=1, Cancel=2)


_QT_WIDGETS = SimpleNamespace(
    QLabel=_Label,
    QLineEdit=_LineEdit,
    QComboBox=_ComboBox,
    QDialog=_Dialog,
    QFormLayout=_FormLayout,
    QDialogButtonBox=_ButtonBox,
)


def _make_dialog():
    labels = (
        "Track name",
        "Transition end",
        "Circle centre Y (mm)",
        "Radius (mm)",
        "Target signed offset (mm)",
        "Total turn angle (rad)",
    )
    fields = {
        label: Mock(spec=_ComboBox if label == "Transition end" else _LineEdit)
        for label in labels
    }
    for field in fields.values():
        field.isVisible.return_value = True
        field.isEnabled.return_value = True
    end_selector = fields["Transition end"]
    end_selector.findText.side_effect = ("Entry", "Exit").index
    rows = (None, *labels, None, None)

    def label_at(row, role):
        label = rows[row]
        if label is None:
            return None
        if role == _FormLayout.ItemRole.LabelRole:
            widget = Mock(spec=_Label)
            widget.text.return_value = label
        else:
            widget = fields[label]
        return Mock(widget=Mock(return_value=widget))

    form = Mock()
    form.__class__ = _FormLayout
    form.rowCount.return_value = len(rows)
    form.itemAt.side_effect = label_at

    create = Mock()
    create.text.return_value = "Create"
    create.isEnabled.return_value = True
    create.isVisible.return_value = True
    buttons = Mock(button=Mock(return_value=create))
    dialog = Mock()
    dialog.windowTitle.return_value = "Create Transition"
    dialog.isVisible.return_value = True
    dialog.isModal.return_value = True
    dialog.result.return_value = _Dialog.DialogCode.Rejected
    dialog.layout.return_value = form

    def find_children(widget_type):
        return {
            _FormLayout: [form],
            _ButtonBox: [buttons],
            _LineEdit: [
                field for label, field in fields.items()
                if label != "Transition end"
            ],
            _ComboBox: [end_selector],
        }[widget_type]

    def close(result):
        dialog.result.return_value = result
        dialog.isVisible.return_value = False

    dialog.findChildren.side_effect = find_children
    dialog.reject.side_effect = lambda: close(_Dialog.DialogCode.Rejected)
    create.click.side_effect = lambda: close(_Dialog.DialogCode.Accepted)
    return dialog, fields, form, create


def _timer_harness():
    timer = Mock()
    qt_core = SimpleNamespace(QTimer=Mock(return_value=timer))
    window = Mock(findChildren=Mock(return_value=[]))
    action = Mock()

    def deliver():
        callback, = timer.timeout.connect.call_args.args
        callback()

    return timer, qt_core, window, action, deliver


def _expect_driver_failure(submit, diagnostic, cause=None):
    try:
        submit()
    except RuntimeError as error:
        assert str(error) == diagnostic, str(error)
        if cause is not None:
            assert error.__cause__ is not None
            assert str(error.__cause__) == cause, str(error.__cause__)
        return
    raise AssertionError("The Create driver accepted a failed modal workflow")


def _validate_create_click(intent):
    timer, qt_core, window, action, deliver = _timer_harness()
    dialog, fields, _form, create = _make_dialog()

    def trigger():
        assert timer.start.call_args_list == [call(0)]
        deliver()
        assert timer.start.call_args_list == [call(0), call(25)]
        window.findChildren.return_value = [dialog]
        deliver()

    action.trigger.side_effect = trigger
    driver._submit_create_dialog(action, window, qt_core, _QT_WIDGETS, intent)
    action.trigger.assert_called_once_with()
    timer.setSingleShot.assert_called_once_with(True)
    timer.stop.assert_called_once_with()
    fields["Track name"].setText.assert_called_once_with(intent.track_name)
    fields["Transition end"].findText.assert_called_once_with(intent.end_name)
    fields["Transition end"].setCurrentIndex.assert_called_once_with(1)
    for label, value in (
        ("Circle centre Y (mm)", intent.circle_centre_y_mm),
        ("Radius (mm)", intent.radius_mm),
        ("Target signed offset (mm)", intent.target_signed_offset_mm),
        ("Total turn angle (rad)", intent.total_angle_rad),
    ):
        fields[label].setText.assert_called_once_with(str(value))
    create.click.assert_called_once_with()
    dialog.accept.assert_not_called()
    dialog.reject.assert_not_called()


def _validate_create_failures(intent):
    for problem, cause in (
        ("form", "Create Transition form fields differ from the reviewed input"),
        ("button", "The Create Transition button is unavailable"),
        ("rejected", "The Create button did not accept the input"),
        ("ambiguous", "Expected one visible Create Transition dialog"),
    ):
        timer, qt_core, window, action, deliver = _timer_harness()
        dialog, _fields, form, create = _make_dialog()
        dialogs = [dialog]
        if problem == "form":
            form.rowCount.return_value -= 3
        elif problem == "button":
            create.isEnabled.return_value = False
        elif problem == "rejected":
            create.click.side_effect = None
        else:
            other, _fields, _form, other_create = _make_dialog()
            dialogs.append(other)

        def trigger():
            window.findChildren.return_value = dialogs
            deliver()

        action.trigger.side_effect = trigger
        _expect_driver_failure(
            lambda: driver._submit_create_dialog(
                action, window, qt_core, _QT_WIDGETS, intent,
            ),
            "Create Transition input failed",
            cause,
        )
        timer.stop.assert_called_once_with()
        for observed in dialogs:
            observed.reject.assert_called_once_with()
            observed.accept.assert_not_called()
        if problem == "rejected":
            create.click.assert_called_once_with()
        else:
            create.click.assert_not_called()
        if problem == "ambiguous":
            other_create.click.assert_not_called()


def _validate_missing_dialog(intent):
    timer, qt_core, window, action, deliver = _timer_harness()
    with patch.object(driver, "monotonic", return_value=1.0) as clock:
        def trigger():
            clock.return_value = 100.0
            deliver()

        action.trigger.side_effect = trigger
        _expect_driver_failure(
            lambda: driver._submit_create_dialog(
                action, window, qt_core, _QT_WIDGETS, intent,
            ),
            "Create Transition input failed",
            "Expected one visible Create Transition dialog",
        )
    assert timer.start.call_args_list == [call(0)]
    timer.stop.assert_called_once_with()

    timer, qt_core, window, action, deliver = _timer_harness()
    _expect_driver_failure(
        lambda: driver._submit_create_dialog(
            action, window, qt_core, _QT_WIDGETS, intent,
        ),
        "Create Transition returned before dialog acceptance",
    )
    timer.start.assert_called_once_with(0)
    timer.stop.assert_called_once_with()
    dialog, fields, _form, create = _make_dialog()
    window.findChildren.return_value = [dialog]
    deliver()
    create.click.assert_not_called()
    dialog.reject.assert_not_called()
    fields["Track name"].setText.assert_not_called()

    timer, qt_core, window, action, _deliver = _timer_harness()
    dialog, _fields, _form, create = _make_dialog()
    window.findChildren.return_value = [dialog]
    _expect_driver_failure(
        lambda: driver._submit_create_dialog(
            action, window, qt_core, _QT_WIDGETS, intent,
        ),
        "A Create Transition dialog is open",
    )
    action.trigger.assert_not_called()
    timer.start.assert_not_called()
    create.click.assert_not_called()
    dialog.reject.assert_not_called()


def _validate_entry_points():
    args = (object(), "a" * 40, "b" * 64, "qualified-profile", object())
    with patch.object(driver, "_start") as start:
        driver.start(*args)
        driver.start_creation(*args)
    assert start.call_args_list == [
        call(*args, create_transition=False),
        call(*args, create_transition=True),
    ]
    assert driver.SENTINEL == "TRACKTEMPLATE_DEVELOPMENT_TRANSITION_EDITOR_PASSED"
    assert driver.CREATION_SENTINEL == (
        "TRACKTEMPLATE_DEVELOPMENT_TRANSITION_CREATION_PASSED"
    )


if __name__ == "__main__":
    intent = state_for_end("Exit", EXIT_TRANSITION_LENGTH_MM).intent
    _validate_create_click(intent)
    _validate_create_failures(intent)
    _validate_missing_dialog(intent)
    _validate_entry_points()
    print("Development GUI creation driver checks passed")
