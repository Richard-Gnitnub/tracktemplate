"""Collect the canonical inputs for one transition record."""

from uuid import uuid4

from tracktemplate.application.transition_state import (
    TransitionState,
    analyse_transition_state,
)
from tracktemplate.domain.transition import TransitionIntent


class _TransitionCreationDialog:
    """Collect and analyse intent without writing to a document."""

    def __init__(self, qt_widgets, parent=None):
        self.state = None
        self.dialog = qt_widgets.QDialog(parent)
        self.dialog.setWindowTitle("Create Transition")
        form = qt_widgets.QFormLayout(self.dialog)
        frame = qt_widgets.QLabel("Use the local left-turn model frame.")
        frame.setWordWrap(True)
        form.addRow(frame)

        self.track_name = qt_widgets.QLineEdit()
        self.end = qt_widgets.QComboBox()
        self.end.addItems(("Entry", "Exit"))
        self.end.setCurrentIndex(-1)
        self.circle_centre_y = qt_widgets.QLineEdit()
        self.radius = qt_widgets.QLineEdit()
        self.signed_offset = qt_widgets.QLineEdit()
        self.total_angle = qt_widgets.QLineEdit()
        form.addRow("Track name", self.track_name)
        form.addRow("Transition end", self.end)
        form.addRow("Circle centre Y (mm)", self.circle_centre_y)
        form.addRow("Radius (mm)", self.radius)
        form.addRow("Target signed offset (mm)", self.signed_offset)
        form.addRow("Total turn angle (rad)", self.total_angle)

        self.status = qt_widgets.QLabel("")
        self.status.setWordWrap(True)
        form.addRow(self.status)
        standard = qt_widgets.QDialogButtonBox.StandardButton
        buttons = qt_widgets.QDialogButtonBox(standard.Ok | standard.Cancel)
        buttons.button(standard.Ok).setText("Create")
        buttons.accepted.connect(self._on_create)
        buttons.rejected.connect(self.dialog.reject)
        form.addRow(buttons)

    def _on_create(self):
        self.state = None
        track_name = self.track_name.text().strip()
        end_name = self.end.currentText()
        if not track_name or end_name not in ("Entry", "Exit"):
            self.status.setText("Enter a track name and select Entry or Exit.")
            return

        try:
            circle_centre_y_mm = float(self.circle_centre_y.text())
            radius_mm = float(self.radius.text())
            target_signed_offset_mm = float(self.signed_offset.text())
            total_angle_rad = float(self.total_angle.text())
        except ValueError:
            self.status.setText("Enter a number in each measurement field.")
            return

        try:
            intent = TransitionIntent(
                transition_id="Transition-" + uuid4().hex,
                circle_centre_y_mm=circle_centre_y_mm,
                radius_mm=radius_mm,
                target_signed_offset_mm=target_signed_offset_mm,
                total_angle_rad=total_angle_rad,
                track_name=track_name,
                end_name=end_name,
            )
            self.state = analyse_transition_state(TransitionState(intent))
        except ValueError as error:
            self.status.setText(str(error))
            return
        self.dialog.accept()


def prompt_transition_state(qt_widgets, parent=None):
    """Return analysed transition state on Create, or None on Cancel."""
    creation = _TransitionCreationDialog(qt_widgets, parent)
    try:
        if creation.dialog.exec() == qt_widgets.QDialog.DialogCode.Accepted:
            return creation.state
        return None
    finally:
        creation.dialog.deleteLater()
