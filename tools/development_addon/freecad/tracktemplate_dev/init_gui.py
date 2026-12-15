"""Register the internal TrackTemplate development Workbench."""

from importlib.util import find_spec
from pathlib import Path

import FreeCADGui


_CREATE_TRANSITION_COMMAND = "TrackTemplate_CreateTransition"
_EDIT_TRANSITION_COMMAND = "TrackTemplate_EditTransition"
_VALIDATE_TRANSITION_COMMAND = "TrackTemplate_ValidateTransition"
_CREATE_B8_COMMAND = "TrackTemplate_CreateB8Turnout"
_BUILD_B8_REFERENCE_COMMAND = "TrackTemplate_BuildB8ReferenceTurnout"
_GENERATE_SET001_COMMAND = "TrackTemplate_CoreGenerateSet001"
_EXPORT_XO001_COMMAND = "TrackTemplate_SelectedExportXo001"


def _require_installed_module(name, expected):
    spec = find_spec(name)
    origin = spec.origin if spec else None
    if origin is None or Path(origin).resolve() != expected:
        raise RuntimeError(
            f"TrackTemplate resolved {name} to {origin!r}."
            f" Expected {expected}."
        )


class _EditTransitionCommand:
    """Open one transient editor for the active transition document."""

    def __init__(self, app, qualification):
        self._app = app
        self._qualification = qualification
        self._lifecycle = None
        self._document_name = None
        self.enabled = False

    def GetResources(self):
        """Label the explicit edit action in the Workbench menu."""
        return {
            "MenuText": "Edit Transition",
            "ToolTip": "Edit an Entry or Exit transition in the active document.",
            "CmdType": "AlterDoc",
        }

    def IsActive(self):
        """Require this Workbench and an active document."""
        return self.enabled and self._app.ActiveDocument is not None

    def Activated(self):
        """Show the existing editor or attach it on first use."""
        if not self.IsActive():
            return
        from PySide6.QtCore import Qt

        from tracktemplate.freecad_composition import activate_transition_editing

        document = self._app.ActiveDocument
        document_name = str(document.Name)
        try:
            if (
                self._lifecycle is not None
                and self._lifecycle.active
                and self._document_name == document_name
            ):
                self._lifecycle.show_editor()
                return
            self._deactivate()
            self._document_name = document_name
            self._lifecycle = activate_transition_editing(
                self._qualification, document, follow_gui=True
            )
            editor = self._lifecycle.show_editor()
            editor.dialog.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
            editor.dialog.finished.connect(self._dialog_finished)
        except (RuntimeError, TypeError, ValueError) as error:
            self._report(error)
            if self._lifecycle is None:
                self._lifecycle = getattr(error, "recovery_lifecycle", None)
            elif self._lifecycle.active:
                self.retire()

    def _dialog_finished(self, _result):
        if self._lifecycle is not None and self._lifecycle.active:
            self.retire()

    def _deactivate(self):
        if self._lifecycle is not None:
            self._lifecycle.deactivate()
            self._lifecycle = None
            self._document_name = None

    def retire(self):
        """Release the editor or retain its recovery state on failure."""
        try:
            self._deactivate()
        except RuntimeError as error:
            self._report(error)

    def _report(self, error):
        message = f"TrackTemplate Edit Transition: {error}"
        self._app.Console.PrintError(message + "\n")
        FreeCADGui.getMainWindow().statusBar().showMessage(message, 10000)


class _CreateTransitionCommand:
    """Create one canonical transition in the active document."""

    def __init__(self, app, qualification):
        self._app = app
        self._qualification = qualification
        self._prompt_open = False
        self.enabled = False

    def GetResources(self):
        """Label the creation action in the Workbench menu."""
        return {
            "MenuText": "Create Transition",
            "ToolTip": "Create one Entry or Exit transition in the active document.",
            "CmdType": "AlterDoc",
        }

    def IsActive(self):
        """Require this Workbench, a document and no open creation dialog."""
        return (
            self.enabled
            and not self._prompt_open
            and self._app.ActiveDocument is not None
        )

    def Activated(self):
        """Collect input and create one record if the scope stays active."""
        if not self.IsActive():
            return
        from tracktemplate.freecad_composition import (
            create_transition_interactively,
        )

        document = self._app.ActiveDocument
        self._prompt_open = True
        try:
            create_transition_interactively(
                self._qualification,
                document,
                command_enabled=lambda: self.enabled,
            )
        except (RuntimeError, TypeError, ValueError) as error:
            message = f"TrackTemplate Create Transition: {error}"
            self._app.Console.PrintError(message + "\n")
            FreeCADGui.getMainWindow().statusBar().showMessage(message, 10000)
        finally:
            self._prompt_open = False


class _ValidateTransitionCommand:
    """Check the exact centreline of one selected canonical transition."""

    def __init__(self, app):
        self._app = app
        self._validating = False
        self.enabled = False

    def GetResources(self):
        """Label the validation action in the Workbench menu."""
        return {
            "MenuText": "Validate Transition",
            "ToolTip": "Check the centreline of one selected Entry or Exit.",
        }

    def IsActive(self):
        """Enable the action for one eligible selected transition."""
        if not self.enabled or self._validating:
            return False
        document = self._app.ActiveDocument
        if document is None:
            return False
        from tracktemplate.freecad_composition import (
            can_validate_selected_transition,
        )

        return can_validate_selected_transition(document)

    def Activated(self):
        """Report the existing exact validation result or diagnostic."""
        if not self.IsActive():
            return
        document = self._app.ActiveDocument
        self._validating = True
        try:
            from tracktemplate.freecad_composition import (
                validate_selected_transition,
            )

            receipt = validate_selected_transition(document)
            message = (
                "TrackTemplate Validate Transition: PASS. "
                f"Centreline length {receipt.polyline_length_mm:.3f} mm."
            )
        except (ImportError, RuntimeError, TypeError, ValueError) as error:
            message = f"TrackTemplate Validate Transition: {error}"
            self._app.Console.PrintError(message + "\n")
        else:
            self._app.Console.PrintMessage(message + "\n")
        finally:
            self._validating = False
        FreeCADGui.getMainWindow().statusBar().showMessage(message, 10000)


class _CreateB8TurnoutCommand:
    """Create the reviewed Normal B8 record on a selected centreline."""

    def __init__(self, app, qualification):
        self._app = app
        self._qualification = qualification
        self._creating = False
        self.enabled = False

    def GetResources(self):
        """Label the bounded creation command in the Workbench menu."""
        return {
            "MenuText": "Create B8 Turnout",
            "ToolTip": (
                "Create a left-hand facing Normal B8 at 1500 mm "
                "on the selected straight centreline."
            ),
            "CmdType": "AlterDoc",
        }

    def IsActive(self):
        """Enable only for a selected centreline in this Workbench."""
        document = self._app.ActiveDocument
        if not self.enabled or self._creating or document is None:
            return False
        from tracktemplate.freecad_composition import (
            can_create_selected_b8_turnout,
        )

        return can_create_selected_b8_turnout(document)

    def Activated(self):
        """Create one record and report the result."""
        if not self.IsActive():
            return
        from tracktemplate.freecad_composition import create_selected_b8_turnout

        self._creating = True
        try:
            record = create_selected_b8_turnout(
                self._qualification,
                self._app.ActiveDocument,
                command_enabled=lambda: self.enabled,
            )
        except (
            AttributeError, ImportError, RuntimeError, TypeError, ValueError,
        ) as error:
            message = f"TrackTemplate Create B8 Turnout: {error}"
            self._app.Console.PrintError(message + "\n")
        else:
            message = (
                f"TrackTemplate Create B8 Turnout: created {record.Label}. "
                "Select it in the tree to build the reference model."
            )
            self._app.Console.PrintMessage(message + "\n")
        finally:
            self._creating = False
        FreeCADGui.getMainWindow().statusBar().showMessage(message, 10000)


class _BuildB8ReferenceTurnoutCommand:
    """Build the reviewed detached model from a selected Normal B8."""

    def __init__(self, app):
        self._app = app
        self._building = False
        self.enabled = False

    def GetResources(self):
        """Label the selected reference build in the Workbench menu."""
        return {
            "MenuText": "Build B8 Reference Turnout",
            "ToolTip": (
                "Build a separate reference model for the selected Normal B8."
            ),
        }

    def IsActive(self):
        """Require an eligible selection and no build in progress."""
        document = self._app.ActiveDocument
        if not self.enabled or self._building or document is None:
            return False
        from tracktemplate.freecad_composition import (
            can_build_selected_b8_turnout,
        )

        return can_build_selected_b8_turnout(document)

    def Activated(self):
        """Run one explicit reference build or report the failure."""
        if not self.IsActive():
            return
        from tracktemplate.freecad_composition import (
            build_selected_b8_turnout,
        )

        self._building = True
        try:
            result = build_selected_b8_turnout(
                self._app.ActiveDocument, command_enabled=lambda: self.enabled,
            )
            if result is None:
                return
            message = (
                "TrackTemplate Build B8 Reference Turnout: "
                f"built {result['chair_count']} chairs in a separate document."
            )
        except (
            ImportError, OSError, RuntimeError, TypeError, ValueError
        ) as error:
            message = f"TrackTemplate Build B8 Reference Turnout: {error}"
            details = "\n".join((message, *getattr(error, "__notes__", ())))
            self._app.Console.PrintError(details + "\n")
        else:
            self._app.Console.PrintMessage(message + "\n")
        finally:
            self._building = False
        FreeCADGui.getMainWindow().statusBar().showMessage(message, 10000)


class _CoreGenerateSet001Command:
    """Export one format from the active prepared SET-001 document."""

    def __init__(self, app, qualification):
        self._app = app
        self._qualification = qualification
        self._exporting = False
        self.enabled = False

    def GetResources(self):
        return {
            "MenuText": "Core Generate SET-001",
            "ToolTip": "Export one format from the prepared curved plain-line SET-001.",
        }

    def IsActive(self):
        document = self._app.ActiveDocument
        if not self.enabled or self._exporting or document is None:
            return False
        from tracktemplate.freecad_composition import can_generate_set001

        return can_generate_set001(document)

    def Activated(self):
        if not self.IsActive():
            return
        from tracktemplate.freecad_composition import generate_set001_interactively

        self._exporting = True
        title = "TrackTemplate Core Generate SET-001"
        try:
            result = generate_set001_interactively(
                self._qualification, self._app.ActiveDocument,
                command_enabled=lambda: self.enabled,
            )
            if result is None:
                return
            if result["publication_state"] == "published":
                message = (f"{title}: wrote {result['successful_files']} files to "
                           f"{result['output_directory']}.")
                self._app.Console.PrintMessage(message + "\n")
            else:
                message = f"{title}: publication {result['publication_state']}."
            if result["failure_details"]:
                self._app.Console.PrintError(
                    "\n".join((message, *result["failure_details"])) + "\n",
                )
        except (AttributeError, ImportError, OSError, RuntimeError, TypeError, ValueError) as error:
            message = f"{title}: {error}"
            self._app.Console.PrintError(message + "\n")
        finally:
            self._exporting = False
        FreeCADGui.getMainWindow().statusBar().showMessage(message, 10000)


class _SelectedExportXo001Command:
    """Export one format from the selected integrated XO-001 outline."""

    def __init__(self, app):
        self._app = app
        self._exporting = False
        self.enabled = False

    def GetResources(self):
        return {
            "MenuText": "Selected Export XO-001",
            "ToolTip": "Select XO-001 Integrated Cutting Profile in the model tree.",
        }

    def IsActive(self):
        document = self._app.ActiveDocument
        if not self.enabled or self._exporting or document is None:
            return False
        from tracktemplate.freecad_composition import can_export_selected_xo001

        return can_export_selected_xo001(document)

    def Activated(self):
        if not self.IsActive():
            return
        from tracktemplate.freecad_composition import export_selected_xo001_interactively

        self._exporting = True
        title = "TrackTemplate Selected Export XO-001"
        try:
            result = export_selected_xo001_interactively(
                self._app.ActiveDocument, command_enabled=lambda: self.enabled,
            )
            if result is None:
                return
            if result["publication_state"] == "published":
                message = (f"{title}: wrote {result['successful_files']} files to "
                           f"{result['output_directory']}.")
                self._app.Console.PrintMessage(message + "\n")
            else:
                message = f"{title}: publication {result['publication_state']}."
            if result["failure_details"]:
                self._app.Console.PrintError("\n".join((message, *result["failure_details"])) + "\n")
        except (AttributeError, ImportError, OSError, RuntimeError, TypeError, ValueError) as error:
            message = f"{title}: {error}"
            self._app.Console.PrintError(message + "\n")
        finally:
            self._exporting = False
        FreeCADGui.getMainWindow().statusBar().showMessage(message, 10000)


class TrackTemplateDevelopmentWorkbench(FreeCADGui.Workbench):
    """Expose the installed modular package through the Workbench."""

    MenuText = "TrackTemplate (Development)"
    ToolTip = "Create and edit model railway track templates."
    qualification = None
    _menu_appended = False
    _menu_ready = False

    def Initialize(self):
        """Check installed module origins and qualify the runtime."""
        self.qualification = None
        addon_root = Path(__file__).resolve().parents[2]
        package = addon_root / "tracktemplate"
        _require_installed_module("tracktemplate", package / "__init__.py")
        _require_installed_module(
            "tracktemplate.bootstrap", package / "bootstrap.py",
        )
        _require_installed_module(
            "tracktemplate.freecad_composition",
            package / "freecad_composition.py",
        )
        from tracktemplate.bootstrap import require_qualified_runtime

        contract = addon_root / "reference/contracts/phase1-compatibility.json"
        qualification = require_qualified_runtime(contract)

        import FreeCAD

        self._create_transition = _CreateTransitionCommand(FreeCAD, qualification)
        self._transition_editor = _EditTransitionCommand(
            FreeCAD, qualification
        )
        self._validate_transition = _ValidateTransitionCommand(FreeCAD)
        self._create_b8_turnout = _CreateB8TurnoutCommand(FreeCAD, qualification)
        self._build_b8_reference_turnout = _BuildB8ReferenceTurnoutCommand(FreeCAD)
        self._generate_set001 = _CoreGenerateSet001Command(FreeCAD, qualification)
        self._export_xo001 = _SelectedExportXo001Command(FreeCAD)
        FreeCADGui.addCommand(_CREATE_TRANSITION_COMMAND, self._create_transition)
        FreeCADGui.addCommand(_EDIT_TRANSITION_COMMAND, self._transition_editor)
        FreeCADGui.addCommand(
            _VALIDATE_TRANSITION_COMMAND, self._validate_transition
        )
        FreeCADGui.addCommand(
            _CREATE_B8_COMMAND, self._create_b8_turnout
        )
        FreeCADGui.addCommand(
            _BUILD_B8_REFERENCE_COMMAND, self._build_b8_reference_turnout
        )
        FreeCADGui.addCommand(_GENERATE_SET001_COMMAND, self._generate_set001)
        FreeCADGui.addCommand(_EXPORT_XO001_COMMAND, self._export_xo001)
        self.qualification = qualification

    def Activated(self):
        """Set up the native menu before enabling the commands."""
        if self.qualification is None:
            return
        if not self._menu_ready:
            # FreeCAD binds the native Workbench after Initialize.
            if not self._menu_appended:
                self.appendMenu(
                    "TrackTemplate",
                    [
                        _CREATE_TRANSITION_COMMAND,
                        _EDIT_TRANSITION_COMMAND,
                        _VALIDATE_TRANSITION_COMMAND,
                        _CREATE_B8_COMMAND,
                        _BUILD_B8_REFERENCE_COMMAND,
                        _GENERATE_SET001_COMMAND,
                        _EXPORT_XO001_COMMAND,
                    ],
                )
                self._menu_appended = True
            self.reloadActive()
            self._menu_ready = True
        self._create_transition.enabled = True
        self._transition_editor.enabled = True
        self._validate_transition.enabled = True
        self._create_b8_turnout.enabled = True
        self._build_b8_reference_turnout.enabled = True
        self._generate_set001.enabled = True
        self._export_xo001.enabled = True

    def Deactivated(self):
        """Disable the commands and retire the transient editor."""
        self._create_transition.enabled = False
        self._transition_editor.enabled = False
        self._validate_transition.enabled = False
        self._create_b8_turnout.enabled = False
        self._build_b8_reference_turnout.enabled = False
        self._generate_set001.enabled = False
        self._export_xo001.enabled = False
        self._transition_editor.retire()

    def GetClassName(self):
        """Expose the FreeCAD Workbench type after runtime qualification."""
        # FreeCAD checks again after Initialize. An earlier type would cache
        # the Workbench even if Initialize failed.
        if self.qualification is None:
            return ""
        return "Gui::PythonWorkbench"


FreeCADGui.addWorkbench(TrackTemplateDevelopmentWorkbench())
