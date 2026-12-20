"""Read static Lazarus menu resources from the verified Templot5 build.

The caller verifies the executable hash. This reader only handles the
component and property types in that build. It never runs the executable.
"""

from io import BytesIO
import re


# TPF0 precedes a length-prefixed form class. The runtime also contains
# a bare TPF0 constant and menu class names outside the form resources.
_MARKERS = re.compile(rb"TPF0(?=[\x01-\x7f]T)|\tTMainMenu|\nTPopupMenu")


def _byte(stream):
    value = stream.read(1)
    if not value:
        raise ValueError("Truncated Templot menu resource.")
    return value[0]


def _string(stream):
    length = _byte(stream)
    value = stream.read(length)
    if len(value) != length:
        raise ValueError("Truncated Templot menu string.")
    return value.decode("utf-8")


def _properties(stream):
    properties = {}
    while key := _string(stream):
        kind = _byte(stream)
        if kind in (6, 7):  # Short string or identifier.
            properties[key] = _string(stream)
        elif kind in (2, 3):  # One-byte or two-byte integer.
            stream.seek(kind - 1, 1)
        elif kind not in (8, 9):  # Boolean values need no payload.
            raise ValueError("Unsupported Templot menu property.")
    return properties


def _items(stream, form, menu, path):
    # Each component's children end with a zero-length class name.
    while kind := _string(stream):
        if kind != "TMenuItem":
            raise ValueError("Unexpected Templot menu component.")
        name = _string(stream)
        properties = _properties(stream)
        caption = properties.get("Caption", "")
        # A single ampersand marks a mnemonic. A pair shows one literal.
        caption = re.sub(r"&&?", lambda m: m[0][1:], caption)
        label = " ".join(caption.split())
        child_path = path + [label]
        if label and label != "-":
            yield {
                "form": form,
                "menu": menu,
                "path": child_path,
                "object": name,
                "handler": properties.get("OnClick"),
            }
        yield from _items(stream, form, menu, child_path)


def _menus(data):
    stream = BytesIO(data)
    form = None
    found = False
    for marker in _MARKERS.finditer(data):
        stream.seek(marker.end())
        if marker[0] == b"TPF0":
            _string(stream)  # Form class.
            form = _string(stream)
        elif form:
            menu = _string(stream)
            _properties(stream)
            yield from _items(stream, form, menu, [])
            found = True
    if not found:
        raise ValueError("No Templot menu resources found.")


def search(data: bytes, query: str, offset: int = 0, limit: int = 12) -> dict:
    """Find all query terms in labels, forms, menus or event names.

    Match case-insensitive substrings in resource order. An empty
    query lists all labelled items. Return one page and the total.
    """
    if offset < 0 or limit < 1:
        raise ValueError("Use a nonnegative offset and positive limit.")
    terms = query.casefold().split()
    matches = []
    total = 0
    for item in _menus(data):
        text = " ".join(
            [
                item["form"],
                item["menu"],
                *item["path"],
                item["object"],
                item["handler"] or "",
            ]
        ).casefold()
        if all(term in text for term in terms):
            if offset <= total < offset + limit:
                matches.append(item)
            total += 1
    return {
        "scope": (
            "Static menu resources only. Visibility and enabled "
            "state are unknown. Runtime labels can change."
        ),
        "matches": matches,
        "total": total,
        "next_offset": offset + limit if offset + limit < total else None,
    }
