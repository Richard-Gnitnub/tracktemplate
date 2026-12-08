"""Compose the existing transition editor for FreeCAD host entry points."""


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
