"""Confirm the selected XO-001 paths and report their publication result."""


def confirm_xo001_export(qt, parent, plan):
    """Show the proposed files before the caller opens a staging directory."""
    from PySide6.QtCore import Qt

    paths = [task["path"] for task in plan["tasks"]]
    if plan["manifest_path"]:
        paths.append(plan["manifest_path"])
    skipped = [item["record"]["source_label"] for item in plan["skipped"]]
    box = qt.QMessageBox(parent)
    box.setWindowTitle("Selected Export XO-001")
    box.setTextFormat(Qt.TextFormat.PlainText)
    box.setText("Export the selected XO-001 files?")
    box.setInformativeText(
        "\n".join(paths) + "\n\nSkipped for this format: " + ", ".join(skipped)
        + "\nThese files go in a new folder. Previous outputs stay available."
        + "\nXO-001 chair assignment and fit checks are outstanding."
    )
    standard = qt.QMessageBox.StandardButton
    box.setStandardButtons(standard.Yes | standard.Cancel)
    box.setDefaultButton(standard.Cancel)
    try:
        return box.exec() == standard.Yes
    finally:
        box.deleteLater()


def show_xo001_export_result(qt, parent, result):
    """Offer the published folder only after the whole set is available."""
    from PySide6.QtCore import Qt, QUrl
    from PySide6.QtGui import QDesktopServices

    box = qt.QMessageBox(parent)
    box.setWindowTitle("Selected Export XO-001")
    box.setTextFormat(Qt.TextFormat.PlainText)
    box.setStandardButtons(qt.QMessageBox.StandardButton.Close)
    open_folder = None
    if result["publication_state"] == "published":
        folder = result["output_directory"]
        box.setText(f"Export complete. Files: {result['successful_files']}")
        box.setInformativeText(folder)
        open_folder = box.addButton("Open output folder", qt.QMessageBox.ButtonRole.ActionRole)
    else:
        box.setText(f"Export publication: {result['publication_state']}.")
    if result["failure_details"]:
        box.setDetailedText("\n".join(result["failure_details"]))
    try:
        box.exec()
        if open_folder is not None and box.clickedButton() is open_folder:
            if not QDesktopServices.openUrl(QUrl.fromLocalFile(folder)):
                raise RuntimeError("Could not open the completed export folder.")
    finally:
        box.deleteLater()
