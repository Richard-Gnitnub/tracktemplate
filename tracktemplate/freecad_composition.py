"""Compose TrackTemplate workflows for FreeCAD host entry points."""

import importlib


def create_transition_interactively(
    qualification, document, *, command_enabled
):
    """Create one canonical transition in the original active document."""
    import FreeCAD as app

    if (
        document is None
        or app.ActiveDocument is not document
        or not command_enabled()
    ):
        raise RuntimeError(
            "Create Transition requires the active document and Workbench."
        )

    import FreeCADGui as gui
    from PySide6 import QtWidgets as qt_widgets

    from tracktemplate.adapters.freecad.transition_state import (
        FreeCADTransitionStore,
    )
    from tracktemplate.ui.transition_creation import prompt_transition_state

    state = prompt_transition_state(qt_widgets, gui.getMainWindow())
    if state is None:
        return None
    if app.ActiveDocument is not document or not command_enabled():
        raise RuntimeError(
            "The active document or Workbench changed during "
            "transition creation."
        )
    return FreeCADTransitionStore(qualification).create(document, state)


def _read_selected_transition(document):
    """Read one selected Entry or Exit from the active document."""
    import FreeCAD as app
    import FreeCADGui as gui

    from tracktemplate.adapters.freecad.transition_state import (
        read_transition_object,
    )

    if document is None or app.ActiveDocument is not document:
        raise RuntimeError("Validate Transition requires the active document.")

    selection = gui.Selection.getSelectionEx("*", 0)
    if len(selection) != 1:
        raise RuntimeError("Select one Entry or Exit transition.")
    obj = getattr(selection[0], "Object", None)
    if getattr(obj, "Document", None) is not document:
        raise RuntimeError("Select a transition in the active document.")

    state = read_transition_object(obj)
    if state.intent.end_name not in ("Entry", "Exit"):
        raise RuntimeError("Validate Transition supports Entry and Exit.")
    return state


def can_validate_selected_transition(document):
    """Check selection eligibility without constructing geometry."""
    try:
        _read_selected_transition(document)
    except (AttributeError, RuntimeError, TypeError, ValueError):
        return False
    return True


def validate_selected_transition(document):
    """Validate one selected Entry or Exit and return its neutral receipt."""
    state = _read_selected_transition(document)
    from tracktemplate.adapters.freecad.transition_exact import (
        validate_transition_state,
    )

    return validate_transition_state(state)


def can_generate_set001(document):
    """Check the active prepared source without copying shapes or opening a dialog."""
    import FreeCAD as app

    from tracktemplate.adapters.freecad.set001_source import can_read_set001_source

    return app.ActiveDocument is document and can_read_set001_source(document)


def generate_set001_interactively(qualification, document, *, command_enabled):
    """Export the prepared document through the installed Core Generate route."""
    import FreeCAD as app
    import FreeCADGui as gui
    from PySide6 import QtWidgets as qt

    from tracktemplate.adapters.freecad.core_generated_export import (
        CORE_EXPORTER_MODULES, available_core_formats,
    )
    from tracktemplate.adapters.freecad.set001_export import export_set001
    from tracktemplate.adapters.freecad.set001_source import read_set001_source
    from tracktemplate.ui.set001_export import prompt_set001_export

    def verify_context():
        if (document is None or app.ActiveDocument is not document
                or app.listDocuments().get(document.Name) is not document
                or not command_enabled()):
            raise RuntimeError("The Core Generate document or Workbench changed.")

    verify_context()
    source = read_set001_source(document)
    formats = available_core_formats()
    if not formats:
        raise RuntimeError("No Core Generate format is available on this FreeCAD host.")
    window = gui.getMainWindow()
    choice = prompt_set001_export(qt, window, tuple(key for key, _ in CORE_EXPORTER_MODULES),
                                  formats)
    if choice is None:
        return None
    verify_context()
    directory = qt.QFileDialog.getExistingDirectory(window, "Select Core Generate output folder", "")
    if not directory:
        return None
    fmt, include_csv = choice
    return export_set001(document, source, fmt, directory, include_csv=include_csv,
                         verify_context=verify_context, qualification=qualification)


def _selected_xo001_outline(document):
    import FreeCADGui as gui

    selection = gui.Selection.getSelectionEx("*", 0)
    if len(selection) != 1 or getattr(selection[0], "SubElementNames", ()):
        raise ValueError("Select the whole XO-001 integrated cutting outline.")
    selected = getattr(selection[0], "Object", None)
    if getattr(selected, "Document", None) is not document:
        raise ValueError("Select the XO-001 outline in the active document.")
    return selected


def can_export_selected_xo001(document):
    """Check menu eligibility without copying geometry or opening a dialog."""
    import FreeCAD as app

    from tracktemplate.adapters.freecad.xo001_source import can_read_xo001_source

    if document is None or app.ActiveDocument is not document:
        return False
    try:
        return can_read_xo001_source(document, _selected_xo001_outline(document))
    except (AttributeError, RuntimeError, TypeError, ValueError):
        return False


def export_selected_xo001_interactively(document, *, command_enabled):
    """Preview one selected XO-001 export and publish the confirmed output."""
    import FreeCAD as app
    import FreeCADGui as gui
    from PySide6 import QtWidgets as qt

    from tracktemplate.adapters.freecad.core_generated_export import (
        CORE_EXPORTER_MODULES, available_core_formats,
    )
    from tracktemplate.adapters.freecad.xo001_export import (
        prepare_xo001_export, publish_xo001_export,
    )
    from tracktemplate.adapters.freecad.xo001_source import read_xo001_source
    from tracktemplate.ui.export_format import prompt_export_format
    from tracktemplate.ui.xo001_export import confirm_xo001_export, show_xo001_export_result

    if document is None or app.ActiveDocument is not document or not command_enabled():
        raise RuntimeError("Selected Export requires the active document and Workbench.")
    selected = _selected_xo001_outline(document)

    def verify_context():
        if (app.ActiveDocument is not document
                or app.listDocuments().get(document.Name) is not document
                or not command_enabled() or _selected_xo001_outline(document) is not selected):
            raise RuntimeError("The Selected Export document, selection or Workbench changed.")

    verify_context()
    source = read_xo001_source(document, selected)
    formats = available_core_formats()
    if not formats:
        raise RuntimeError("No Selected Export format is available on this FreeCAD host.")
    window = gui.getMainWindow()
    choice = prompt_export_format(
        qt, window, tuple(key for key, _ in CORE_EXPORTER_MODULES), formats,
        title="Selected Export XO-001",
        note="The selected export goes in a new folder. Previous outputs stay available.",
    )
    if choice is None:
        return None
    verify_context()
    directory = qt.QFileDialog.getExistingDirectory(window, "Select export parent folder", "")
    if not directory:
        return None
    verify_context()
    source.verify_current()
    fmt, include_csv = choice
    if fmt not in formats:
        raise ValueError("Choose one available Selected Export format.")
    plan, config = prepare_xo001_export(source, fmt, directory, include_csv=include_csv)
    if not confirm_xo001_export(qt, window, plan):
        return None
    result = publish_xo001_export(document, source, plan, config, verify_context=verify_context)
    try:
        show_xo001_export_result(qt, window, result)
    except (ImportError, OSError, RuntimeError, TypeError, ValueError) as error:
        result["failure_details"].append(f"Selected Export result display: {error}")
    return result


def _selected_b8_object(document, label="Normal B8 turnout"):
    """Return one raw selected object from the source document."""
    import FreeCADGui as gui

    selection = gui.Selection.getSelectionEx("*", 0)
    if len(selection) != 1:
        raise ValueError(f"Select one {label}.")
    obj = getattr(selection[0], "Object", None)
    if getattr(obj, "Document", None) is not document:
        raise ValueError(f"Select a {label} in the active document.")
    return obj


def can_create_selected_b8_turnout(document):
    """Check for one selected generated centreline without reading its shape."""
    import FreeCAD as app

    from tracktemplate.adapters.freecad.b8_selected_source import (
        can_select_b8_creation_host,
    )

    if document is None or app.ActiveDocument is not document:
        return False
    try:
        host = _selected_b8_object(document, "generated B8 centreline")
        return can_select_b8_creation_host(document, host)
    except (AttributeError, RuntimeError, TypeError, ValueError):
        return False


def create_selected_b8_turnout(qualification, document, *, command_enabled):
    """Create the reviewed B8 record on one selected compatible centreline."""
    import FreeCAD as app

    from tracktemplate.adapters.freecad.b8_selected_source import (
        prepare_b8_creation,
        snapshot_b8_creation,
    )
    from tracktemplate.adapters.freecad.rea_turnout_state import (
        FreeCADReaTrackworkStore,
    )

    def verify_context():
        if (document is None or app.ActiveDocument is not document
                or not command_enabled()):
            raise RuntimeError(
                "Create B8 requires the active document and Workbench."
            )

    verify_context()
    selection_label = "generated B8 centreline"
    host = _selected_b8_object(document, selection_label)
    source = prepare_b8_creation(document, host)

    def verify_source(record):
        verify_context()
        if _selected_b8_object(document, selection_label) is not host:
            raise RuntimeError("The B8 centreline selection changed.")
        current = snapshot_b8_creation(
            document, host, source.intent, record=record,
        )
        if current != source:
            raise RuntimeError("The B8 centreline or its settings changed.")

    return FreeCADReaTrackworkStore(qualification).create_record(
        document, source.intent, hosts=(host,), verify_source=verify_source,
    )


def can_build_selected_b8_turnout(document):
    """Check the selected intent without reading guides or building solids."""
    import FreeCAD as app

    from tracktemplate.adapters.freecad.b8_selected_source import (
        read_selected_b8_intent,
    )

    if document is None or app.ActiveDocument is not document:
        return False
    try:
        read_selected_b8_intent(document, _selected_b8_object(document))
    except (AttributeError, RuntimeError, TypeError, ValueError):
        return False
    return True


def build_selected_b8_turnout(document, *, command_enabled):
    """Build a separate reference model for the selected reviewed B8."""
    import FreeCAD as app
    import FreeCADGui as gui
    from PySide6.QtWidgets import QFileDialog

    from tracktemplate.adapters.freecad.b8_selected_source import (
        snapshot_b8_source,
    )

    if (
        document is None or app.ActiveDocument is not document
        or not command_enabled()
    ):
        raise RuntimeError("Build B8 requires the active document and Workbench.")
    obj = _selected_b8_object(document)
    source = snapshot_b8_source(document, obj)
    folder = QFileDialog.getExistingDirectory(
        gui.getMainWindow(), "Select the reviewed B8 inputs folder", "",
    )
    if not folder:
        return None
    if app.ActiveDocument is not document:
        raise RuntimeError("The active document changed during B8 preparation.")

    def verify_source():
        # The detached builder makes its new document active before commit.
        if not command_enabled() or _selected_b8_object(document) is not obj:
            raise RuntimeError("The B8 selection or Workbench changed.")
        if snapshot_b8_source(document, obj) != source:
            raise RuntimeError("The B8 record, host or its settings changed.")

    verify_source()
    from tracktemplate.adapters.freecad.b8_solid_preview import (
        build_b8_reference_turnout_for_selected_host,
    )

    return build_b8_reference_turnout_for_selected_host(folder, verify_source)


def activate_transition_editing(
    qualification, document=None, *, follow_gui=False
):
    """Attach the reversible editor to one already-qualified document."""
    import FreeCAD as app
    import FreeCADGui as gui
    from pivy import coin
    from PySide6 import QtWidgets as qt_widgets

    from tracktemplate.adapters.freecad.transition_state import (
        FREECAD_STATE_JSON_PROPERTY,
        FreeCADTransitionEditPort,
        FreeCADTransitionStore,
        read_transition_object,
        read_transition_objects,
    )
    from tracktemplate.presentation.transition_coin import TransitionCoinStyle
    from tracktemplate.presentation.transition_coin_attachment import (
        TransitionCoinDocumentAttachmentFixture,
    )
    from tracktemplate.presentation.transition_preview import (
        TransitionPreviewSpecification,
    )
    from tracktemplate.ui.transition_editing_lifecycle import (
        TransitionEditingLifecycle,
        TransitionEditingLifecycleError,
    )
    from tracktemplate.ui.transition_parameter_editor import (
        SelectedTransition,
        TransitionParameterEditorDialog,
    )

    if document is None:
        document = app.ActiveDocument
    if document is None:
        raise RuntimeError(
            "Open a document with canonical Entry/Exit transitions before "
            "activating transition editing."
        )

    records = read_transition_objects(document)
    if not records:
        raise RuntimeError(
            "The active document contains no canonical transitions to attach."
        )
    unsupported = tuple(
        state.intent.transition_id
        for _obj, state in records
        if state.intent.end_name not in ("Entry", "Exit")
    )
    if unsupported:
        raise RuntimeError(
            "The bounded B16 lifecycle supports Entry/Exit transitions only: "
            + ", ".join(unsupported)
        )

    document_name = str(document.Name)
    store = FreeCADTransitionStore(qualification)

    def attachment_factory():
        return TransitionCoinDocumentAttachmentFixture(
            document,
            record_loader=read_transition_objects,
            state_reader=read_transition_object,
            source_property_name=FREECAD_STATE_JSON_PROPERTY,
            specification=TransitionPreviewSpecification(segment_count=32),
            style=TransitionCoinStyle(
                line_color_rgb=(0.9, 0.05, 0.02),
                line_width=6.0,
            ),
            coin_module=coin,
        )

    def selection_reader():
        if follow_gui and app.ActiveDocument is not document:
            return None
        try:
            selected = tuple(gui.Selection.getSelectionEx(document_name))
        except Exception:
            return None
        if len(selected) != 1:
            return None
        selected_record = selected[0]
        selected_object = selected_record.Object
        subelements = tuple(selected_record.SubElementNames)
        if len(subelements) != 1:
            return None
        try:
            proxy = selected_object.ViewObject.Proxy
            mapping = proxy.selection_for_element(subelements[0])
            state = read_transition_object(selected_object)
        except (AttributeError, TypeError, ValueError, RuntimeError):
            return None
        if mapping.domain_id != state.intent.transition_id:
            return None
        return SelectedTransition(
            state,
            FreeCADTransitionEditPort(
                store,
                document,
                selected_object,
                proxy,
            ),
        )

    def dialog_factory(controller):
        return TransitionParameterEditorDialog(
            controller,
            qt_widgets,
            parent=gui.getMainWindow(),
        )

    observers = []

    def clear_document_selection():
        gui.Selection.clearSelection(document_name)

    def remove_document_observers():
        while observers:
            host, observer = observers[-1]
            host.removeDocumentObserver(observer)
            observers.pop()

    def deactivate():
        if editing_lifecycle.state in ("active", "cleanup-failed"):
            editing_lifecycle.deactivate()

    class _SaveDeactivationObserver:
        def slotStartSaveDocument(self, observed_document, _filename):
            if str(observed_document.Name) == document_name:
                deactivate()

    class _ViewDeactivationObserver:
        def slotActivateDocument(self, gui_document):
            if str(gui_document.Document.Name) != document_name:
                deactivate()

        def slotDeletedDocument(self, gui_document):
            # The GUI signal precedes ViewProvider destruction.
            if str(gui_document.Document.Name) == document_name:
                deactivate()

    editing_lifecycle = TransitionEditingLifecycle(
        attachment_factory=attachment_factory,
        selection_reader=selection_reader,
        selection_clearer=clear_document_selection,
        dialog_factory=dialog_factory,
        cleanup_callback=remove_document_observers,
    )
    try:
        editing_lifecycle.activate()
    except TransitionEditingLifecycleError as error:
        if editing_lifecycle.state == "cleanup-failed":
            error.recovery_lifecycle = editing_lifecycle
        raise

    registrations = [(app, _SaveDeactivationObserver())]
    if follow_gui:
        registrations.append((gui, _ViewDeactivationObserver()))
    try:
        for host, observer in registrations:
            observers.append((host, observer))
            host.addDocumentObserver(observer)
    except Exception as registration_error:
        try:
            editing_lifecycle.deactivate()
        except TransitionEditingLifecycleError as error:
            failure = TransitionEditingLifecycleError(
                "transition-editing-observer-registration-failed",
                "{}; cleanup also failed: {}".format(
                    registration_error,
                    error,
                ),
            )
            failure.recovery_lifecycle = editing_lifecycle
            raise failure from registration_error
        raise TransitionEditingLifecycleError(
            "transition-editing-observer-registration-failed",
            str(registration_error),
        ) from registration_error
    return editing_lifecycle


def launch_workflow_with_rea_editor(session, qualification):
    """Compose the source editor during one inherited modal launch.

    Remove this temporary bridge when the modular manager owns the
    qualified operator workflow.
    """
    module = session.module
    original = module.dialog_exec
    if getattr(original, "_tracktemplate_rea_editor_launch", False):
        raise RuntimeError("The REA operator launch is already active.")
    curve_class = module.CurveInputDialog
    manager_class = module.TurnoutManagerDialog
    document_adapter = importlib.import_module(
        "tracktemplate.adapters.freecad.rea_turnout_state"
    )
    presentation = importlib.import_module(
        "tracktemplate.presentation.rea_trackwork"
    )
    editor = importlib.import_module("tracktemplate.ui.rea_trackwork_editor")
    from uuid import uuid4

    store = document_adapter.FreeCADReaTrackworkStore(
        qualification,
        view_factory=presentation.attach_rea_trackwork_view,
        view_reader=presentation.read_rea_trackwork_view,
    )

    def scene_factory(entity_id, lines):
        return presentation.ReaTrackworkScene(entity_id, tuple(
            presentation.ReaTrackworkLine(*line) for line in lines
        ))

    workflow = session.rea_trackwork_workflow(store, scene_factory)

    def read_hosts(document):
        return tuple(editor.ReaHostChoice(
            obj, str(obj.Name),
            module.object_string_property(obj, "TemplateSetID", ""),
            module.turnout_host_label(obj),
        ) for obj in module.turnout_host_objects(document))

    def create_b8_heel_preview(model_path, road, verify_source):
        preview = importlib.import_module(
            "tracktemplate.adapters.freecad.b8_heel_preview"
        )
        return preview.create_b8_heel_preview(model_path, road, verify_source)

    def create_b8_heel_closure_preview(
        model_path, road, placements, verify_source,
    ):
        preview = importlib.import_module(
            "tracktemplate.adapters.freecad.b8_heel_closure_preview"
        )
        return preview.create_b8_heel_closure_preview(
            model_path, road, placements, verify_source,
        )

    def create_b8_closure_batch_preview(folder, road, placements, verify_source):
        preview = importlib.import_module(
            "tracktemplate.adapters.freecad.b8_closure_batch_preview"
        )
        return preview.create_b8_closure_batch_preview(
            folder, road, placements, verify_source,
        )

    def create_b8_heel_and_closure_preview(
        folder, road, heel_placements, closure_placements, verify_source,
        *, crossing_model=None, switch_model=None,
    ):
        preview = importlib.import_module(
            "tracktemplate.adapters.freecad.b8_closure_batch_preview"
        )
        return preview.create_b8_heel_and_closure_preview(
            folder, road, heel_placements, closure_placements, verify_source,
            crossing_model=crossing_model, switch_model=switch_model,
        )

    def build_b8_reference_turnout(folder, road, verify_source):
        adapter = importlib.import_module(
            "tracktemplate.adapters.freecad.b8_solid_preview"
        )
        return adapter.build_b8_reference_turnout(folder, road, verify_source)

    def create_c925_s1_preview(model_path, road, placement, verify_source):
        preview = importlib.import_module(
            "tracktemplate.adapters.freecad.c925_s1_preview"
        )
        return preview.create_c925_s1_preview(
            model_path, road, placement, verify_source,
        )

    def dialog_exec(dialog):
        if type(dialog) is curve_class:
            dialog.turnout_manager_button.setText(
                "Turnouts and Crossovers (C10 / REA B/C)..."
            )
            dialog.turnout_manager_button.setToolTip(
                "Open the existing C10 tools or the source REA B/C "
                "research editor. Production qualification remains pending."
            )
        elif type(dialog) is manager_class:
            if getattr(dialog, "_tracktemplate_rea_panel", None) is None:
                def choose_preview_model(title):
                    path, _selected_filter = (
                        module.QtWidgets.QFileDialog.getOpenFileName(
                            dialog, title, "",
                            "FreeCAD documents (*.FCStd)",
                        )
                    )
                    return path

                controller = editor.ReaTrackworkEditorController(
                    dialog.doc, workflow,
                    read_records=document_adapter.read_rea_trackwork_objects,
                    read_hosts=read_hosts,
                    active_document=lambda: module.App.ActiveDocument,
                    new_entity_id=lambda: "REA-" + uuid4().hex,
                    b8_heel_preview=create_b8_heel_preview,
                    b8_heel_closure_preview=create_b8_heel_closure_preview,
                    b8_closure_batch_preview=create_b8_closure_batch_preview,
                    b8_heel_and_closure_preview=(
                        create_b8_heel_and_closure_preview
                    ),
                    c925_s1_preview=create_c925_s1_preview,
                    b8_reference_builder=build_b8_reference_turnout,
                )
                editor.attach_rea_trackwork_panel(
                    dialog, controller, module.QtWidgets,
                    minimum_radius_mm=module.CROSSOVER_DEFAULT_MINIMUM_RADIUS,
                    choose_b8_heel_model=lambda: choose_preview_model(
                        "Select the reviewed B8 model",
                    ),
                    choose_b8_heel_closure_model=lambda: choose_preview_model(
                        "Select the reviewed L1 chair model",
                    ),
                    choose_b8_closure_folder=(
                        lambda: module.QtWidgets.QFileDialog.getExistingDirectory(
                            dialog, "Select the folder with S1, L1 and S1J models", "",
                        )
                    ),
                    choose_c925_s1_model=lambda: choose_preview_model(
                        "Select the reviewed S1 chair model",
                    ),
                    choose_b8_reference_inputs=(
                        lambda: (
                            module.QtWidgets.QFileDialog.getExistingDirectory(
                                dialog, "Select the reviewed B8 inputs folder", "",
                            )
                        )
                    ),
                )
        return original(dialog)

    dialog_exec._tracktemplate_rea_editor_launch = True
    module.dialog_exec = dialog_exec
    try:
        return session.launch_workflow()
    finally:
        binding_changed = module.dialog_exec is not dialog_exec
        module.dialog_exec = original
        if binding_changed:
            raise RuntimeError("The REA dialog execution binding changed.")
