"""Prove the one-format Workbench dialog controls in standalone Python."""

from pathlib import Path
import sys
from types import SimpleNamespace
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tracktemplate.ui.set001_export import prompt_set001_export


def validate():
    boxes = {}
    proceed = Mock()
    proceed.setEnabled.side_effect = lambda state: setattr(proceed, "enabled", state)

    def checkbox(label):
        box = Mock(enabled=False, checked=False)
        boxes[label] = box
        box.setEnabled.side_effect = lambda state: setattr(box, "enabled", state)
        box.isChecked.side_effect = lambda: box.checked
        return box

    def toggle(label):
        box = boxes[label]
        assert box.enabled
        box.checked = not box.checked
        callback, = box.toggled.connect.call_args.args
        callback()

    dialog = Mock()
    dialog.DialogCode.Accepted = 1
    buttons = Mock()
    buttons.button.return_value = proceed
    box_factory = Mock(return_value=buttons)
    box_factory.StandardButton = SimpleNamespace(Ok=1, Cancel=2)
    dialog_factory = Mock(return_value=dialog)
    dialog_factory.DialogCode = dialog.DialogCode
    widgets = SimpleNamespace(QDialog=dialog_factory, QVBoxLayout=Mock(),
                              QLabel=Mock(), QCheckBox=checkbox,
                              QDialogButtonBox=box_factory)

    def exercise():
        assert not proceed.enabled
        assert boxes["DXF"].enabled and boxes["SVG"].enabled
        assert not boxes["STL"].enabled and not boxes["STEP"].enabled
        toggle("DXF")
        assert proceed.enabled and boxes["DXF"].enabled and not boxes["SVG"].enabled
        toggle("DXF")
        assert boxes["SVG"].enabled and not proceed.enabled
        toggle("SVG")
        assert proceed.enabled and not boxes["DXF"].enabled
        boxes["Include CSV inventory"].checked = True
        return dialog.DialogCode.Accepted

    dialog.exec.side_effect = exercise
    formats = ("dxf", "svg", "stl", "step")
    assert prompt_set001_export(widgets, None, formats, ("dxf", "svg")) == ("svg", True)
    dialog.deleteLater.assert_called_once_with()
    dialog.reset_mock()
    dialog.exec.side_effect = None
    dialog.exec.return_value = 0
    assert prompt_set001_export(widgets, None, formats, ("dxf",)) is None
    dialog.deleteLater.assert_called_once_with()
    print("SET-001 format dialog standalone validation passed")


if __name__ == "__main__":
    validate()
