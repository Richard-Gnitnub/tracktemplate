"""Exercise selection and exact-adapter cleanup without FreeCAD or Part."""

from dataclasses import replace
import json
from math import hypot
from pathlib import Path
import sys
from types import ModuleType, SimpleNamespace
from unittest.mock import Mock
from unittest.mock import patch


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools.phase5_transition_representative_workload import (  # noqa: E402
    EDITED_EXIT_TRANSITION_LENGTH_MM,
    ENTRY_TRANSITION_LENGTH_MM,
    state_for_end,
)
from tracktemplate import api  # noqa: E402
from tracktemplate.application.transition_state import (  # noqa: E402
    TRANSITION_STATE_SCHEMA_ID,
)
from tracktemplate.freecad_composition import (  # noqa: E402
    can_validate_selected_transition,
    validate_selected_transition,
)


def _point(x, y, z):
    return SimpleNamespace(x=x, y=y, z=z)


def _polygon(points):
    """Replace the native polygon with its measured Python equivalent."""
    return SimpleNamespace(
        ShapeType="Wire",
        OrderedVertexes=[SimpleNamespace(Point=point) for point in points],
        Edges=list(zip(points, points[1:])),
        Length=sum(
            hypot(right.x - left.x, right.y - left.y)
            for left, right in zip(points, points[1:])
        ),
        BoundBox=SimpleNamespace(
            XMin=min(point.x for point in points),
            XMax=max(point.x for point in points),
            YMin=min(point.y for point in points),
            YMax=max(point.y for point in points),
            ZMin=min(point.z for point in points),
            ZMax=max(point.z for point in points),
        ),
        isNull=lambda: False,
        isValid=lambda: True,
        isClosed=lambda: False,
    )


class _Host:
    """Keep real adapter logic and substitute the application registry."""

    def __init__(self, state):
        self.document = SimpleNamespace(
            Name="Editable", UndoCount=2, RedoCount=1,
        )
        self.foreign = SimpleNamespace(Name="Other", UndoCount=1, RedoCount=0)
        self.record = SimpleNamespace(
            Document=self.document,
            Name="Transition",
            TypeId="App::FeaturePython",
            PropertiesList=[
                "TrackTemplateRecordType", "TrackTemplateStateJSON",
            ],
            TrackTemplateRecordType=TRANSITION_STATE_SCHEMA_ID,
            TrackTemplateStateJSON=api.transition_state_to_json(state),
        )
        self.document.Objects = [self.record]
        self.foreign.Objects = []
        self.registry = {
            self.document.Name: self.document,
            self.foreign.Name: self.foreign,
        }
        self.app = ModuleType("FreeCAD")
        self.app.ActiveDocument = self.document
        self.app.getDocument = self.registry.__getitem__
        self.app.listDocuments = lambda: dict(self.registry)
        self.app.newDocument = Mock(side_effect=self._open_temporary)
        self.app.closeDocument = Mock(side_effect=self._close_temporary)
        self.app.setActiveDocument = self._activate
        self.app.Version = lambda: ("offline", "test", "stub")
        self.app.Vector = _point
        self.part = ModuleType("Part")
        self.part.OCC_VERSION = "offline-test-stub"
        self.part.makePolygon = Mock(side_effect=_polygon)
        self.gui = ModuleType("FreeCADGui")
        self.gui.Selection = SimpleNamespace(getSelectionEx=Mock())
        self.select(self.record)

    def _open_temporary(self, name, label, hidden, temporary):
        assert name not in self.registry
        assert hidden and temporary
        document = SimpleNamespace(
            Name=name, Label=label, Temporary=True, FileName="",
            addObject=lambda type_id, name: SimpleNamespace(
                TypeId=type_id, Name=name,
            ),
            recompute=Mock(),
        )
        self.registry[name] = document
        self.app.ActiveDocument = document
        return document

    def _close_temporary(self, name):
        assert self.registry[name].Temporary
        del self.registry[name]
        self.app.ActiveDocument = None

    def _activate(self, name):
        self.app.ActiveDocument = self.registry[name]

    def select(self, *objects):
        self.gui.Selection.getSelectionEx.return_value = [
            SimpleNamespace(Object=obj) for obj in objects
        ]

    def modules(self):
        return {
            "FreeCAD": self.app,
            "FreeCADGui": self.gui,
            "Part": self.part,
        }

    def editable_snapshot(self):
        return (
            self.app.ActiveDocument,
            tuple(self.document.Objects),
            self.document.UndoCount,
            self.document.RedoCount,
            self.foreign.UndoCount,
            self.foreign.RedoCount,
            self.record.TrackTemplateStateJSON,
        )

    def snapshot(self):
        return dict(self.registry), self.editable_snapshot()


def _reject(document, expected):
    try:
        validate_selected_transition(document)
    except (RuntimeError, ValueError) as error:
        assert expected in str(error), str(error)
        return error
    raise AssertionError(f"Expected rejection containing {expected!r}")


def _check_centreline(host, state):
    before = host.snapshot()
    assert can_validate_selected_transition(host.document)
    host.app.newDocument.assert_not_called()
    host.part.makePolygon.assert_not_called()
    assert host.snapshot() == before
    host.gui.Selection.getSelectionEx.reset_mock()
    receipt = validate_selected_transition(host.document)
    host.gui.Selection.getSelectionEx.assert_called_once_with("*", 0)
    host.app.newDocument.assert_called_once()
    temporary_name = host.app.newDocument.call_args.args[0]
    host.app.closeDocument.assert_called_once_with(temporary_name)
    assert host.snapshot() == before

    expected = api.regenerate_transition_exact(
        api.TransitionDerivedCache(), state,
        api.TransitionExactSpecification(0.05, 64),
    )
    result = api.transition_exact_result_from_artifact(expected)
    assert receipt.domain_id == state.intent.transition_id
    assert receipt.exact_artifact_signature == result.artifact_signature
    assert receipt.exact_result_signature == result.result_signature
    assert receipt.shape_type == "Wire" and not receipt.closed
    assert receipt.edge_count == len(result.centreline.points) - 1
    assert (
        0.0 < receipt.polyline_length_mm <= state.analysis.transition_length_mm
    )


def _check_cleanup_failures(host):
    before = host.snapshot()
    with patch.object(host.part, "makePolygon", side_effect=RuntimeError(
        "injected centreline construction failure",
    )):
        error = _reject(host.document, "exact-geometry-build-failed")
    assert "injected centreline construction failure" in str(error)
    assert error.cleanup_complete is True
    host.app.closeDocument.assert_called_with(
        host.app.newDocument.call_args.args[0],
    )
    assert host.snapshot() == before

    before_edit = host.editable_snapshot()
    with patch.object(host.app, "closeDocument", side_effect=RuntimeError(
        "injected temporary close failure",
    )):
        error = _reject(host.document, "exact-geometry-cleanup-failed")
    assert "injected temporary close failure" in str(error)
    assert not error.cleanup_complete and not error.recoverable
    assert host.editable_snapshot() == before_edit
    temporary_name = host.app.newDocument.call_args.args[0]
    assert set(host.registry) - set(before[0]) == {temporary_name}
    host.registry.pop(temporary_name)


def _check_guarded_selection(host, state):
    host.app.newDocument.reset_mock()
    unrelated = SimpleNamespace(
        Document=host.document, Name="OtherObject", TypeId="App::FeaturePython",
        PropertiesList=[],
    )
    host.document.Objects.append(unrelated)
    before = host.snapshot()
    assert not can_validate_selected_transition(host.foreign)
    _reject(host.foreign, "requires the active document")
    stale_record = SimpleNamespace(**vars(host.record))
    for objects, expected in (
        ((), "Select one Entry or Exit"),
        ((host.record, host.record), "Select one Entry or Exit"),
        ((None,), "in the active document"),
        ((SimpleNamespace(Document=host.foreign),), "in the active document"),
        ((unrelated,), "not-transition-record"),
        ((stale_record,), "invalid-object-reference"),
    ):
        host.select(*objects)
        assert not can_validate_selected_transition(host.document)
        _reject(host.document, expected)
        assert host.snapshot() == before

    host.select(host.record)
    assert can_validate_selected_transition(host.document)
    host.select()
    assert not can_validate_selected_transition(host.document)
    host.select(host.record)
    assert can_validate_selected_transition(host.document)
    with patch.object(
        host.gui.Selection, "getSelectionEx",
        side_effect=RuntimeError("selection unavailable"),
    ):
        assert not can_validate_selected_transition(host.document)

    unusual = replace(state, intent=replace(state.intent, end_name="Other"))
    before_payload = host.record.TrackTemplateStateJSON
    try:
        host.record.TrackTemplateStateJSON = api.transition_state_to_json(
            unusual,
        )
        assert not can_validate_selected_transition(host.document)
        _reject(host.document, "supports Entry and Exit")
        altered = json.loads(before_payload)
        altered["analysis"]["result_signature"] = "sha256:" + "0" * 64
        host.record.TrackTemplateStateJSON = json.dumps(altered)
        _reject(host.document, "analysis-required")
        host.record.TrackTemplateStateJSON = "{"
        assert not can_validate_selected_transition(host.document)
        _reject(host.document, "invalid-canonical-state")
    finally:
        host.record.TrackTemplateStateJSON = before_payload
    host.app.newDocument.assert_not_called()
    assert host.snapshot() == before


def validate(state=None):
    """Check the normal stand-in fixture or a separately read saved state."""
    if state is None:
        state = state_for_end("Exit", EDITED_EXIT_TRANSITION_LENGTH_MM)
    host = _Host(state)
    with patch.dict(sys.modules, host.modules()):
        _check_centreline(host, state)
        _check_cleanup_failures(host)
        _check_guarded_selection(host, state)

    entry = state_for_end("Entry", ENTRY_TRANSITION_LENGTH_MM)
    host = _Host(entry)
    with patch.dict(sys.modules, host.modules()):
        _check_centreline(host, entry)
    print("Development transition validation and cleanup checks passed")


if __name__ == "__main__":
    validate()
