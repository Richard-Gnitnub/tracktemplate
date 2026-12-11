"""Collect one export format and an optional CSV inventory."""


def prompt_export_format(qt, parent, formats, available, *, title, note):
    """Keep other formats disabled until the selected checkbox is cleared."""
    dialog = qt.QDialog(parent)
    dialog.setWindowTitle(title)
    layout = qt.QVBoxLayout(dialog)
    layout.addWidget(qt.QLabel("Choose one format"))
    boxes = {fmt: qt.QCheckBox(fmt.upper()) for fmt in formats}
    for box in boxes.values():
        layout.addWidget(box)
    csv = qt.QCheckBox("Include CSV inventory")
    layout.addWidget(csv)
    layout.addWidget(qt.QLabel(note))
    standard = qt.QDialogButtonBox.StandardButton
    buttons = qt.QDialogButtonBox(standard.Ok | standard.Cancel)
    proceed = buttons.button(standard.Ok)
    proceed.setText("Choose output folder")
    layout.addWidget(buttons)

    def selected():
        return [fmt for fmt, box in boxes.items() if box.isChecked()]

    def refresh():
        chosen = selected()
        for fmt, box in boxes.items():
            box.setEnabled(fmt in available and (not chosen or fmt in chosen))
        proceed.setEnabled(len(chosen) == 1 and chosen[0] in available)

    for box in boxes.values():
        box.toggled.connect(refresh)
    buttons.accepted.connect(dialog.accept)
    buttons.rejected.connect(dialog.reject)
    refresh()
    try:
        if dialog.exec() != qt.QDialog.DialogCode.Accepted:
            return None
        chosen = selected()
        if len(chosen) != 1 or chosen[0] not in available:
            raise ValueError("Choose exactly one available export format.")
        return chosen[0], csv.isChecked()
    finally:
        dialog.deleteLater()
