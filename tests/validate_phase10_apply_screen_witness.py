"""Offline checks for the PR #50 screen observer and its failure boundaries."""

from contextlib import contextmanager
from pathlib import Path
import sys
from types import SimpleNamespace as NS
from unittest import TestCase, main

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from tests.phase10_apply_screen_witness import (  # noqa: E402
    ENTRY_ID, EXIT_ID, ScreenWitness, WitnessUnavailable,
)


class Point:
    def __init__(self, x, y):
        self._x, self._y = x, y

    def x(self):
        return self._x

    def y(self):
        return self._y


class Rect:
    def __init__(self, x, y, width, height):
        self.value = x, y, width, height

    def getRect(self):
        return self.value


class Signal:
    def __init__(self):
        self.callbacks = []

    def connect(self, callback):
        self.callbacks.append(callback)

    def disconnect(self, callback):
        self.callbacks.remove(callback)

    def emit(self):
        for callback in tuple(self.callbacks):
            callback()


class Button:
    def __init__(self):
        self.filters = []

    def installEventFilter(self, event_filter):
        self.filters.append(event_filter)

    def removeEventFilter(self, event_filter):
        self.filters.remove(event_filter)

    def press(self, button=1, watched=None):
        event = NS(type=lambda: 2, button=lambda: button)
        return [observer.eventFilter(watched or self, event) for observer in self.filters]


class Viewport:
    def __init__(self):
        self.frameSwapped = Signal()

    def isVisible(self):
        return True

    def devicePixelRatioF(self):
        return 1.0

    def width(self):
        return 140

    def height(self):
        return 120

    def mapToGlobal(self, point):
        return Point(10 + point.x(), 10 + point.y())


class Screen:
    def __init__(self):
        self.reads = []
        self.visible_lines = (99,)

    def devicePixelRatio(self):
        return 1.0

    def geometry(self):
        return Rect(0, 0, 200, 150)

    def grabWindow(self, window, left, top, width, height):
        self.reads.append((window, left, top, width, height))

        def color(x, y):
            if not (0 <= x < width and 0 <= y < height):
                raise AssertionError("sample outside crop")
            on_line = any(abs(top + y - line) <= 3 for line in self.visible_lines)
            return NS(red=lambda: 239 if on_line else 15, blue=lambda: 15, green=lambda: 15)

        image = NS(
            pixelColor=color, isNull=lambda: False, width=lambda: width, height=lambda: height,
            devicePixelRatio=lambda: 1.0,
        )
        return NS(toImage=lambda: image)


def state(identity, length):
    return NS(intent=NS(transition_id=identity), analysis=NS(transition_length_mm=length))


def artifact(signature, y):
    points = [NS(x_mm=20 + 2 * index, y_mm=y) for index in range(33)]
    return NS(source_signature=signature, payload=NS(polylines=[NS(points=points)]))


def record(initial_state, initial_artifact):
    preview = NS(source_signature=initial_artifact.source_signature)
    coordinator = NS(cache=NS(artifact=lambda name: initial_artifact), specification=NS())
    return {
        "initial_state": initial_state,
        "initial_artifact": initial_artifact,
        "view_offset_mm": (0, 0),
        "object": NS(state=initial_state, ViewObject=NS(Proxy=preview, Visibility=True)),
        "coordinator": coordinator,
        "proxy": preview,
    }


class Fixture:
    def __init__(self):
        self.old = state(EXIT_ID, 420.0)
        self.new = state(EXIT_ID, 360.0)
        self.old_artifact = artifact("old", 30)
        self.new_artifact = artifact("new", 70)
        self.target = record(self.old, self.old_artifact)
        self.entry = record(state(ENTRY_ID, 300.0), artifact("entry", 10))
        self.document = object()
        self.viewport = Viewport()
        self.screen = Screen()
        self.button = Button()
        self.camera = "camera"
        self.events = []
        view_widget = NS(isVisible=lambda: True, findChildren=lambda kind: [self.viewport])
        subwindow = NS(isVisible=lambda: True, widget=lambda: view_widget)
        area = NS(activeSubWindow=lambda: subwindow)
        self.window = NS(findChild=lambda kind: area)
        self.overlays = [self.window]
        self.application = NS(
            screens=lambda: [self.screen],
            platformName=lambda: "xcb",
            topLevelWidgets=lambda: self.overlays,
        )
        self.view = NS(
            getSize=lambda: (140, 120),
            getCamera=lambda: self.camera,
            getPointOnViewport=lambda point: point[:2],
        )
        self.editing = NS(
            _OpenGLWidget=Viewport,
            Gui=NS(activeDocument=lambda: NS(Document=self.document),
                   getMainWindow=lambda: self.window),
            App=NS(ActiveDocument=self.document, Vector=lambda *point: point),
            QtWidgets=NS(QApplication=self.application, QMdiArea=object),
            QtCore=NS(QPoint=Point, QObject=object, QEvent=NS(Type=NS(MouseButtonPress=2)),
                      Qt=NS(MouseButton=NS(LeftButton=1))),
            api=NS(regenerate_transition_preview=lambda *_args: self.new_artifact,
                   TransitionDerivedCache=object),
            adapter=NS(read_transition_object=lambda obj: obj.state),
            workload=NS(state_for_end=lambda *_args: self.new),
            EDITED_EXIT_TRANSITION_LENGTH_MM=360.0,
        )

    def build(self):
        return ScreenWitness(
            self.editing, self.document, self.view, (self.entry, self.target), self.target,
        )

    def set_revised_state(self):
        self.target["object"].state = self.new
        self.target["proxy"].source_signature = self.new_artifact.source_signature
        self.target["coordinator"].cache.artifact = lambda name: self.new_artifact

    @contextmanager
    def listen(self, witness):
        with witness.listen(
            self.button, lambda: self.events.append("apply"), lambda: self.events.append("swap")
        ):
            yield

    def revise(self, witness, swap=True):
        with self.listen(witness):
            self.button.press()
            self.set_revised_state()
            self.screen.visible_lines = (59,)
            if swap:
                self.viewport.frameSwapped.emit()


class ScreenWitnessTests(TestCase):
    def test_revised_root_pixels_and_current_signature_after_clean_disconnect(self):
        fixture = Fixture()
        fixture.new.analysis.transition_length_mm = 359.9999999962357
        witness = fixture.build()
        self.assertEqual(len(fixture.screen.reads), 1)
        fixture.revise(witness)
        self.assertEqual(fixture.events, ["apply", "swap"])
        self.assertEqual(fixture.button.filters, [])
        self.assertEqual(fixture.viewport.frameSwapped.callbacks, [])
        result = witness.after(fixture.new)
        self.assertGreaterEqual(witness.before["old_red_pixels"], 3)
        self.assertEqual(witness.before["revised_red_pixels"], 0)
        self.assertEqual(result["old_red_pixels"], 0)
        self.assertGreaterEqual(result["revised_red_pixels"], 3)
        self.assertEqual(result["revised_signature"], "new")
        self.assertEqual(result["revised_swaps"], 1)
        self.assertEqual(result["transition_length_mm"], 359.9999999962357)
        self.assertEqual(len(fixture.screen.reads), 2)
        self.assertEqual(fixture.screen.reads[0], fixture.screen.reads[1])
        self.assertEqual(fixture.screen.reads[0][0], 0)
        with self.assertRaisesRegex(WitnessUnavailable, "duplicate-after-screen-read"):
            witness.after(fixture.new)
        self.assertEqual(len(fixture.screen.reads), 2)

    def test_revised_length_outside_observation_tolerance_blocks_screen_read(self):
        fixture = Fixture()
        fixture.new.analysis.transition_length_mm = 360.00000002
        witness = fixture.build()
        fixture.revise(witness)
        with self.assertRaisesRegex(WitnessUnavailable, "revised-state-unconfirmed"):
            witness.after(fixture.new)
        self.assertEqual(len(fixture.screen.reads), 1)

    def test_stale_and_preclick_swaps_cannot_set_the_revised_swap_count(self):
        fixture = Fixture()
        witness = fixture.build()
        with fixture.listen(witness):
            fixture.viewport.frameSwapped.emit()
            self.assertEqual(fixture.button.press(button=4), [False])
            self.assertEqual(fixture.button.press(watched=object()), [False])
            self.assertEqual(fixture.button.press(), [False])
            fixture.viewport.frameSwapped.emit()
            fixture.set_revised_state()
            fixture.screen.visible_lines = (59,)
        self.assertEqual(fixture.events, ["swap", "apply", "swap"])
        with self.assertRaisesRegex(WitnessUnavailable, "revised-swap-unconfirmed"):
            witness.after(fixture.new)
        self.assertEqual(len(fixture.screen.reads), 1)

    def test_both_visible_paths_are_not_an_updated_exit_witness(self):
        fixture = Fixture()
        witness = fixture.build()
        fixture.revise(witness)
        fixture.screen.visible_lines = (99, 59)
        with self.assertRaisesRegex(WitnessUnavailable, "revised-exit-pixels-unconfirmed"):
            witness.after(fixture.new)
        self.assertEqual(len(fixture.screen.reads), 2)

    def test_stale_pixels_are_unconfirmed_even_with_revised_state_and_swap(self):
        fixture = Fixture()
        witness = fixture.build()
        fixture.revise(witness)
        fixture.screen.visible_lines = (99,)
        with self.assertRaisesRegex(WitnessUnavailable, "revised-exit-pixels-unconfirmed"):
            witness.after(fixture.new)

    def test_pose_drift_refuses_the_second_screen_read(self):
        fixture = Fixture()
        witness = fixture.build()
        fixture.revise(witness)
        fixture.camera = "changed"
        with self.assertRaisesRegex(WitnessUnavailable, "viewport-pose-changed"):
            witness.after(fixture.new)
        self.assertEqual(len(fixture.screen.reads), 1)

    def test_overlap_refuses_the_second_screen_read(self):
        fixture = Fixture()
        witness = fixture.build()
        fixture.revise(witness)
        x, y = witness.before["revised_center"]
        fixture.overlays.append(NS(isVisible=lambda: True,
                                   frameGeometry=lambda: Rect(x, y, 1, 1)))
        with self.assertRaisesRegex(WitnessUnavailable, "screen-witness-occluded"):
            witness.after(fixture.new)
        self.assertEqual(len(fixture.screen.reads), 1)

    def test_initial_witness_refuses_existing_revised_color(self):
        fixture = Fixture()
        fixture.screen.visible_lines = (99, 59)
        with self.assertRaisesRegex(WitnessUnavailable, "initial-exit-pixels-unconfirmed"):
            fixture.build()

    def test_unseparated_geometry_is_incomplete_before_screen_read(self):
        fixture = Fixture()
        fixture.new_artifact = artifact("new", 33)
        with self.assertRaisesRegex(WitnessUnavailable, "no-separated-screen-witness"):
            fixture.build()
        self.assertEqual(fixture.screen.reads, [])

    def test_clean_disconnect_when_original_edit_raises(self):
        fixture = Fixture()
        witness = fixture.build()
        with self.assertRaisesRegex(RuntimeError, "retained edit failure"):
            with fixture.listen(witness):
                fixture.button.press()
                raise RuntimeError("retained edit failure")
        self.assertEqual(fixture.button.filters, [])
        self.assertEqual(fixture.viewport.frameSwapped.callbacks, [])

    def test_disconnect_error_leaves_callbacks_inert_and_witness_incomplete(self):
        fixture = Fixture()
        witness = fixture.build()
        fixture.viewport.frameSwapped.disconnect = lambda _callback: False
        fixture.revise(witness)
        self.assertEqual(fixture.button.filters, [])
        self.assertEqual(len(fixture.viewport.frameSwapped.callbacks), 1)
        fixture.viewport.frameSwapped.emit()
        self.assertEqual(fixture.events, ["apply", "swap"])
        with self.assertRaisesRegex(WitnessUnavailable, "observer-cleanup-failed"):
            witness.after(fixture.new)
        self.assertEqual(len(fixture.screen.reads), 1)

    def test_filter_teardown_error_does_not_mask_retained_edit_failure(self):
        fixture = Fixture()
        witness = fixture.build()

        def invalid_wrapper(_observer):
            raise RuntimeError("deleted button wrapper")

        fixture.button.removeEventFilter = invalid_wrapper
        with self.assertRaisesRegex(RuntimeError, "retained edit failure"):
            with fixture.listen(witness):
                fixture.button.press()
                raise RuntimeError("retained edit failure")
        self.assertEqual(fixture.viewport.frameSwapped.callbacks, [])
        self.assertEqual(fixture.button.press(), [False])
        self.assertEqual(fixture.events, ["apply"])


if __name__ == "__main__":
    main()
