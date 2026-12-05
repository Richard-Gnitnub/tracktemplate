#!/usr/bin/env python3
"""Exercise B8 snapshot and ownership checks without starting FreeCAD."""

from hashlib import sha256
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
from types import SimpleNamespace as Record
import unittest
from unittest.mock import Mock


sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from b8_preview_readback import (
    build_and_verify_b8_heel_and_closure,
    REA_INTENT_JSON_PROPERTY,
)
from tracktemplate.application import b8_crossing_source as crossing_source
from tracktemplate.application import b8_switch_source as switch_source


SHAPE_POSE = Record(toMatrix=lambda: Record(
    A=crossing_source.SOURCE_PLACEMENT_MATRIX,
))
CONTENT = b"synthetic saved B8 preview"
GROUPS = {"L1Heel": (8, 23), "S1": (32, 17), "L1": (2, 23), "S1J": (2, 17)}
GUIDES = ("ReferenceRails", "ReferenceTimbers")


def _part(name, chairs=0, solid_count=0):
    shape = Mock(
        ShapeType="Compound", Solids=[None] * solid_count,
        Edges=[object()] if not chairs else [], Faces=[],
        Placement=SHAPE_POSE, Orientation="Forward",
    )
    shape.isNull.return_value = False
    shape.isValid.return_value = True
    shape.childShapes.return_value = [Record(Solids=[None])] * chairs
    shape.exportBrepToString.return_value = name
    shape.copy.return_value = shape
    return Record(Name=name, TypeId="Part::Feature", Label=name, Shape=shape,
                  Placement=SHAPE_POSE)


def _objects(orders, layers):
    objects = [_part(name) for name in GUIDES]
    for group, names in layers.items():
        chairs = len(orders[group])
        for index, name in names.items():
            multiples = 2 if group == "S1J" and index < 5 else 1
            objects.append(_part(name, chairs, chairs * multiples))
    return objects


class B8PreviewReadbackTests(unittest.TestCase):
    def setUp(self):
        temporary = TemporaryDirectory()
        self.addCleanup(temporary.cleanup)
        self.folder = Path(temporary.name)
        self.target = self.folder / "B8-preview.FCStd"
        orders = {group: tuple(f"{group}-{i}" for i in range(chairs))
                  for group, (chairs, _count) in GROUPS.items()}
        layers = {group: {i: f"{group}{i}" for i in range(count)}
                  for group, (_chairs, count) in GROUPS.items()}
        receipt = {
            "contract_id": "tracktemplate.b8-heel-and-closure-preview.v1",
            "document_name": "Preview", "component_layers": layers,
            "guide_layers": GUIDES, "position_order": orders,
            "placements": [{"position_id": identity}
                           for order in orders.values() for identity in order],
            "chair_count": 44, "solid_count": 818,
            "source_model_sha256": {"S1": "synthetic-source"},
        }
        self.receipt = receipt
        source = Record(Name="Source", FileName="")
        other = Record(Name="Other", FileName="")
        self.original = {obj.Name: obj for obj in (source, other)}
        self.documents = dict(self.original)
        self.app = Record(GuiUp=False, ActiveDocument=source,
                          listDocuments=lambda: dict(self.documents))
        self.app.activeDocument = lambda: self.app.ActiveDocument
        self.app.setActiveDocument = self.activate
        self.app.closeDocument = Mock(side_effect=self.close)

        def save(path):
            preview.FileName = path
            Path(path).write_bytes(CONTENT)

        def build_objects():
            return _objects(orders, layers) + self.archive_objects()

        preview = Record(Name="Preview", Label="Preview", FileName="",
                         Objects=build_objects(),
                         saveAs=Mock(side_effect=save))
        self.preview = preview

        def build(entity_id, folder, *, crossing_model=None, switch_model=None):
            self.assertEqual((entity_id, folder), ("B8", self.folder))
            preview.Objects = build_objects()
            self.documents[preview.Name] = preview
            self.activate(preview.Name)
            return receipt

        def reopen(path):
            self.assertEqual(Path(path), self.target)
            restored = Record(Name="Readback", Label=self.target.stem,
                              FileName=path, Objects=build_objects())
            self.documents[restored.Name] = restored
            self.activate(restored.Name)
            return restored

        self.app.openDocument = Mock(side_effect=reopen)
        record = Record(**{REA_INTENT_JSON_PROPERTY: "canonical B8"})
        self.controller = Record(
            document=source, _record=lambda _entity: (record, "intent"),
            workflow=Record(
                _snapshot=lambda *_args: (None, None, None, "signature"),
            ),
            preview_b8_heel_and_closure_chairs=Mock(side_effect=build),
        )

    def activate(self, name):
        self.app.ActiveDocument = self.documents.get(name)

    def close(self, name):
        self.assertNotIn(name, self.original)
        del self.documents[name]
        self.activate("")

    def run_readback(self, **options):
        return build_and_verify_b8_heel_and_closure(
            self.app, self.controller, "B8", self.folder, self.target, **options,
        )

    def archive_objects(self):
        objects = []
        for family, source in (("crossing", crossing_source),
                               ("switch", switch_source)):
            if family in self.receipt:
                for name, label, count in source.CHAIR_LAYERS:
                    obj = _part(name, 1, count)
                    obj.Label = "B8 reference - " + label
                    objects.append(obj)
        return objects

    def add_crossing_receipt(self):
        self.add_archive_receipt(
            "crossing", crossing_source, "tracktemplate.b8-through-x5-preview.v1",
        )

    def add_switch_receipt(self):
        self.add_crossing_receipt()
        self.add_archive_receipt(
            "switch", switch_source,
            "tracktemplate.b8-switch-through-x5-preview.v1",
        )

    def add_archive_receipt(self, family, source, contract):
        layers = {
            name: {"position_id": f"B8:chair:{family}:{name}",
                   "archive_label": label, "solid_count": count,
                   "orientation": "Forward",
                   "placement_matrix": source.SOURCE_PLACEMENT_MATRIX}
            for name, label, count in source.CHAIR_LAYERS
        }
        positions = tuple(row["position_id"] for row in layers.values())
        self.receipt.update({
            "contract_id": contract,
            "chair_count": self.receipt["chair_count"] + len(layers),
            "solid_count": self.receipt["solid_count"] + source.SOLID_COUNT,
            family: {
                "model_sha256": source.MODEL_SHA256,
                "fit_evidence_sha256": source.FIT_EVIDENCE_SHA256,
                "layers": layers,
                "minimum_longitudinal_gap_mm": 4.477,
            },
        })
        self.receipt["position_order"][family.capitalize()] = positions
        self.receipt["placements"].extend(
            {"position_id": position} for position in positions
        )

    def assert_restored(self):
        self.assertEqual(self.documents, self.original)
        self.assertIs(self.app.ActiveDocument, self.original["Source"])
        self.controller.preview_b8_heel_and_closure_chairs.assert_called_once()

    def test_save_reopen_matches_geometry_and_restores_owned_documents(self):
        result = self.run_readback()
        self.assertEqual(
            (result["chair_count"], result["solid_count"],
             result["guide_count"], result["object_count"]), (44, 818, 2, 82),
        )
        self.assertEqual(result["maximum_readback_error_mm"], 0.)
        self.assertEqual(result["sha256"], sha256(CONTENT).hexdigest())
        self.assertEqual(self.target.read_bytes(), CONTENT)
        self.app.openDocument.assert_called_once_with(str(self.target))
        self.assert_restored()

    def test_failed_save_closes_only_the_preview_without_opening(self):
        self.preview.saveAs.side_effect = OSError("injected save failure")
        with self.assertRaisesRegex(OSError, "injected save failure"):
            self.run_readback()
        self.app.closeDocument.assert_called_once_with("Preview")
        self.app.openDocument.assert_not_called()
        self.assertFalse(self.target.exists())
        self.assert_restored()

    def test_crossing_layers_share_the_same_save_and_reopen(self):
        self.add_crossing_receipt()
        archive = self.folder / "reviewed-crossing.FCStd"
        result = self.run_readback(crossing_model=archive)
        self.assertEqual(
            (result["chair_count"], result["solid_count"],
             result["guide_count"], result["object_count"]), (60, 1344, 2, 98),
        )
        self.assertEqual(result["crossing"], self.receipt["crossing"])
        self.controller.preview_b8_heel_and_closure_chairs.assert_called_once_with(
            "B8", self.folder, crossing_model=archive,
        )
        self.assert_restored()

    def test_crossing_save_reopen_rejects_a_replaced_layer(self):
        self.add_crossing_receipt()
        reopen = self.app.openDocument.side_effect

        def substitute_layer(path):
            restored = reopen(path)
            restored.Objects[-1].Label = "unreviewed assembly"
            return restored

        self.app.openDocument.side_effect = substitute_layer
        with self.assertRaisesRegex(AssertionError,
                                    "Unexpected crossing chair at B8VeeChair06"):
            self.run_readback(crossing_model=self.folder / "crossing.FCStd")
        self.assert_restored()

    def test_switch_layers_reuse_the_same_save_and_reopen(self):
        self.add_switch_receipt()
        crossing = self.folder / "reviewed-crossing.FCStd"
        switch = self.folder / "reviewed-switch.FCStd"
        result = self.run_readback(crossing_model=crossing, switch_model=switch)
        self.assertEqual(
            (result["chair_count"], result["solid_count"],
             result["guide_count"], result["object_count"]), (80, 1876, 2, 118),
        )
        self.assertEqual(result["switch"], self.receipt["switch"])
        self.assertEqual(result["crossing"], self.receipt["crossing"])
        preview = self.controller.preview_b8_heel_and_closure_chairs
        preview.assert_called_once_with(
            "B8", self.folder, crossing_model=crossing, switch_model=switch,
        )
        self.assert_restored()

    def test_switch_readback_rejects_a_missing_group_gap_before_saving(self):
        self.add_switch_receipt()
        self.receipt["switch"]["minimum_longitudinal_gap_mm"] = 0.0
        with self.assertRaisesRegex(AssertionError, "B8 switch.*clearance"):
            self.run_readback(crossing_model=self.folder / "crossing.FCStd",
                              switch_model=self.folder / "switch.FCStd")
        self.assertFalse(self.target.exists())
        self.app.openDocument.assert_not_called()
        self.assert_restored()


if __name__ == "__main__":
    unittest.main()
