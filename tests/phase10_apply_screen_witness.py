"""Read the existing xcb screen for one PR #50 Exit edit.

FreeCAD and Qt objects come from the existing fixture. The observer reads
root-window pixels and does not request a repaint or add an event drain.
"""

from contextlib import contextmanager
from math import hypot

from tools.phase10_apply_diagnostic_evidence import exit_length_matches


EXIT_ID = "SET-001/curve-track/2/transition/exit"
ENTRY_ID = "SET-001/curve-track/2/transition/entry"
SAMPLE_RADIUS = 1
# The fixture uses an 8 px Exit stroke. Keep the sample square outside the
# competing stroke, allowing for antialiasing and projection/pixel rounding.
STROKE_CLEARANCE = 8
MAX_CAPTURE_PIXELS = 16_384
OBSERVER_API_ERRORS = (AttributeError, RuntimeError, TypeError, ValueError)


class WitnessUnavailable(RuntimeError):
    """Report an incomplete observation with a fixed diagnostic code."""

    def __init__(self, code):
        self.code = code
        super().__init__(code)


def _require(condition, code):
    if not condition:
        raise WitnessUnavailable(code)


def _segment_distance(point, start, finish):
    dx, dy = finish[0] - start[0], finish[1] - start[1]
    length_squared = dx * dx + dy * dy
    if length_squared == 0:
        return hypot(point[0] - start[0], point[1] - start[1])
    fraction = ((point[0] - start[0]) * dx + (point[1] - start[1]) * dy)
    fraction = min(1.0, max(0.0, fraction / length_squared))
    return hypot(
        point[0] - start[0] - fraction * dx,
        point[1] - start[1] - fraction * dy,
    )


def _overlap(first, second):
    x1, y1, w1, h1 = first
    x2, y2, w2, h2 = second
    return x1 < x2 + w2 and x2 < x1 + w1 and y1 < y2 + h2 and y2 < y1 + h1


def _patch(center):
    x, y = center
    size = 2 * SAMPLE_RADIUS + 1
    return x - SAMPLE_RADIUS, y - SAMPLE_RADIUS, size, size


def _candidates(line, other_lines, viewport, occlusions):
    """Return the fixed segment midpoints with sufficient projected clearance."""
    x0, y0, width, height = viewport
    candidates = []
    for start, finish in zip(line, line[1:]):
        if start == finish:
            continue
        x, y = center = tuple(round((a + b) / 2) for a, b in zip(start, finish))
        if min(x - x0, y - y0, x0 + width - x - 1, y0 + height - y - 1) < STROKE_CLEARANCE:
            continue
        if any(_overlap(_patch(center), rect) for rect in occlusions):
            continue
        clearance = min(
            _segment_distance(center, left, right)
            for other in other_lines for left, right in zip(other, other[1:])
        )
        if clearance >= STROKE_CLEARANCE:
            candidates.append((clearance, center))
    return sorted(candidates, reverse=True)


def _coverage(line_before, line_after, entry, viewport, occlusions):
    old_options = _candidates(line_before, (line_after, entry), viewport, occlusions)
    new_options = _candidates(line_after, (line_before, entry), viewport, occlusions)
    for _, old in old_options:
        for _, new in new_options:
            old_patch, new_patch = _patch(old), _patch(new)
            if _overlap(old_patch, new_patch):
                continue
            left = min(old_patch[0], new_patch[0])
            top = min(old_patch[1], new_patch[1])
            width = max(old_patch[0], new_patch[0]) + old_patch[2] - left
            height = max(old_patch[1], new_patch[1]) + old_patch[3] - top
            if width * height <= MAX_CAPTURE_PIXELS:
                return old, new, (left, top, width, height)
    raise WitnessUnavailable("no-separated-screen-witness")


def _red_count(image, center, crop):
    left, top, width, height = _patch(center)
    count = 0
    for y in range(top - crop[1], top - crop[1] + height):
        for x in range(left - crop[0], left - crop[0] + width):
            color = image.pixelColor(x, y)
            red = color.red()
            if red >= 160 and red >= 2 * color.green() and red >= 2 * color.blue():
                count += 1
    return count


class ScreenWitness:
    """Bracket an observed post-edit Exit frame with two root-screen reads."""

    def __init__(self, editing, document, view, records, target):
        self._editing = editing
        self._document = document
        self._view = view
        self._target = target
        self._application = editing.QtWidgets.QApplication
        self._window = editing.Gui.getMainWindow()
        self._area = self._window.findChild(editing.QtWidgets.QMdiArea)
        self._subwindow = None if self._area is None else self._area.activeSubWindow()
        _require(self._subwindow is not None, "no-active-viewport")
        widgets = self._viewport_widgets()
        _require(len(widgets) == 1, "no-unique-visible-viewport")
        self._widget = widgets[0]
        screens = self._application.screens()
        _require(
            self._application.platformName() == "xcb" and len(screens) == 1,
            "unsupported-screen-platform",
        )
        self._screen = screens[0]
        self._screen_rect = tuple(self._screen.geometry().getRect())
        _require(self._screen_rect[:2] == (0, 0), "unsupported-screen-origin")
        self._viewport, self._camera = self._pose()
        _require(
            len(records) == 2
            and any(record is target for record in records)
            and target["initial_state"].intent.transition_id == EXIT_ID,
            "wrong-exit-fixture",
        )
        entry, = (record for record in records if record is not target)
        _require(
            entry["initial_state"].intent.transition_id == ENTRY_ID,
            "wrong-entry-fixture",
        )
        self._old = target["initial_artifact"]
        self._expected_state = editing.workload.state_for_end(
            "Exit", editing.EDITED_EXIT_TRANSITION_LENGTH_MM,
        )
        self._expected = editing.api.regenerate_transition_preview(
            editing.api.TransitionDerivedCache(),
            self._expected_state,
            target["coordinator"].specification,
        )
        _require(
            self._old.source_signature != self._expected.source_signature,
            "unchanged-preview-signature",
        )
        self._confirm_state(target["initial_state"], self._old)
        self._old_center, self._new_center, self._crop = _coverage(
            self._project(self._old, target),
            self._project(self._expected, target),
            self._project(entry["initial_artifact"], entry),
            self._viewport,
            self._occlusions(),
        )
        self._listened = False
        self._apply_count = 0
        self._revised_swaps = 0
        self._callback_failure = None
        self._after_attempted = False
        old_red, new_red = self._sample()
        _require(old_red >= 3 and new_red == 0, "initial-exit-pixels-unconfirmed")
        self.before = {
            "old_red_pixels": old_red,
            "revised_red_pixels": new_red,
            "old_signature": self._old.source_signature,
            "expected_revised_signature": self._expected.source_signature,
            "old_center": list(self._old_center),
            "revised_center": list(self._new_center),
            "crop": list(self._crop),
        }

    def _viewport_widgets(self):
        view_widget = self._subwindow.widget()
        _require(
            view_widget is not None and self._subwindow.isVisible()
            and view_widget.isVisible(),
            "no-visible-viewport",
        )
        kind = self._editing._OpenGLWidget
        widgets = list(view_widget.findChildren(kind))
        if isinstance(view_widget, kind):
            widgets.append(view_widget)
        return [widget for widget in widgets if widget.isVisible()]

    def _pose(self):
        active = self._editing.Gui.activeDocument()
        _require(
            self._editing.App.ActiveDocument is self._document
            and active is not None and active.Document is self._document
            and self._area.activeSubWindow() is self._subwindow
            and self._viewport_widgets() == [self._widget],
            "active-viewport-changed",
        )
        _require(
            self._widget.devicePixelRatioF() == 1.0
            and self._screen.devicePixelRatio() == 1.0
            and tuple(self._screen.geometry().getRect()) == self._screen_rect,
            "unsupported-screen-scale",
        )
        size = self._widget.width(), self._widget.height()
        _require(
            min(size) > 0 and tuple(self._view.getSize()) == size,
            "viewport-size-mismatch",
        )
        corner = self._widget.mapToGlobal(self._editing.QtCore.QPoint(0, 0))
        pose = corner.x(), corner.y(), *size
        _, _, screen_width, screen_height = self._screen_rect
        _require(
            pose[0] >= 0 and pose[1] >= 0 and pose[0] + size[0] <= screen_width
            and pose[1] + size[1] <= screen_height,
            "viewport-outside-screen",
        )
        return pose, self._view.getCamera()

    def _occlusions(self):
        return [
            tuple(widget.frameGeometry().getRect())
            for widget in self._application.topLevelWidgets()
            if widget is not self._window and widget.isVisible()
        ]

    def _project(self, artifact, record):
        polyline, = artifact.payload.polylines
        origin_x, origin_y, _, height = self._viewport
        offset_x, offset_y = record["view_offset_mm"]
        points = []
        for point in polyline.points:
            x, y = self._view.getPointOnViewport(
                self._editing.App.Vector(point.x_mm + offset_x, point.y_mm + offset_y, 0.0)
            )
            points.append((origin_x + int(x), origin_y + height - 1 - int(y)))
        _require(len(points) == 33, "wrong-preview-segment-count")
        return points

    def _confirm_state(self, state, artifact):
        record = self._target
        obj = record["object"]
        actual = self._editing.adapter.read_transition_object(obj)
        coordinator = record["coordinator"]
        current_artifact = coordinator.cache.artifact("preview")
        _require(
            actual == state and obj.ViewObject.Visibility
            and obj.ViewObject.Proxy is record["proxy"],
            "exit-state-unconfirmed",
        )
        _require(
            current_artifact is not None
            and current_artifact.source_signature == artifact.source_signature
            and current_artifact.payload == artifact.payload
            and record["proxy"].source_signature == artifact.source_signature,
            "exit-preview-unconfirmed",
        )

    def _confirm_screen(self):
        _require(self._pose() == (self._viewport, self._camera), "viewport-pose-changed")
        _require(
            not any(
                _overlap(_patch(center), rect)
                for center in (self._old_center, self._new_center)
                for rect in self._occlusions()
            ),
            "screen-witness-occluded",
        )

    def _sample(self):
        self._confirm_screen()
        image = self._screen.grabWindow(0, *self._crop).toImage()
        _require(
            not image.isNull() and image.devicePixelRatio() == 1.0
            and (image.width(), image.height()) == self._crop[2:],
            "screen-read-unavailable",
        )
        old_red = _red_count(image, self._old_center, self._crop)
        new_red = _red_count(image, self._new_center, self._crop)
        self._confirm_screen()
        return old_red, new_red

    @contextmanager
    def listen(self, button, on_apply, on_swap):
        """Passively observe the exact Apply click and one viewport's swaps."""
        _require(not self._listened, "duplicate-screen-listener")
        self._listened = True
        qt = self._editing.QtCore
        witness = self
        active = False

        class ApplyFilter(qt.QObject):
            def eventFilter(self, watched, event):
                try:
                    if (
                        active and watched is button
                        and event.type() == qt.QEvent.Type.MouseButtonPress
                        and event.button() == qt.Qt.MouseButton.LeftButton
                    ):
                        witness._apply_count += 1
                        on_apply()
                except OBSERVER_API_ERRORS:
                    witness._callback_failure = "apply-observer-failed"
                return False

        def swapped():
            if not active:
                return
            try:
                if (
                    self._apply_count == 1
                    and self._target["proxy"].source_signature == self._expected.source_signature
                ):
                    self._revised_swaps += 1
                on_swap()
            except OBSERVER_API_ERRORS:
                self._callback_failure = "swap-observer-failed"

        try:
            apply_filter = ApplyFilter()
            button.installEventFilter(apply_filter)
        except OBSERVER_API_ERRORS as error:
            raise WitnessUnavailable("apply-observer-unavailable") from error
        try:
            try:
                self._widget.frameSwapped.connect(swapped)
            except OBSERVER_API_ERRORS as error:
                raise WitnessUnavailable("swap-observer-unavailable") from error
            active = True
            try:
                yield
            finally:
                active = False
                try:
                    if self._widget.frameSwapped.disconnect(swapped) is False:
                        self._callback_failure = "observer-cleanup-failed"
                except OBSERVER_API_ERRORS:
                    self._callback_failure = "observer-cleanup-failed"
        finally:
            try:
                button.removeEventFilter(apply_filter)
            except OBSERVER_API_ERRORS:
                self._callback_failure = "observer-cleanup-failed"

    def after(self, state):
        """Read the screen once after a swap with the revised Exit signature."""
        _require(not self._after_attempted, "duplicate-after-screen-read")
        self._after_attempted = True
        _require(self._callback_failure is None, self._callback_failure)
        _require(self._apply_count == 1, "apply-click-unconfirmed")
        _require(self._revised_swaps > 0, "revised-swap-unconfirmed")
        _require(
            state == self._expected_state
            and exit_length_matches(state.analysis.transition_length_mm),
            "revised-state-unconfirmed",
        )
        self._confirm_state(state, self._expected)
        old_red, new_red = self._sample()
        self._confirm_state(state, self._expected)
        _require(old_red == 0 and new_red >= 3, "revised-exit-pixels-unconfirmed")
        return {
            "old_red_pixels": old_red,
            "revised_red_pixels": new_red,
            "revised_signature": self._expected.source_signature,
            "revised_swaps": self._revised_swaps,
            "transition_id": EXIT_ID,
            "transition_length_mm": state.analysis.transition_length_mm,
        }
