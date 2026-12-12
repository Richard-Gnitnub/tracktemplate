"""Check the guarded model-tree lookup with deterministic Qt doubles."""

from math import isclose
from pathlib import Path
import sys
from types import SimpleNamespace as NS
from unittest.mock import patch
from weakref import WeakValueDictionary


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from tools import freecad_model_tree_selection as selection  # noqa: E402


DOCUMENT = "Crossover"
NAME = "RailwayCrossoverIntegratedOutline_XO_001"
LABEL = "XO-001 Integrated Cutting Profile"
GROUPS = (
    "ModelRailwayCurve", "RailwayCrossover_XO_001",
    "RailwayCrossoverHostIntegration_XO_001",
)


class Item:
    def __init__(self, label, name="", *, hidden=False, expanded=True,
                 children=(), deferred=()):
        self.label = label
        self.name = name
        self.hidden = hidden
        self.expanded = expanded
        self.children = []
        self.deferred = deferred
        self.owner = None
        self.add_children(children)

    def add_children(self, children):
        for child in children:
            child.owner = self
            self.children.append(child)

    def text(self, column):
        return {0: self.label, 2: self.name}[column]

    def parent(self):
        return self.owner

    def isHidden(self):
        return self.hidden

    def isExpanded(self):
        return self.expanded

    def childCount(self):
        return len(self.children)

    def child(self, index):
        return self.children[index]


class Tree:
    def __init__(self, *roots, visible=True, enabled=True):
        self.roots = roots
        self.visible = visible
        self.enabled = enabled
        self.expansions = []

    def isVisible(self):
        return self.visible

    def isEnabled(self):
        return self.enabled

    def topLevelItemCount(self):
        return len(self.roots)

    def topLevelItem(self, index):
        return self.roots[index]

    def findItems(self, name, flags, column):
        assert flags == 64 and column == 2
        pending = list(self.roots)
        matches = []
        while pending:
            item = pending.pop()
            pending.extend(item.children)
            if item.text(column) == name:
                matches.append(item)
        return matches

    def expandItem(self, item):
        self.expansions.append(item)
        item.expanded = True
        item.add_children(item.deferred)
        item.deferred = ()


class BorrowedItem:
    """Model wrapper ownership separately from the native tree rows."""

    def __init__(self, tree, row):
        self.tree = tree
        self.row = row
        self.valid = True
        self.children = set()

    def _require_valid(self):
        if not self.valid:
            raise RuntimeError("Borrowed item wrapper was invalidated")

    def text(self, column):
        self._require_valid()
        return self.row.text(column)

    def isHidden(self):
        self._require_valid()
        return self.row.isHidden()

    def parent(self):
        self._require_valid()
        if self.row.owner is None:
            return None
        parent = self.tree.wrap(self.row.owner)
        parent.children.add(self)
        return parent

    def _invalidate(self):
        self.valid = False
        self._invalidate_children()

    def _invalidate_children(self):
        for child in self.children:
            child._invalidate()

    def __del__(self):
        self._invalidate_children()


class BorrowedItemTree(Tree):
    def __init__(self, *roots):
        super().__init__(*roots)
        self.wrappers = WeakValueDictionary()

    def wrap(self, row):
        wrapper = self.wrappers.get(row)
        if wrapper is None or not wrapper.valid:
            wrapper = BorrowedItem(self, row)
            self.wrappers[row] = wrapper
        return wrapper

    def topLevelItem(self, index):
        return self.wrap(super().topLevelItem(index))

    def findItems(self, name, flags, column):
        return [self.wrap(row) for row in
                super().findItems(name, flags, column)]


class Clock:
    def __init__(self, after_wait=None):
        self.elapsed_ms = 0
        self.waits = []
        self.after_wait = after_wait

    def monotonic(self):
        return self.elapsed_ms / 1000

    def wait(self, milliseconds):
        assert 0 < milliseconds <= 50
        self.waits.append(milliseconds)
        self.elapsed_ms += milliseconds
        if self.after_wait is not None:
            self.after_wait(self)


def lookup(trees, clock, observations, **options):
    qt_widgets = NS(QTreeWidget=Tree)
    qt_core = NS(Qt=NS(MatchFlag=NS(MatchExactly=0, MatchRecursive=64)))
    qt_test = NS(QTest=NS(qWait=clock.wait))
    window = NS(findChildren=lambda kind: [t for t in trees
                                          if isinstance(t, kind)])
    with patch.object(selection, "monotonic", clock.monotonic):
        return selection.wait_for_model_tree_row(
            window, qt_core, qt_widgets, qt_test, document_label=DOCUMENT,
            object_name=NAME, object_label=LABEL, parent_names=GROUPS,
            observations=observations, **options,
        )


def expect_failure(trees, clock, observations, reason, **options):
    try:
        lookup(trees, clock, observations, **options)
    except RuntimeError as error:
        assert str(error) == (
            "Expected one cutting profile row in the visible model tree; "
            + reason
        )
    else:
        raise AssertionError(f"Expected {reason}")


def prove_immediate_identity():
    target = Item(LABEL, NAME)
    root = Item(DOCUMENT, children=(target, Item(LABEL, "Other")))
    tree = Tree(root, Item("Other document", children=(Item(LABEL, NAME),)))
    clock = Clock()
    observed = {}
    assert lookup([tree], clock, observed) == (tree, target, root)
    assert clock.waits == tree.expansions == []
    assert observed["sample_count"] == 1
    assert observed["initial"] == observed["final"] == {
        "trees": 1, "eligible_trees": 1, "document_roots": 1,
        "named_rows": 2, "eligible_rows": 1,
    }


def prove_delayed_identity():
    target = Item(LABEL, NAME)
    root = Item(DOCUMENT)
    tree = Tree(root)

    def publish(clock):
        if clock.elapsed_ms == 100:
            root.add_children((target,))

    observed = {}
    clock = Clock(publish)
    assert lookup([tree], clock, observed) == (tree, target, root)
    assert clock.waits == [50, 50]
    assert observed["initial"]["eligible_rows"] == 0
    assert observed["final"]["eligible_rows"] == 1
    assert observed["expanded_depths"] == tree.expansions == []


def prove_lazy_groups():
    target = Item(LABEL, NAME)
    branch = target
    parents = []
    for name in reversed(GROUPS):
        branch = Item(name, name, expanded=False, deferred=(branch,))
        parents.insert(0, branch)
    unrelated = Item("Unrelated", "Other", expanded=False)
    root = Item(DOCUMENT, expanded=False, deferred=(branch, unrelated))
    tree = Tree(root)
    observed = {}
    assert lookup([tree], Clock(), observed) == (tree, target, root)
    assert tree.expansions == [root, *parents]
    assert observed["expanded_depths"] == [0, 1, 2, 3]
    assert observed["initial"]["eligible_rows"] == 0
    assert observed["final"]["eligible_rows"] == 1


def prove_parent_wrapper_lifetime():
    target = Item(LABEL, NAME)
    group = Item("Host integration", GROUPS[-1], children=(target,))
    root = Item(DOCUMENT, children=(group,))
    tree = BorrowedItemTree(root)
    clock = Clock()

    # Keeping only the former pair drops the parent wrapper chain.
    old_tree, old_row = lookup([tree], clock, {})[:2]
    assert old_tree is tree and not old_row.valid
    assert tree.roots[0].child(0).child(0) is target

    selected_tree, row, document_root = lookup([tree], clock, {})
    assert selected_tree is tree and row is not old_row
    assert document_root is tree.topLevelItem(0)
    assert row.text(2) == NAME
    assert row.parent().parent() is document_root
    assert clock.waits == []


def prove_ambiguity():
    targets = (Item(LABEL, NAME), Item(LABEL, NAME))
    tree = Tree(Item(DOCUMENT, children=targets))
    clock = Clock()
    observed = {}
    expect_failure([tree], clock, observed, "ambiguous row or document")
    assert observed["initial"]["eligible_rows"] == 2
    assert clock.waits == tree.expansions == []

    tree = Tree(Item(DOCUMENT, children=(Item(LABEL, NAME),)))
    other = Tree(Item(DOCUMENT))
    expect_failure([tree, other], clock, observed, "ambiguous row or document")
    assert observed["initial"]["document_roots"] == 2
    assert observed["initial"]["eligible_rows"] == 1

    group, *_ = GROUPS
    duplicate_groups = (Item(group, group), Item(group, group))
    tree = Tree(Item(DOCUMENT, children=duplicate_groups))
    expect_failure([tree], clock, observed, "ambiguous parent path")
    assert observed["expanded_depths"] == tree.expansions == []


def prove_rejection():
    hidden_row = Item(LABEL, NAME, hidden=True)
    hidden_group = Item("Hidden group", hidden=True,
                        children=(Item(LABEL, NAME),))
    invisible = Tree(Item(DOCUMENT, children=(Item(LABEL, NAME),)),
                     visible=False)
    disabled = Tree(Item(DOCUMENT, children=(Item(LABEL, NAME),)),
                    enabled=False)
    cases = (
        ([], 0, 0),
        ([invisible], 0, 0),
        ([disabled], 0, 0),
        ([Tree(Item("Other document", children=(Item(LABEL, NAME),)))], 1, 0),
        ([Tree(Item(DOCUMENT, children=(Item(LABEL, "WrongName"),)))], 1, 0),
        ([Tree(Item(DOCUMENT, children=(Item("Wrong label", NAME),)))], 1, 1),
        ([Tree(Item(DOCUMENT, children=(hidden_row,)))], 1, 1),
        ([Tree(Item(DOCUMENT, children=(hidden_group,)))], 1, 1),
    )
    for trees, eligible_trees, named_rows in cases:
        clock = Clock()
        observed = {}
        expect_failure(trees, clock, observed, "lookup timed out")
        assert 950 <= clock.elapsed_ms <= 1000
        assert observed["final"]["eligible_trees"] == eligible_trees
        assert observed["final"]["named_rows"] == named_rows
        assert observed["final"]["eligible_rows"] == 0

    root = Item(DOCUMENT)
    tree = Tree(root)

    def late(clock):
        clock.elapsed_ms = 1001
        root.add_children((Item(LABEL, NAME),))

    expect_failure([tree], Clock(late), {}, "lookup timed out")


def prove_measured_lookup_budget():
    cases = (
        (None, 1001, 1, "lookup timed out"),
        (5, 1001, 1, None),
        (5, 4999, 1, "lookup timed out"),
        (5, 1001, 2, "ambiguous row or document"),
    )
    for limit, arrival_ms, count, reason in cases:
        target = Item(LABEL, NAME)
        rows = (target,) if count == 1 else (target, Item(LABEL, NAME))
        root = Item(DOCUMENT)
        tree = Tree(root)

        def deliver(clock):
            clock.elapsed_ms = arrival_ms
            root.add_children(rows)

        clock = Clock(deliver)
        find_items = tree.findItems

        def scan(*args):
            clock.elapsed_ms += 2
            return find_items(*args)

        observed = {}
        options = {} if limit is None else {"lookup_limit_seconds": limit}
        with patch.object(tree, "findItems", scan):
            if reason is None:
                assert lookup([tree], clock, observed, **options) == (
                    tree, target, root,
                )
            else:
                expect_failure([tree], clock, observed, reason, **options)

        assert clock.waits == [50]
        assert observed["sample_count"] == 2
        assert observed["initial"]["eligible_rows"] == 0
        assert observed["final"]["eligible_rows"] == count
        if limit is None:
            assert "timing" not in observed
            continue

        timing = observed["timing"]
        assert timing["lookup_limit_seconds"] == limit
        first, last = timing["samples"]
        assert first["start_seconds"] == 0
        assert last["start_seconds"] == arrival_ms / 1000
        assert all(isclose(sample["elapsed_seconds"], 0.002)
                   for sample in (first, last))
        wait, = timing["waits"]
        assert wait["requested_ms"] == 50
        assert wait["start_seconds"] == 0.002
        assert isclose(wait["elapsed_seconds"], arrival_ms / 1000 - 0.002)


def main():
    prove_immediate_identity()
    prove_delayed_identity()
    prove_lazy_groups()
    prove_parent_wrapper_lifetime()
    prove_ambiguity()
    prove_rejection()
    prove_measured_lookup_budget()
    print("PASS guarded FreeCAD model-tree selection lookup")


if __name__ == "__main__":
    main()
