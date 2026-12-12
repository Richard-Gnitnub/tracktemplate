"""Find a visible FreeCAD model-tree row for a guarded GUI check."""

from time import monotonic


_LOOKUP_LIMIT_SECONDS = 1
_POLL_INTERVAL_MS = 50
_ROW_ERROR = "Expected one cutting profile row in the visible model tree"


def _visible_root(item):
    while not item.isHidden():
        parent = item.parent()
        if parent is None:
            return item
        item = parent
    return None


def _sample(window, widget_type, match, document_label, name, label):
    trees = window.findChildren(widget_type)
    eligible = [tree for tree in trees
                if tree.isVisible() and tree.isEnabled()]
    roots = []
    candidates = []
    named_rows = 0
    for tree in eligible:
        document_rows = [tree.topLevelItem(i)
                         for i in range(tree.topLevelItemCount())]
        document_rows = [
            row for row in document_rows
            if not row.isHidden() and row.text(0) == document_label
        ]
        roots.extend((tree, row) for row in document_rows)
        if not document_rows:
            continue
        for row in tree.findItems(name, match, 2):
            named_rows += 1
            root = _visible_root(row)
            if (row.text(0) == label and row.text(2) == name
                    and any(root is doc for doc in document_rows)):
                candidates.append((tree, row, root))

    counts = {
        "trees": len(trees),
        "eligible_trees": len(eligible),
        "document_roots": len(roots),
        "named_rows": named_rows,
        "eligible_rows": len(candidates),
    }
    return roots, candidates, counts


def _reveal_parent_path(tree, parent, names, observations):
    # FreeCAD can defer the children of a collapsed group until it expands.
    for depth in range(len(names) + 1):
        if not parent.isExpanded():
            tree.expandItem(parent)
            observations["expanded_depths"].append(depth)
        if depth == len(names):
            return
        children = [parent.child(i) for i in range(parent.childCount())]
        matches = [child for child in children
                   if child.text(2) == names[depth] and not child.isHidden()]
        if len(matches) > 1:
            raise RuntimeError(f"{_ROW_ERROR}; ambiguous parent path")
        if not matches:
            return
        parent, = matches


def wait_for_model_tree_row(window, qt_core, qt_widgets, qt_test, *,
                            document_label, object_name, object_label,
                            parent_names, observations,
                            lookup_limit_seconds=None):
    """Return the tree, visible row and its document root without selecting.

    Keep the document-root wrapper alive while using the row. PySide links
    descendant wrappers to their parents while inspecting the ancestry.
    An explicit limit records sample and wait times in seconds from the
    start of the lookup.
    """
    timing = None
    limit = _LOOKUP_LIMIT_SECONDS
    if lookup_limit_seconds is not None:
        try:
            limit = float(lookup_limit_seconds)
        except (TypeError, ValueError, OverflowError) as error:
            raise ValueError("Expected a finite positive lookup limit") from error
        if not 0 < limit < float("inf"):
            raise ValueError("Expected a finite positive lookup limit")
        timing = {"lookup_limit_seconds": limit, "samples": [], "waits": []}
        observations["timing"] = timing

    started = monotonic()
    deadline = started + limit
    flags = qt_core.Qt.MatchFlag
    match = flags.MatchExactly | flags.MatchRecursive
    observations.update(sample_count=0, expanded_depths=[])
    while True:
        sample_started = monotonic() if timing is not None else None
        try:
            roots, candidates, counts = _sample(
                window, qt_widgets.QTreeWidget, match, document_label,
                object_name, object_label,
            )
        finally:
            if timing is not None:
                timing["samples"].append({
                    "start_seconds": sample_started - started,
                    "elapsed_seconds": monotonic() - sample_started,
                })
        if observations["sample_count"] == 0:
            observations["initial"] = counts
        observations["final"] = counts
        observations["sample_count"] += 1

        if len(candidates) > 1 or len(roots) > 1:
            raise RuntimeError(f"{_ROW_ERROR}; ambiguous row or document")
        if candidates and monotonic() <= deadline:
            return candidates[0]
        if (observations["sample_count"] > 1 and roots
                and monotonic() < deadline):
            (tree, root), = roots
            _reveal_parent_path(tree, root, parent_names, observations)

        remaining = deadline - monotonic()
        wait_ms = int(min(_POLL_INTERVAL_MS / 1000, remaining) * 1000)
        if wait_ms <= 0:
            raise RuntimeError(f"{_ROW_ERROR}; lookup timed out")
        wait_started = monotonic() if timing is not None else None
        try:
            qt_test.QTest.qWait(wait_ms)
        finally:
            if timing is not None:
                timing["waits"].append({
                    "start_seconds": wait_started - started,
                    "elapsed_seconds": monotonic() - wait_started,
                    "requested_ms": wait_ms,
                })
