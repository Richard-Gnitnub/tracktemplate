"""Collect one format and an optional CSV for prepared SET-001."""

from tracktemplate.ui.export_format import prompt_export_format


def prompt_set001_export(qt, parent, formats, available):
    """Use the shared controls with the SET-001 dependency manifest note."""
    return prompt_export_format(
        qt, parent, formats, available, title="Core Generate SET-001",
        note="Files go in a new folder with a dependency manifest.",
    )
