#!/usr/bin/env python3
"""Verify the optional normal B8 turnout rail ends from source evidence."""

from decimal import Decimal, localcontext
import hashlib
import json
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tests"))

from tracktemplate.compatibility.transition_workflow import (  # noqa: E402
    ModularTransitionWorkflowSession,
)
from tracktemplate.domain.rea_turnout import (  # noqa: E402
    ReaExitSleeperProfile, ReaTurnoutSpecification,
)
from validate_phase9b_rea_bc_consumers import (  # noqa: E402
    host, railway_module,
)


PROFILE_ID = "templot-556b-b8-normal-free-end"
SOURCE_ARCHIVE_SHA256 = (
    "2faddc9c1bc0ab3a60553f8a9ab14b9e04d7a14608f3404259cbf262f7309cf3"
)
SOURCE_FIXTURE = ROOT / "tests/fixtures/phase9b-rea-bc-source.json"
SOURCE_FIXTURE_SHA256 = (
    "d8c356a8cd84be1de0f6535abc09090a12dd82ecbb6083bd3ca65e19f43694f4"
)
MAIN_STOCK = "main-side stock rail"
POINT = "vee point rail"
STOCK = "turnout-side stock rail"
SPLICE = "vee splice rail"


def source_endpoints(fixture):
    """Calculate B8 face ends from pinned source anchors in toe-local mm."""
    dimensions = next(
        row["dimensions"] for row in fixture["cases"]
        if row["switch"] == "B" and Decimal(row["crossing_ratio"]) == 8
    )
    with localcontext() as context:
        context.prec = 60
        inch = Decimal(1) / 3
        gauge, width = Decimal("16.5"), Decimal("2.75") * inch
        sin_crossing = 1 / Decimal(65).sqrt()
        cos_crossing = 8 / Decimal(65).sqrt()
        sin_half = ((1 - cos_crossing) / 2).sqrt()
        tan_half = sin_crossing / (1 + cos_crossing)
        fine = Decimal(dimensions["fine_point_x"])
        blunt = Decimal(dimensions["blunt_nose_x"])
        # math_unit.pas:3598–3623, 3983–3995. B8 has six vee timbers.
        vee = Decimal("166.5") * inch
        joint = blunt + vee
        end = joint + Decimal("38.5") * inch
        # math_unit.pas:4061–4063, 4079–4080. Use rendered ends.
        splice = blunt + vee * cos_crossing + 6 * inch
        stock = splice - gauge * sin_crossing
        stock_outer = stock - width * sin_crossing
        splice_outer = splice + width * sin_crossing
        # math_unit.pas:3845–3848, 9146–9172. Subtract gauge/2
        # to convert from the source datum to the mid-gauge frame.
        splice_start = blunt - Decimal("0.75") * inch * sin_half
        outer_start = fine + width / tan_half
        endpoints = {
            MAIN_STOCK + " gauge face": (end, -gauge / 2),
            MAIN_STOCK + " outer face": (end, -gauge / 2 - width),
            POINT + " gauge face": (end, gauge / 2),
            POINT + " outer face": (end, gauge / 2 + width),
            STOCK + " gauge face": (
                stock, gauge / 2 + (stock - fine) / 8
                + gauge / cos_crossing,
            ),
            STOCK + " outer face": (
                stock_outer, gauge / 2 + (stock_outer - fine) / 8
                + (gauge + width) / cos_crossing,
            ),
            SPLICE + " gauge face": (
                splice, gauge / 2 + (blunt - fine + splice - splice_start) / 8,
            ),
            SPLICE + " outer face": (
                splice_outer, gauge / 2 + width
                + (splice_outer - outer_start) / 8,
            ),
        }
        # Historical module extent and projected stock endpoints.
        legacy_end = joint + 60 * inch
        legacy = {name: float(legacy_end) for name in endpoints}
        legacy[STOCK + " gauge face"] = float(
            legacy_end - gauge * sin_crossing,
        )
        legacy[STOCK + " outer face"] = float(
            legacy_end - (gauge + width) * sin_crossing,
        )
        return {
            "endpoints": {
                name: (float(x), float(y))
                for name, (x, y) in endpoints.items()
            },
            "end": float(end),
            "legacy_ends": legacy,
            "exit_stations": (float(joint + 12 * inch), float(end)),
        }


class B8RailEndTests(unittest.TestCase):
    """Check source cuts, mapping and unchanged opt-out results."""

    @classmethod
    def setUpClass(cls):
        cls.module = railway_module()

    def setUp(self):
        raw = SOURCE_FIXTURE.read_bytes()
        digest = hashlib.sha256(raw).hexdigest()
        self.assertEqual(digest, SOURCE_FIXTURE_SHA256)
        self.expected = source_endpoints(json.loads(raw))
        self.session = object.__new__(ModularTransitionWorkflowSession)
        self.session._host = SimpleNamespace(module=self.module)
        self.binding_checks = []
        self.session._validate_binding = lambda: self.binding_checks.append(1)
        self.doc = SimpleNamespace(turnouts=[], crossovers=[])

    def turnout(self, *, source_host=None, toe=2000, hand=None,
                orientation=None, specification=None, **options):
        return self.session.prepare_rea_turnout_geometry(
            self.doc, source_host or host(self.module), toe,
            hand or self.module.TURNOUT_HAND_LEFT,
            orientation or self.module.TURNOUT_ORIENTATION_FACING,
            specification or ReaTurnoutSpecification("B", 8),
            **options,
        )

    def assert_legacy_endpoints(self, result):
        self.assertNotIn("rail_end_profile", result)
        rails = {rail["name"]: rail for rail in result["rails"]}
        for name, x in self.expected["legacy_ends"].items():
            self.assertAlmostEqual(rails[name]["local_points"][-1][0], x, 8)

    def test_selected_source_ends_and_mapped_rail_faces(self):
        source_host = host(self.module, offset=23)
        before = self.turnout(source_host=source_host)
        selected = self.turnout(
            source_host=source_host, rail_end_profile=PROFILE_ID,
        )
        self.assertEqual(self.binding_checks, [1, 1])
        profile = selected["rail_end_profile"]
        self.assertEqual(profile["profile_id"], PROFILE_ID)
        self.assertEqual(profile["source_archive_sha256"],
                         SOURCE_ARCHIVE_SHA256)
        self.assertAlmostEqual(profile["free_end_x_mm"],
                               self.expected["end"], 9)
        self.assertEqual(selected["status"], "transient-only")
        self.assertNotIn("config", selected)
        self.assertEqual(selected["source_specification"],
                         before["source_specification"])
        self.assertEqual(selected["timbers"], before["timbers"])
        for field in ("dimensions", "mapping", "host_station_interval"):
            self.assertEqual(selected[field], before[field])

        expected = self.expected["endpoints"]
        self.assertEqual(set(profile["face_end_x_mm"]), set(expected))
        self.assertEqual([row["name"] for row in selected["rails"]],
                         [row["name"] for row in before["rails"]])
        for rail, prior in zip(
            selected["rails"], before["rails"], strict=True,
        ):
            name = rail["name"]
            with self.subTest(rail=name):
                if name not in expected:
                    self.assertEqual(rail, prior)
                    continue
                x, y = expected[name]
                self.assertAlmostEqual(profile["face_end_x_mm"][name], x, 8)
                self.assertAlmostEqual(rail["local_points"][-1][0], x, 8)
                self.assertAlmostEqual(rail["local_points"][-1][1], y, 8)
                self.assertAlmostEqual(rail["points"][-1].x, 2000 + x, 8)
                self.assertAlmostEqual(rail["points"][-1].y, 23 + y, 8)
                self.assertLessEqual(max(p[0] for p in rail["local_points"]),
                                     x + 1e-8)
                self.assertEqual(
                    rail["local_points"][:-1],
                    prior["local_points"][:len(rail["local_points"]) - 1],
                )
        self.assertEqual(vars(self.doc), {"turnouts": [], "crossovers": []})

    def test_reversed_straight_host_mapping_keeps_source_local_ends(self):
        selected = self.turnout(
            source_host=host(self.module, offset=23),
            hand=self.module.TURNOUT_HAND_RIGHT,
            orientation=self.module.TURNOUT_ORIENTATION_TRAILING,
            rail_end_profile=PROFILE_ID,
        )
        for rail in selected["rails"]:
            name = rail["name"]
            if name in self.expected["endpoints"]:
                x, y = self.expected["endpoints"][name]
                self.assertAlmostEqual(rail["points"][-1].x, 2000 - x, 8)
                self.assertAlmostEqual(rail["points"][-1].y, 23 + y, 8)

    def test_exit_sleepers_keep_stations_when_rail_profile_is_selected(self):
        profile = ReaExitSleeperProfile("templot-556b-00-D0GAF-32mm-full-exit")
        selected = self.turnout(rail_end_profile=PROFILE_ID)
        both = self.turnout(
            rail_end_profile=PROFILE_ID, exit_sleeper_profile=profile,
        )
        self.assertEqual(both["rails"], selected["rails"])
        self.assertEqual(both["timbers"][:-2], selected["timbers"])
        for name, x, timber in zip(
            ("E1", "E2"), self.expected["exit_stations"],
            both["timbers"][-2:], strict=True,
        ):
            self.assertEqual(timber["identifier"], name)
            self.assertAlmostEqual(timber["x"], x, 9)
            self.assertEqual(timber["length"], 32.0)
        self.assertEqual(both["exit_sleeper_profile"], profile.to_record())

    def test_omitted_profile_preserves_turnout_and_crossover_defaults(self):
        before = self.turnout()
        self.turnout(rail_end_profile=PROFILE_ID)
        self.assertEqual(before, self.turnout(rail_end_profile=None))
        self.assert_legacy_endpoints(before)
        arguments = (
            self.doc, host(self.module),
            host(self.module, offset=50, name="HostB"), 2000,
            ReaTurnoutSpecification("B", 8),
        )
        default = self.session.prepare_rea_crossover_geometry(*arguments)
        self.assert_legacy_endpoints(default["turnout_a"])
        self.assert_legacy_endpoints(default["turnout_b"])
        with self.assertRaises(TypeError):
            self.session.prepare_rea_crossover_geometry(
                *arguments, rail_end_profile=PROFILE_ID,
            )
        self.assertEqual(
            default, self.session.prepare_rea_crossover_geometry(*arguments),
        )

    def test_unsupported_scope_and_host_end_overrun_refuse(self):
        for profile in ("unknown", "", False, {"profile_id": PROFILE_ID}):
            with self.subTest(profile=profile), self.assertRaises(ValueError):
                self.turnout(rail_end_profile=profile)
        for size, ratio in (("B", 7.99), ("C", 8), ("C", 10)):
            with self.subTest(size=size, ratio=ratio):
                with self.assertRaises(ValueError):
                    self.turnout(rail_end_profile=PROFILE_ID, specification=(
                        ReaTurnoutSpecification(size, ratio)
                    ))
        for curvature in (-1 / 3000, 1 / 3000):
            with self.subTest(curvature=curvature):
                with self.assertRaises(ValueError):
                    self.turnout(
                        rail_end_profile=PROFILE_ID,
                        source_host=host(self.module, curvature=curvature),
                    )
        # A short bend can stay within the overall straightness tolerance.
        bent = host(self.module)
        end = 2000 + self.expected["end"]
        bent.alignment["points"] = [
            SimpleNamespace(x=x, y=y) for x, y in (
                (0, 0), (end - 2e-7, 0), (end + 2e-7, 9e-8), (5000, 0),
            )
        ]
        with self.assertRaisesRegex(ValueError, "requires a straight host"):
            self.turnout(rail_end_profile=PROFILE_ID, source_host=bent)
        envelope_end = self.expected["legacy_ends"][MAIN_STOCK + " gauge face"]
        with self.assertRaisesRegex(ValueError, "outside the host interval"):
            self.turnout(rail_end_profile=PROFILE_ID,
                         toe=5000 - envelope_end + 0.01)
        self.assertEqual(vars(self.doc), {"turnouts": [], "crossovers": []})


if __name__ == "__main__":
    result = unittest.TextTestRunner(verbosity=2).run(
        unittest.defaultTestLoader.loadTestsFromTestCase(B8RailEndTests),
    )
    if result.wasSuccessful() and result.testsRun == 5 and not result.skipped:
        print("REA normal B8 turnout rail-end profile passed")
    raise SystemExit(not result.wasSuccessful())
