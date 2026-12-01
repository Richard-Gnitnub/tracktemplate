#!/usr/bin/env python3
"""Fail-closed validation for TrackTemplate Codex agent guidance."""

from __future__ import annotations

import re
from html import unescape
from pathlib import Path
from urllib.parse import unquote

from governance_markdown import direct_section_content


ROOT = Path(__file__).resolve().parents[1]
SKILLS_ROOT = ROOT / ".agents" / "skills"
WORKFLOWS = ROOT / "reference" / "AGENT_WORKFLOWS.md"
AGENTS = ROOT / "AGENTS.md"
PRODUCT_VISION = ROOT / "reference" / "PRODUCT_VISION.md"
ENGINEERING_POLICY = ROOT / "reference" / "ENGINEERING_POLICY.md"
TERMINOLOGY = ROOT / "reference" / "TERMINOLOGY.md"

TT_DOC_PROFILE_LINK = (
    "../../../reference/ENGINEERING_POLICY.md"
    "#tt-doc-001-tracktemplate-technical-documentation-profile"
)
TT_DOC_TDMP_LINK = (
    "../../../reference/ENGINEERING_POLICY.md"
    "#technical-documentation-management-plan"
)
TT_DOC_SKILL_NAMES = {
    "tracktemplate-change-validation",
    "tracktemplate-context-recovery",
    "tracktemplate-continue",
    "tracktemplate-documentation-alignment",
    "tracktemplate-documentation-review",
    "tracktemplate-quality-review",
    "tracktemplate-technical-author-lead",
    "tracktemplate-technical-lead",
}
TT_DOC_TERM_SKILL_NAMES = {
    "tracktemplate-change-validation",
    "tracktemplate-documentation-alignment",
    "tracktemplate-documentation-review",
    "tracktemplate-quality-review",
    "tracktemplate-technical-author-lead",
}
TT_DOC_TERMINOLOGY_LINK = (
    "../../../reference/TERMINOLOGY.md"
    "#asd-ste100-project-terminology"
)
TT_DOC_SOURCE_LINK = (
    "../../../reference/external/asd-ste100/README.md"
)
TT_DOC_DESCRIPTION_FRAGMENTS = {
    "tracktemplate-change-validation": (
        "proportionate TrackTemplate validation",
        "classify failed tests",
    ),
    "tracktemplate-context-recovery": (
        "authority-ranked",
        "loss-checked",
    ),
    "tracktemplate-continue": (
        "one authorised TrackTemplate development cycle from repository evidence",
        "This skill excludes Level 3 acceptance",
    ),
    "tracktemplate-documentation-alignment": (
        "Reconcile TrackTemplate documentation claims",
        "current repository authority",
    ),
    "tracktemplate-documentation-review": (
        "Review one frozen TrackTemplate technical-document candidate",
        "sole linguistic verdict",
    ),
    "tracktemplate-quality-review": (
        "staff-level review",
        "read-only independent review",
    ),
    "tracktemplate-technical-lead": (
        "Level 1 or Level 2 outcome",
        "Do not use for",
        "Level 3 decision",
    ),
    "tracktemplate-technical-author-lead": (
        "Act as the Technical Author Lead for the complete TrackTemplate "
        "technical-document lifecycle",
        "Use automatically for new or materially changed canonical "
        "technical prose",
    ),
}

LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)]+)\)")
FENCE_RE = re.compile(r"^ {0,3}(`{3,}|~{3,})")
HEADING_RE = re.compile(
    r"^ {0,3}#{1,6}[ \t]+(.*?)(?:[ \t]+#+)?[ \t]*$", re.MULTILINE
)
EXPLICIT_ANCHOR_RE = re.compile(
    r"""<a\b[^>]*\s(?:id|name)\s*=\s*(["'])(.*?)\1""", re.IGNORECASE
)
REGISTER_HEADING_RE = re.compile(r"^### `([a-z0-9]+(?:-[a-z0-9]+)*)`$", re.MULTILINE)
REGISTER_PATH_RE = re.compile(
    r"^Path: `(\.agents/skills/([a-z0-9]+(?:-[a-z0-9]+)*)/SKILL\.md)`$",
    re.MULTILINE,
)
VALID_NAME_RE = re.compile(r"^[a-z0-9]+(?:-[a-z0-9]+)*$")
ALLOWED_SKILL_ENTRIES = {
    "SKILL.md",
    "agents",
    "assets",
    "references",
    "scripts",
}
MAX_SKILL_LINES = 500
RESOURCE_DIRECTORY_NAMES = ("assets", "references", "scripts")
REQUIRED_SKILL_METADATA_NAMES = {
    "tracktemplate-chief-of-staff",
    "tracktemplate-ide-workspace-alignment",
    "tracktemplate-technical-author-lead",
    "tracktemplate-technical-lead",
}


def require(condition: bool, message: str) -> None:
    if not condition:
        raise AssertionError(message)


def read(path: Path, repository_root: Path = ROOT) -> str:
    require(
        path.is_file(),
        f"missing required agent guidance: {path.relative_to(repository_root)}",
    )
    return path.read_text(encoding="utf-8")


def semantic_text(value: str) -> str:
    """Normalise only line wrapping and Markdown presentation."""
    value = re.sub(r"(?<=\w)-\s*\n\s*(?=\w)", "-", value)
    value = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", value)
    value = value.replace("**", "").replace("`", "")
    return " ".join(value.split())


def semantic_paragraphs(text: str) -> list[str]:
    """Return local semantic paragraphs independent of Markdown wrapping."""
    return [
        semantic_text(block)
        for block in re.split(r"\n[ \t]*\n", text)
        if block.strip()
    ]


def bullet_items(text: str) -> list[str]:
    """Return top-level bullet items with wrapped continuation lines joined."""
    items: list[str] = []
    current: list[str] = []
    for line in text.splitlines():
        if line.startswith("- "):
            if current:
                items.append(semantic_text("\n".join(current)))
            current = [line[2:]]
        elif current and (line.startswith("  ") or not line.strip()):
            if line.strip():
                current.append(line.strip())
        elif current:
            items.append(semantic_text("\n".join(current)))
            current = []
    if current:
        items.append(semantic_text("\n".join(current)))
    return items


def validate_reporting_contract(workflows: str, continuation: str) -> None:
    """Protect the local guidance contract, not actual model compliance."""
    section = direct_section_content(workflows, "When to report")
    flat = semantic_text(section)
    for required in (
        "No material state transition = no user-facing progress message.",
        "Action / Actor / Scope / Authority / Result",
        "Report each change one time.",
        "These operations alone do not show a material change.",
        "Time alone does not show a material change.",
        "Do not report a change that did not occur to supply a report.",
        "Keep the five items in one short row.",
        "If more information is necessary for an owner decision, give that "
        "information.",
        "Always report a new condition that prevents work. Also report a "
        "validation with a FAIL result, a changed review verdict or a "
        "necessary owner decision.",
        "If the owner tells you to supply information, give it. This "
        "instruction also applies when no material change occurred.",
        "Caveman is an optional skill for agent reports.",
        "This instruction applies with or without Caveman.",
        "Caveman is not necessary for TrackTemplate.",
        "Obey other applicable instructions that control this instruction.",
        "If such an instruction makes a report necessary, supply only the "
        "necessary information.",
        "Do not claim that a material change occurred when none occurred.",
    ):
        require(required in flat, "reporting guidance lost: " + required)

    blocks = [
        block for block in re.split(r"\n[ \t]*\n", section) if block.strip()
    ]
    for introduction, expected_items in (
        (
            "Report only a material change to one of these items:",
            (
                "The result.",
                "Which agent does which task.",
                "The authority.",
                "A condition that prevents work.",
                "The condition of validation or review.",
                "The condition of the candidate.",
                "The condition at a publication boundary or a merge.",
                "The condition of work as complete or not complete.",
                "An owner decision that is necessary.",
            ),
        ),
        (
            "Unless these usual operations cause a material change, do not "
            "report them:",
            (
                "You read information.",
                "You examine data to find information.",
                "You use commands.",
                "You wait.",
                "A small operation has a correct result.",
                "You get repository state that did not change.",
            ),
        ),
        (
            "Do not apply the short wording of agent reports to these items:",
            (
                "Canonical documents.", "Evidence.", "Errors.", "Commands.",
                "Review verdicts.",
                "Other files and outputs from repository work.",
            ),
        ),
    ):
        require(
            any(
                (
                    semantic_text(block) == introduction
                    or semantic_text(block).endswith(". " + introduction)
                )
                and set(expected_items) <= set(bullet_items(next_block))
                for block, next_block in zip(blocks, blocks[1:])
            ),
            "reporting guidance lost category coverage or polarity: "
            + introduction,
        )
    linked = direct_section_content(continuation, "When to report")
    require(
        "../../../reference/AGENT_WORKFLOWS.md#when-to-report"
        in LINK_RE.findall(linked),
        "continuation lost the canonical reporting link",
    )
    require(
        semantic_text(linked).startswith("Apply the instruction for reports")
        and "during all of this cycle." in semantic_text(linked),
        "continuation made the reporting rule optional or local",
    )


def validate_reporting_mutations(workflows: str, continuation: str) -> None:
    """Check representative losses and inversions without changing files."""
    wrapped = workflows.replace(
        "Report only a material change", "**Report only a material change**", 1,
    ).replace(
        "The condition of validation or review.",
        "The condition of validation or\n  review.", 1,
    )
    validate_reporting_contract(wrapped, continuation)
    for label, document, original, replacement in (
        (
            "silence rule deletion", "workflows",
            "No material state transition = no user-facing progress message.",
            "",
        ),
        (
            "field order inversion", "workflows",
            "Action / Actor / Scope / Authority / Result",
            "Action / Scope / Actor / Authority / Result",
        ),
        (
            "routine reporting inversion", "workflows",
            "do not report them:", "report them:",
        ),
        (
            "Caveman dependency inversion", "workflows",
            "Caveman is not necessary for TrackTemplate.",
            "Caveman is necessary for TrackTemplate.",
        ),
        (
            "artefact compression inversion", "workflows",
            "Do not apply the short wording of agent reports",
            "Apply the short wording of agent reports",
        ),
        (
            "higher-priority exception inversion", "workflows",
            "makes a report necessary, supply only the necessary information.",
            "makes a report necessary, do not supply the necessary information.",
        ),
        (
            "canonical link loss", "continuation",
            "../../../reference/AGENT_WORKFLOWS.md#when-to-report",
            "../../../reference/AGENT_WORKFLOWS.md#instruction-budget",
        ),
    ):
        source = workflows if document == "workflows" else continuation
        require(
            original in source, "reporting mutation target drifted: " + label,
        )
        changed = source.replace(original, replacement, 1)
        try:
            validate_reporting_contract(
                changed if document == "workflows" else workflows,
                changed if document == "continuation" else continuation,
            )
        except AssertionError:
            continue
        raise AssertionError("reporting contract mutation escaped: " + label)


def validate_explicit_agent_safeguards(agents: str) -> None:
    """Protect every accepted no-silent-change and terminology boundary."""
    change_items = bullet_items(
        direct_section_content(agents, "Proportional change discipline")
    )
    expected_change = semantic_text(
        "Do not silently change geometry, units, frames, sampling, tolerances, "
        "topology, timbering, chairs, stable identities, ordering, schemas, "
        "stored properties, visibility, transactions, rollback, cache invalidation "
        "or output."
    )
    require(
        expected_change in change_items,
        "AGENTS lost or weakened an explicit no-silent-change safeguard",
    )

    terminology_items = bullet_items(
        direct_section_content(
            agents,
            "Railway, rights and persistence safeguards",
        )
    )
    expected_terminology = semantic_text(
        "Use plain line for track without switches and crossings. Do not introduce "
        "ordinary track in new prose, UI, schemas or APIs; existing identifiers "
        "are frozen compatibility evidence."
    )
    require(
        expected_terminology in terminology_items,
        "AGENTS lost or weakened its explicit terminology-surface boundary",
    )

    completion_items = bullet_items(
        direct_section_content(agents, "Validation and completion")
    )
    expected_finite_review = semantic_text(
        "Use the validation and quality workflows for non-trivial source and "
        "test work; the first quality-review pass is read-only and any "
        "independence limitation is disclosed. Canonical governance prose "
        "follows the finite Technical Author Lead route. Its one Documentation "
        "Review, permitted adjustment and final deterministic validation end "
        "the document-review cycle. Quality review, CI, publication and "
        "integration cannot reopen its wording or meaning."
    )
    require(
        expected_finite_review in completion_items,
        "AGENTS lost the finite governance-document review boundary",
    )


def validate_chief_comparative_priority(chief: str, workflows: str) -> None:
    """Require comparative priority in both the brief and workflow contract."""
    brief = direct_section_content(chief, "Next-outcome brief")
    required_explanation = semantic_text(
        "The brief must compare the selected work with credible maintenance, "
        "evidence, risk-reduction and other authorised alternatives. Calling an "
        "item \"highest-value\" without that comparative rationale is insufficient."
    )
    require(
        required_explanation in semantic_paragraphs(brief),
        "Chief of Staff lost its comparative-rationale rule",
    )
    require(
        "Why this outranks maintenance alternatives" in bullet_items(brief),
        "Chief of Staff brief lost its comparative-priority assignment field",
    )

    workflow_section = direct_section_content(
        workflows,
        "`tracktemplate-chief-of-staff`",
        level=3,
    )
    combined_priority_text = semantic_text(
        brief + "\n" + workflow_section
    ).lower()
    prohibited_priority_polarities = (
        "comparison is optional",
        "comparison may be omitted",
        "comparison can be omitted",
        "comparison need not be made",
        "highest value is sufficient",
        "highest-value is sufficient",
        "alternatives need not be considered",
        "alternatives may be ignored",
    )
    require(
        not any(
            phrase in combined_priority_text
            for phrase in prohibited_priority_polarities
        ),
        "Chief of Staff comparative priority became optional or unnecessary",
    )
    required_workflow_clause = semantic_text(
        "Use it when the owner says progress appears stuck, circular, "
        "maintenance-heavy, evidence-heavy, or unclear. "
        "$tracktemplate-continue also composes it when that workflow detects "
        "its defined loop conditions. It is a vision-informed programme "
        "orchestrator. It reconciles programme, phase, evidence, and "
        "pull-request state. It detects loops and controls task accountability. "
        "It compares selected work with credible authorised alternatives. These "
        "can include maintenance, evidence, and risk-reduction work. It produces "
        "exactly one transient advisory assignment or stop brief. Its assignment "
        "must state Why this outranks maintenance alternatives. A highest-value "
        "label without that comparison is insufficient. It is read-only and is "
        "not necessary for each routine change. It cannot implement work or "
        "accept project authority."
    )
    require(
        required_workflow_clause in semantic_paragraphs(workflow_section),
        "AGENT_WORKFLOWS lost the comparative-priority contract",
    )


def parse_frontmatter(path: Path, text: str) -> dict[str, str]:
    require(text.startswith("---\n"), f"{path.relative_to(ROOT)} lacks YAML frontmatter")
    parts = text.split("---\n", 2)
    require(len(parts) == 3, f"{path.relative_to(ROOT)} has unterminated YAML frontmatter")

    fields: dict[str, str] = {}
    for raw_line in parts[1].splitlines():
        line = raw_line.strip()
        require(bool(line), f"{path.relative_to(ROOT)} has a blank frontmatter entry")
        require(":" in line, f"{path.relative_to(ROOT)} has invalid frontmatter: {raw_line!r}")
        key, value = line.split(":", 1)
        key = key.strip()
        value = value.strip()
        require(key not in fields, f"{path.relative_to(ROOT)} repeats frontmatter key {key!r}")
        require(bool(value), f"{path.relative_to(ROOT)} has empty frontmatter key {key!r}")
        fields[key] = value

    require(
        set(fields) == {"name", "description"},
        f"{path.relative_to(ROOT)} frontmatter must contain only name and description",
    )
    return fields


def markdown_destination(raw_target: str) -> str:
    target = raw_target.strip()
    if target.startswith("<") and ">" in target:
        return target[1:target.index(">")]
    return target.split(maxsplit=1)[0] if target else ""


def markdown_target(
    document: Path,
    raw_target: str,
    repository_root: Path = ROOT,
) -> Path | None:
    target = markdown_destination(raw_target)
    if not target or target.startswith("#"):
        return None
    if re.match(r"^[A-Za-z][A-Za-z0-9+.-]*:", target) or target.startswith("//"):
        return None

    target = unquote(target.split("#", 1)[0].split("?", 1)[0])
    require(
        not target.startswith("/"),
        (
            "non-portable absolute Markdown target in "
            f"{document.relative_to(repository_root)}: {target}"
        ),
    )

    resolved = (document.parent / target).resolve()
    try:
        resolved.relative_to(repository_root)
    except ValueError as error:
        raise AssertionError(
            "repository-external Markdown target in "
            f"{document.relative_to(repository_root)}: {target}"
        ) from error
    return resolved


def direct_markdown_targets(
    document: Path,
    text: str,
    repository_root: Path = ROOT,
) -> set[Path]:
    """Return repository-local targets linked directly from one document."""
    targets = set()
    for raw_target in LINK_RE.findall(text):
        target = markdown_target(document, raw_target, repository_root)
        if target is not None:
            targets.add(target)
    return targets


def validate_skill_line_budget(
    skill_file: Path,
    text: str,
    repository_root: Path = ROOT,
) -> None:
    """Require one skill file to remain within its loading budget."""
    require(
        len(text.splitlines()) < MAX_SKILL_LINES,
        (
            f"{skill_file.relative_to(repository_root)} must remain below "
            f"{MAX_SKILL_LINES} lines for progressive disclosure"
        ),
    )


def validate_skill_resource_routing(
    directory: Path,
    text: str,
    repository_root: Path = ROOT,
) -> None:
    """Require every bundled resource to be linked directly from SKILL.md."""
    skill_file = directory / "SKILL.md"
    linked_targets = direct_markdown_targets(
        skill_file,
        text,
        repository_root,
    )

    resource_files = []
    for resource_directory_name in RESOURCE_DIRECTORY_NAMES:
        resource_root = directory / resource_directory_name
        if resource_root.is_dir():
            resource_files.extend(
                path
                for path in resource_root.rglob("*")
                if path.is_file()
            )

    references_root = directory / "references"
    nested_references = [
        path
        for path in resource_files
        if references_root in path.parents and path.parent != references_root
    ]
    require(
        not nested_references,
        "skill references must remain one filesystem level from SKILL.md:\n"
        + "\n".join(
            path.relative_to(repository_root).as_posix()
            for path in sorted(nested_references)
        ),
    )

    unlinked_resources = [
        path
        for path in resource_files
        if path.resolve() not in linked_targets
    ]
    require(
        not unlinked_resources,
        "skill resource is not linked directly from SKILL.md:\n"
        + "\n".join(
            path.relative_to(repository_root).as_posix()
            for path in sorted(unlinked_resources)
        ),
    )


def validate_progress_skill_metadata(directory: Path, name: str) -> None:
    """Require selected skills to expose valid generated UI metadata."""
    if name not in REQUIRED_SKILL_METADATA_NAMES:
        return

    metadata_path = directory / "agents" / "openai.yaml"
    metadata = read(metadata_path)
    values: dict[str, str] = {}
    for key in ("display_name", "short_description", "default_prompt"):
        match = re.search(
            rf'^  {key}: "([^"\n]+)"$',
            metadata,
            re.MULTILINE,
        )
        require(match is not None, f"{metadata_path.relative_to(ROOT)} lacks {key}")
        values[key] = match.group(1)

    require(
        25 <= len(values["short_description"]) <= 64,
        f"{metadata_path.relative_to(ROOT)} short_description is not 25-64 chars",
    )
    require(
        f"${name}" in values["default_prompt"],
        f"{metadata_path.relative_to(ROOT)} default_prompt lacks ${name}",
    )


def validate_progress_delivery_structure() -> None:
    """Protect the new role separation without duplicating skill prose."""
    skill_root = ROOT / ".agents" / "skills"
    expected_headings = {
        "tracktemplate-chief-of-staff": {
            "Read-only authority boundary",
            "Reconstruct current progress",
            "Classify recent tranches",
            "Vision-led selection",
            "Execution control and accountability",
            "Loop prevention",
            "Delegated-result reconciliation",
            "Next-outcome brief",
        },
        "tracktemplate-technical-lead": {
            "Confirm authority",
            "Inspect the delivery boundary",
            "Compose existing specialists",
            "Boundaries",
        },
        "tracktemplate-technical-author-lead": {
            "Authority boundary",
            "Identify the need and document class",
            "Plan the document work",
            "Procedure for the exact candidate",
            "Control the baseline and availability",
            "Maintain and change documents",
            "Supersession and retirement",
            "Handoff",
        },
        "tracktemplate-continue": {
            "Reconstruct repository authority",
            "Select one result or stop",
            "Validate and review",
            "Owner acceptance pack",
        },
        "tracktemplate-ide-workspace-alignment": {
            "Responsibility boundary",
            "Evidence boundary",
            "Alignment workflow",
            "Steady-state convention",
            "Use with `$tracktemplate-continue`",
            "Report",
        },
    }
    expected_links = {
        "tracktemplate-chief-of-staff": {"tracktemplate-continue"},
        "tracktemplate-technical-lead": {
            "tracktemplate-api-design",
            "tracktemplate-architecture-review",
            "tracktemplate-change-validation",
            "tracktemplate-continue",
            "tracktemplate-publish",
            "tracktemplate-quality-review",
            "tracktemplate-technical-author-lead",
        },
        "tracktemplate-technical-author-lead": {
            "tracktemplate-documentation-review",
        },
        "tracktemplate-continue": {
            "tracktemplate-change-validation",
            "tracktemplate-chief-of-staff",
            "tracktemplate-ide-workspace-alignment",
            "tracktemplate-publish",
            "tracktemplate-quality-review",
            "tracktemplate-technical-author-lead",
            "tracktemplate-technical-lead",
        },
        "tracktemplate-ide-workspace-alignment": {
            "tracktemplate-context-recovery",
            "tracktemplate-continue",
        },
    }

    for name, required_headings in expected_headings.items():
        skill_file = skill_root / name / "SKILL.md"
        text = read(skill_file)
        headings = set(re.findall(r"^## (.+)$", text, re.MULTILINE))
        require(
            required_headings <= headings,
            f"{name} lacks required sections: {sorted(required_headings - headings)}",
        )
        targets = direct_markdown_targets(skill_file, text)
        linked_skills = {
            target.parent.name
            for target in targets
            if target.name == "SKILL.md" and target.parent.parent == skill_root
        }
        require(
            expected_links[name] <= linked_skills,
            f"{name} lacks composition links: "
            f"{sorted(expected_links[name] - linked_skills)}",
        )

    require(
        not (skill_root / "tracktemplate-deliver-outcome").exists(),
        "continuation must not be duplicated by tracktemplate-deliver-outcome",
    )


def validate_technical_author_lifecycle(
    author: str,
    metadata: str,
    workflows: str,
) -> None:
    """Protect the complete TDMP route and its authority separation."""
    author_flat = semantic_text(author.replace(">", " ")).casefold()
    workflow_flat = semantic_text(workflows).casefold()

    require(
        TT_DOC_TDMP_LINK in author,
        "Technical Author Lead lost the canonical TDMP owner",
    )
    invocation_lines = re.findall(
        r"^\s*allow_implicit_invocation:\s*\S.*$",
        metadata,
        re.MULTILINE,
    )
    require(
        invocation_lines == ["  allow_implicit_invocation: true"],
        "Technical Author Lead is not available for automatic routing",
    )
    for concepts in (
        (
            "make a new technical document",
            "make a material change",
            "make a non-material correction",
            "make no documentation change",
        ),
        (
            "canonical status",
            "document type",
            "canonical owner",
            "subject owner",
            "issue 9 applicability",
            "legacy status",
            "exact-content exclusions",
            "review, validation, and publication boundaries",
        ),
        (
            "purpose and intended user",
            "necessary controlled meaning",
            "applicable canonical authorities",
            "approved terminology",
            "bounded scope of the document and the change",
            "expected result for the controlled technical document",
        ),
        (
            (
                'write once → review once → adjust once if necessary → record '
                'the locked state → validate → finish'
            ),
            'examine the content from all agents together',
            (
                'apply the complete set of exact corrections once, also after '
                'blocked'
            ),
            'preserve the initial review verdict and receipt',
            'a result in the locked state does not become linguistic accept',
            "final validation with a pass result ends this documentation cycle",
            "do not send the document to another documentation, quality, "
            "publication, wording, or semantic review",
            "continuous integration can examine the final bytes",
            "cannot start another documentation review, correction pass, or "
            "linguistic improvement cycle",
            'do not do a second documentation review',
            'replacement candidate to start the same cycle again',
        ),
        (
            "has no authority over that controlled meaning",
            "does not own terminology",
            "the linguistic verdict",
            "the validation result",
            "acceptance of the controlled baseline",
            "publication, merge, supersession, retirement, and deletion",
        ),
        (
            "accepted document current and available",
            "start maintenance only for a document need",
            "compare each proposed change with the controlled baseline",
            "necessary complete logical units",
            "accepted replacement authority",
            "owns no necessary current information",
            "historical evidence",
        ),
    ):
        require(
            all(concept in author_flat for concept in concepts),
            "Technical Author Lead lifecycle lost: " + " / ".join(concepts),
        )
    require(
        "the lead does not own terminology, the linguistic verdict, "
        "the validation result, or acceptance of the controlled baseline"
        in author_flat,
        "Technical Author Lead gained review, validation, or acceptance authority",
    )

    ordered_workflow = (
        "for new or materially changed canonical technical prose, use "
        "tracktemplate-technical-author-lead automatically",
        "identify the document need",
        "identify the document class",
        "make a plan for the purpose",
        'write all candidate documents once',
        "freeze one exact candidate",
        "one independent documentation reviewer",
        'apply the set of exact corrections once against verified preimages',
        'record the locked state for the final content',
        'do final deterministic validation',
        "finish the bounded d-gov-018 authoring and review lifecycle",
        "do not start another documentation, quality, publication, wording, "
        "or semantic review",
        "make the accepted content the controlled baseline",
        "usual repository integration",
        "supersede or retire",
        "preserve the necessary history",
    )
    position = -1
    for concept in ordered_workflow:
        new_position = workflow_flat.find(concept)
        require(
            new_position > position,
            "AGENT_WORKFLOWS lost or reordered the TDMP route: " + concept,
        )
        position = new_position


def validate_ide_workspace_alignment_contract(
    ide_skill: str,
    continuation: str,
) -> None:
    """Protect the IDE/Git authority and loss-safe workspace contract."""
    responsibility = direct_section_content(
        ide_skill,
        "Responsibility boundary",
    )
    required_git_boundary = semantic_text(
        "Keep Git workflows authoritative for branches, worktrees, commits, "
        "upstreams, pull requests, reachability and every safe Git operation. "
        "This skill may ask for that evidence and describe the required end "
        "state, but it does not grant checkout, move, removal, prune, "
        "deletion, "
        "commit, push or merge authority."
    )
    require(
        required_git_boundary in semantic_paragraphs(responsibility),
        "IDE workspace alignment lost its Git-only authority boundary",
    )

    evidence = direct_section_content(ide_skill, "Evidence boundary")
    required_operator_boundary = semantic_text(
        "Treat these as operator-confirmed unless the active host environment "
        "can prove them directly:"
    )
    require(
        required_operator_boundary in semantic_paragraphs(evidence),
        "IDE workspace alignment lost its operator-only evidence boundary",
    )
    evidence_items = bullet_items(evidence)
    for required_item in (
        "which physical PyCharm window is visible and focused;",
        (
            "the branch indicator and project path presently shown in that "
            "window;"
        ),
        "unsaved editor buffers or Local History not represented on disk;",
        "the run/debug configuration selected in the UI; and",
        (
            "whether PyCharm has refreshed its VCS state after an external "
            "Git action."
        ),
    ):
        require(
            semantic_text(required_item) in evidence_items,
            "IDE workspace alignment lost operator-only UI evidence: "
            + required_item,
        )
    no_inference = semantic_text(evidence).casefold()
    for marker in (
        "never infer the git branch",
        "run-configuration name",
        "coverage filename",
        "recent-file entry",
        "window title",
        "sdk label",
        "backing git worktree",
    ):
        require(
            marker in no_inference,
            "IDE workspace alignment permits non-Git branch inference: "
            + marker,
        )

    steady_state = semantic_text(
        direct_section_content(ide_skill, "Steady-state convention")
    )
    required_steady_state = semantic_text(
        "Primary PyCharm project clean accepted main stable interpreter "
        "operator's canonical project view Named persistent worktrees one per "
        "active implementation or PR branch opened as separate PyCharm "
        "projects when needed Temporary /tmp worktrees disposable review and "
        "integration "
        "only never the sole location of active, uncommitted or unpushed work"
    )
    require(
        required_steady_state in steady_state,
        "IDE workspace alignment lost its primary/persistent/temporary model",
    )

    pre_mutation = semantic_text(
        direct_section_content(
            continuation,
            "Align the operator workspace",
        )
    )
    require(
        "Before the first checkout, branch, or worktree mutation, use "
        "$tracktemplate-ide-workspace-alignment" in pre_mutation
        and "The IDE skill supplies no Git authority. Never infer a "
        "branch from a run-configuration name or window name." in pre_mutation,
        "tracktemplate-continue lost its pre-mutation IDE alignment boundary",
    )
    post_sync = semantic_text(
        direct_section_content(
            continuation,
            "Examine and integrate the previous pull request",
        )
    )
    require(
        "After synchronisation, do the IDE comparison again." in post_sync,
        "tracktemplate-continue lost its post-synchronisation IDE comparison",
    )


def require_ide_contract_mutation_rejected(
    ide_skill: str,
    continuation: str,
    mutation: str,
) -> None:
    """Require one representative IDE-contract mutation to fail closed."""
    try:
        validate_ide_workspace_alignment_contract(ide_skill, continuation)
    except AssertionError:
        return
    raise AssertionError(
        "IDE workspace contract mutation escaped: " + mutation
    )


def validate_ide_workspace_alignment_mutations(
    ide_skill: str,
    continuation: str,
) -> None:
    """Exercise representative deletion and inversion mutations."""
    for mutation, original, replacement in (
        ("Git authority inversion", "does not grant", "grants"),
        ("operator evidence inversion", "operator-confirmed", "file-proved"),
        (
            "non-Git branch evidence inversion",
            "Never infer the Git branch from a run-configuration name",
            "Infer the Git branch from a run-configuration name",
        ),
        (
            "temporary-worktree safeguard deletion",
            "never the sole location of active, uncommitted or unpushed work",
            "",
        ),
    ):
        require(
            original in ide_skill,
            "IDE mutation target drifted: " + mutation,
        )
        require_ide_contract_mutation_rejected(
            ide_skill.replace(original, replacement, 1),
            continuation,
            mutation,
        )

    for mutation, original, replacement in (
        (
            "pre-mutation comparison inversion",
            "Before the first checkout",
            "After the first checkout",
        ),
        (
            "post-synchronisation comparison deletion",
            "After synchronisation, do the IDE comparison again.",
            "",
        ),
    ):
        require(
            original in continuation,
            "IDE mutation target drifted: " + mutation,
        )
        require_ide_contract_mutation_rejected(
            ide_skill,
            continuation.replace(original, replacement, 1),
            mutation,
        )


def validate_continue_invocation_policy(workflows: str) -> None:
    """Protect the accepted explicit trigger and blocker-only repair boundary."""
    skill_file = SKILLS_ROOT / "tracktemplate-continue" / "SKILL.md"
    skill_text = read(skill_file)
    description = parse_frontmatter(skill_file, skill_text)["description"]
    metadata_path = skill_file.parent / "agents" / "openai.yaml"
    metadata = read(metadata_path)
    publish_root = SKILLS_ROOT / "tracktemplate-publish"
    publish_text = read(publish_root / "SKILL.md")
    publish_metadata = read(publish_root / "agents" / "openai.yaml")
    quality_text = read(SKILLS_ROOT / "tracktemplate-quality-review" / "SKILL.md")
    normalized_skill_text = " ".join(skill_text.split())
    normalized_workflows = " ".join(workflows.split())
    normalized_publish_text = " ".join(publish_text.split())
    normalized_quality_text = " ".join(quality_text.split())

    require(
        "Only the project owner's literal `$tracktemplate-continue` command "
        "activates this skill. Natural-language equivalents do not activate it."
        in description,
        "tracktemplate-continue description lost its literal-only trigger",
    )
    require(
        re.search(
            r"^  allow_implicit_invocation: false$",
            metadata,
            re.MULTILINE,
        )
        is not None,
        "tracktemplate-continue must remain unavailable to implicit routing",
    )
    require(
        re.search(
            r"^  allow_implicit_invocation: false$",
            publish_metadata,
            re.MULTILINE,
        )
        is not None,
        "tracktemplate-publish must remain unavailable to implicit routing",
    )
    require(
        "Only a project-owner command containing the literal "
        "`$tracktemplate-continue` invocation activates it."
        in normalized_workflows,
        "AGENT_WORKFLOWS lost the explicit continuation boundary",
    )
    require(
        "When the task clearly agrees with a skill description and its "
        "metadata authorises implicit invocation, Codex can also select that "
        "skill implicitly. For handoff and continue, the project owner must "
        "use their literal invocations. For Publish, use its literal "
        "invocation or delegation from an active literal "
        "`$tracktemplate-continue` cycle."
        in normalized_workflows
        and "This instruction does not activate TrackTemplate publish. "
        "Get the literal "
        "`$tracktemplate-publish` invocation"
        in normalized_workflows,
        "AGENT_WORKFLOWS lost an explicit-only project-skill boundary",
    )
    require(
        "Return only `BLOCKER` findings for technical repair. Do not repair "
        "the other dispositions in this cycle."
        in normalized_skill_text,
        "tracktemplate-continue no longer limits repair to blockers",
    )
    require(
        "Use at most two total source/test repair-and-review passes"
        in normalized_skill_text
        and "Before publication, get another different read-only staff "
        "review of the complete repaired source"
        in normalized_skill_text,
        "tracktemplate-continue lost its shared repair or final-review limit",
    )
    require(
        "Governance documents use the Technical Author Lead procedure. "
        "The one Documentation Review, permitted adjustment, and final "
        "deterministic validation complete that procedure."
        in normalized_skill_text
        and "CI can examine final bytes. It cannot start another review, "
        "correction, reinterpretation, or wording pass."
        in normalized_skill_text
        and "For a governance-document CI failure, preserve the evidence. "
        "Then stop for the owner."
        in normalized_skill_text,
        "tracktemplate-continue can reopen governance prose from CI",
    )
    require(
        "The delegation gives no repair authority to this skill."
        in normalized_publish_text
        and "without source or Git changes" in normalized_publish_text,
        "delegated publication can mutate final-reviewed source",
    )
    require(
        "publication only examines final bytes and reports CI "
        "`PASS` or `FAIL`" in normalized_publish_text
        and "Publication cannot edit that prose or invoke another "
        "documentation or quality review. It cannot reinterpret meaning or "
        "start an improvement pass."
        in normalized_publish_text
        and "For a governance-document CI failure, stop for the owner"
        in normalized_publish_text,
        "publication can reopen a completed governance document",
    )
    require(
        "During an active continuation cycle, only a `BLOCKER` can return to "
        "implementation. `REQUIRED_BEFORE_EXIT`, `BACKLOG`, and `OPTIONAL` "
        "findings do not join that cycle."
        in normalized_quality_text
        and "During an active continuation cycle, only a `BLOCKER` can return "
        "to implementation. `REQUIRED_BEFORE_EXIT`, `BACKLOG` and `OPTIONAL` "
        "items do not join that cycle."
        in normalized_workflows,
        "non-blocking review findings can enter a continuation repair pass",
    )


def validate_vision_led_workflows(workflows: str) -> None:
    """Protect authority routing without duplicating the governing prose."""
    agents = read(AGENTS)
    vision = read(PRODUCT_VISION)
    chief = read(SKILLS_ROOT / "tracktemplate-chief-of-staff" / "SKILL.md")
    continuation = read(SKILLS_ROOT / "tracktemplate-continue" / "SKILL.md")
    normalized_chief = " ".join(chief.split())
    normalized_continuation = " ".join(continuation.split())
    normalized_workflows = " ".join(workflows.split())

    validate_explicit_agent_safeguards(agents)
    validate_chief_comparative_priority(chief, workflows)

    require(
        "reference/PRODUCT_VISION.md" in agents
        and "PRODUCT_VISION.md" in workflows,
        "agent guidance does not route through the canonical Product Vision",
    )
    require(
        "Vision and execution authority" in vision
        and "Current programme: TrackTemplate Core migration" in vision
        and "Subsequent programme: TrackTemplate Layout Editor" in vision,
        "canonical Product Vision lacks programme or execution authority",
    )
    require(
        "vision-informed programme orchestrator, not a task-list iterator"
        in normalized_chief
        and "Which active phase criterion does it advance?" in chief
        and "Work claimed, work actually present, work validated and work "
        "independently accepted are four different states."
        in normalized_chief,
        "chief of staff lost vision-led selection or result accountability",
    )
    for changed_basis in (
        "new repository evidence",
        "a changed and testable hypothesis",
        "newly authorised scope or method",
        "a corrected environment or fixture",
        "an independently identified defect",
        "a narrower task with different acceptance evidence",
    ):
        require(
            changed_basis in normalized_chief,
            "chief of staff lost loop-prevention basis: " + changed_basis,
        )
    require(
        "An unfinished item alone is insufficient"
        in normalized_continuation
        and "D-GOV-004" in continuation
        and "D-GOV-005" in continuation
        and "does not invoke this skill or widen execution authority"
        in normalized_continuation,
        "continue lost its vision-led selection or standing authority boundary",
    )
    require(
        "show the connection from agent task to bounded work item. Show which "
        "finding or phase exit that work item changes. Show how that "
        "finding or phase exit advances the current programme. Connect the "
        "current programme to the product vision" in normalized_workflows
        and "claimed, present, validated and independently accepted"
        in normalized_workflows,
        "agent workflows lost assignment traceability or acceptance separation",
    )


def outside_fences(text: str) -> str:
    """Keep prose lines outside Markdown's backtick or tilde fences."""
    prose: list[str] = []
    fence = ""
    for line in text.splitlines(keepends=True):
        marker = FENCE_RE.match(line)
        if not fence:
            if marker:
                fence = marker[1]
            else:
                prose.append(line)
        elif (
            marker
            and marker[1].startswith(fence)
            and not line[marker.end():].strip()
        ):
            fence = ""
    return "".join(prose)


def markdown_anchors(text: str) -> set[str]:
    """Collect explicit anchor tags and ATX headings in repository prose."""
    prose = outside_fences(text)
    headings: set[str] = set()
    for heading in HEADING_RE.findall(prose):
        heading = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", heading)
        heading = unescape(re.sub(r"<[^>]+>", "", heading))
        slug = re.sub(r"[^\w -]", "", heading.lower()).replace(" ", "-")
        anchor = slug
        number = 1
        while anchor in headings:
            anchor = f"{slug}-{number}"
            number += 1
        headings.add(anchor)
    explicit = {unescape(value) for _, value in EXPLICIT_ANCHOR_RE.findall(prose)}
    return headings | explicit


def validate_links(
    documents: list[Path], repository_root: Path = ROOT,
) -> None:
    broken: list[str] = []
    anchors: dict[Path, set[str]] = {}
    for document in documents:
        text = read(document, repository_root)
        prose_links = set(LINK_RE.findall(outside_fences(text)))
        origin = document.relative_to(repository_root)
        for raw_target in LINK_RE.findall(text):
            target = markdown_target(document, raw_target, repository_root)
            if target is not None and not target.exists():
                broken.append(
                    f"{origin} -> {target.relative_to(repository_root)}"
                )
                continue
            if raw_target not in prose_links:
                continue
            destination = markdown_destination(raw_target)
            fragment = unquote(destination.partition("#")[2])
            if destination.startswith("#"):
                target = document
            if not fragment or target is None or target.suffix.lower() != ".md":
                continue
            if target not in anchors:
                anchors[target] = markdown_anchors(read(target, repository_root))
            if fragment not in anchors[target]:
                broken.append(
                    f"{origin} -> {target.relative_to(repository_root)}#{fragment}"
                )
    require(
        not broken,
        "broken agent-guidance Markdown targets:\n" + "\n".join(broken),
    )


def validate_documentation_profile_routing(
    names: list[str],
    workflows: str,
) -> None:
    """Keep TT-DOC-001 with one policy owner and existing workflows."""
    engineering = read(ENGINEERING_POLICY)
    anchor = 'id="tt-doc-001-tracktemplate-technical-documentation-profile"'
    require(
        engineering.count(anchor) == 1,
        "TT-DOC-001 canonical profile anchor is missing or duplicated",
    )
    require(
        not (ROOT / "reference" / "DOCUMENTATION_PROFILE.md").exists(),
        "TT-DOC-001 gained a competing canonical document",
    )
    competing_names = [
        name
        for name in names
        if "documentation-profile" in name or "ste100" in name
    ]
    require(
        not competing_names,
        "TT-DOC-001 gained an overlapping profile or STE skill: "
        + ", ".join(competing_names),
    )

    normalized_workflows = semantic_text(workflows)
    for fragment in (
        "TT-DOC-001 workflow integration",
        "Authors use links from skills to these owners",
        "One owner has each different responsibility that can occur repeatedly",
        "use an existing owner when possible",
        "Do not give two skills the same workflow responsibility",
        "adds no skill for the documentation profile",
        "adds no tracktemplate-ste100 skill",
    ):
        require(
            semantic_text(fragment) in normalized_workflows,
            "AGENT_WORKFLOWS lost TT-DOC-001 overlap control: " + fragment,
        )

    for name in sorted(TT_DOC_SKILL_NAMES):
        skill_file = SKILLS_ROOT / name / "SKILL.md"
        skill_text = read(skill_file)
        require(
            TT_DOC_PROFILE_LINK in skill_text,
            f"{name} does not reference the canonical TT-DOC-001 owner",
        )
        if name in TT_DOC_TERM_SKILL_NAMES:
            require(
                TT_DOC_TERMINOLOGY_LINK in skill_text,
                f"{name} does not reference the canonical project terms",
            )
        description = parse_frontmatter(skill_file, skill_text)["description"]
        for fragment in TT_DOC_DESCRIPTION_FRAGMENTS[name]:
            require(
                fragment in description,
                f"{name} description lost its primary responsibility: {fragment}",
            )
        require(
            not (
                all(
                    term in skill_text
                    for term in (
                        "Pending",
                        "Evidenced",
                        "Accepted",
                        "Blocked",
                        "Finding",
                        "Limitation",
                        "Unknown",
                        "Decision required",
                    )
                )
                and "Owner view → canonical information → proof/provenance"
                in skill_text
            ),
            f"{name} duplicates the complete TT-DOC-001 policy",
        )

    documentation_review = read(
        SKILLS_ROOT / "tracktemplate-documentation-review" / "SKILL.md"
    )
    writing_checklist = read(
        SKILLS_ROOT
        / "tracktemplate-documentation-review"
        / "references"
        / "writing-checklist.md"
    )
    validate_issue9_documentation_lifecycle(
        documentation_review,
        writing_checklist,
        workflows,
        engineering,
    )
    for path_name, guidance, spelling_clause, requirements_clause in (
        (
            "documentation-review skill",
            documentation_review,
            "TrackTemplate uses UK English in this scope",
            "Do not change the other Issue 9 requirements",
        ),
        (
            "documentation writing checklist",
            writing_checklist,
            "TrackTemplate uses UK English in that canonical prose",
            "Do not change other Issue 9 requirements",
        ),
    ):
        guidance_flat = semantic_text(guidance)
        require(
            spelling_clause in guidance_flat,
            path_name + " lost the canonical spelling directive",
        )
        require(
            requirements_clause in guidance_flat,
            path_name + " weakened non-spelling Issue 9 requirements",
        )
        require(
            "priority over the usual UK-English convention" not in guidance_flat
            and "UK-English convention applies outside" not in guidance_flat,
            path_name + " restored the superseded American-only rule",
        )

    continuation = read(
        SKILLS_ROOT / "tracktemplate-continue" / "SKILL.md"
    )
    owner_pack = direct_section_content(continuation, "Owner acceptance pack")
    for field in (
        "Current state",
        "What changed",
        "What now works",
        "Limitations/findings",
        "Owner decision",
        "Next action",
    ):
        require(
            f"**{field}**" in owner_pack,
            "continue owner view lost field: " + field,
        )
    require(
        "owner view presents canonical records" in owner_pack
        and "formal status" in owner_pack
        and "Validation and staff-review results" in owner_pack,
        "continue owner view lost its derivation or technical provenance",
    )

    documentation_review = read(
        SKILLS_ROOT / "tracktemplate-documentation-review" / "SKILL.md"
    )
    require(
        "official source" in documentation_review
        and "full logical unit that contains the change" in documentation_review
        and "Do not claim Issue 9 conformance" in documentation_review,
        "documentation review lost its official Issue 9 assessment boundary",
    )
    change_validation = read(
        SKILLS_ROOT / "tracktemplate-change-validation" / "SKILL.md"
    )
    change_validation_flat = semantic_text(change_validation)
    require(
        "validator as proof of linguistic conformance" in change_validation,
        "change validation lets automation prove linguistic conformance",
    )
    require(
        "For governance documents, final deterministic validation with a "
        "PASS result "
        "completes the finite Technical Author Lead procedure"
        in change_validation_flat
        and "does not send the prose to another reviewer"
        in change_validation_flat,
        "change validation can route governance prose to another review",
    )
    quality_review = read(
        SKILLS_ROOT / "tracktemplate-quality-review" / "SKILL.md"
    )
    quality_review_flat = semantic_text(quality_review)
    require(
        "This skill does not review governance-document prose at any stage"
        in quality_review_flat
        and "one Documentation Review, one permitted adjustment and one final "
        "deterministic validation, then done" in quality_review_flat
        and "cannot invoke this skill to reconsider their wording or meaning"
        in quality_review_flat
        and "does not examine the governance prose, repeat that review, change "
        "its verdict or propose wording" in quality_review_flat,
        "quality review can reopen the sole governance Documentation Review",
    )

    source_skill_names = {
        "tracktemplate-change-validation",
        "tracktemplate-documentation-alignment",
        "tracktemplate-documentation-review",
        "tracktemplate-technical-author-lead",
    }
    for name in names:
        skill_text = read(SKILLS_ROOT / name / "SKILL.md")
        require(
            "ASD-STE100_ISSUE9.pdf" not in skill_text,
            name + " duplicates the canonical ASD-STE100 local path",
        )
        if name in source_skill_names:
            require(
                TT_DOC_SOURCE_LINK in skill_text,
                name + " lost the canonical ASD-STE100 source routing",
            )
        else:
            require(
                TT_DOC_SOURCE_LINK not in skill_text,
                name + " duplicates ASD-STE100 source resolution",
            )

    documentation_review_flat = semantic_text(documentation_review)
    for fragment in (
        "Use the local official PDF when it is available",
        "Otherwise, use the official ASD/STEMG source when it is available",
        "Report the official source that you used",
        "Do not claim conformance if no official source is available",
    ):
        require(
            fragment in documentation_review_flat,
            "documentation review lost source-resolution behavior: " + fragment,
        )

    documentation_alignment = read(
        SKILLS_ROOT / "tracktemplate-documentation-alignment" / "SKILL.md"
    )
    documentation_alignment_flat = semantic_text(documentation_alignment)
    require(
        "TT-DOC-001 and TT-DOC-002 are policy authority"
        in documentation_alignment_flat
        and "PDF is not repository policy" in documentation_alignment_flat,
        "documentation alignment confused policy with the external PDF",
    )

    change_validation_flat = semantic_text(change_validation)
    require(
        "review identifies an official source" in change_validation_flat
        and "Usual repository validation does not use the ignored PDF"
        in change_validation_flat,
        "change validation lost its official-source or no-PDF-CI boundary",
    )
    require(
        "For an Issue 9 conformance claim, use the Technical Author Lead and "
        "Documentation Review route" in quality_review_flat,
        "quality review can take the Issue 9 review role",
    )

    routine_routes = {
        "tracktemplate-context-recovery": (
            "Do not read the ASD-STE100 PDF during usual recovery"
        ),
        "tracktemplate-continue": (
            "Do not read the external PDF during a usual continuation cycle"
        ),
        "tracktemplate-technical-lead": (
            "Do not read the external PDF during usual technical-lead work"
        ),
    }
    for name, boundary in routine_routes.items():
        skill_text = read(SKILLS_ROOT / name / "SKILL.md")
        skill_flat = semantic_text(skill_text)
        require(
            "tracktemplate-technical-author-lead" in skill_flat
            and "Documentation Review" in skill_flat
            and boundary in skill_flat,
            name + " lost ASD-STE100 specialist routing",
        )


def validate_issue9_documentation_lifecycle(
    documentation_review: str,
    writing_checklist: str,
    workflows: str,
    engineering: str,
) -> None:
    """Keep one linguistic review and deterministic final validation."""
    policy_section = semantic_text(
        direct_section_content(
            engineering,
            "Documentation Review lifecycle",
            level=3,
        )
    ).casefold()
    skill_section = semantic_text(
        direct_section_content(
            documentation_review,
            "One Documentation Review",
        )
    ).casefold()
    checklist_section = semantic_text(writing_checklist).casefold()
    workflow_section = semantic_text(
        direct_section_content(
            workflows,
            "TT-DOC-001 workflow integration",
        )
    ).casefold()

    required_policy_concepts = (
        (
            (
                'write once → review once → if necessary, apply corrections '
                'once → record locked → validate → finish'
            ),
        ),
        (
            "only linguistic conformance review",
            "reviewer returns one complete verdict. the verdict is accept, "
            "approved_with_exact_corrections, or blocked",
        ),
        (
            "give all necessary exact replacements in that same review",
            "once against verified preimages",
            "do not add other wording or get another linguistic verdict",
        ),
        (
            (
                'blocked verdict lets the implementing agent make this one '
                'correction set'
            ),
            'preserve the initial verdict and receipt',
            (
                'record the completed lifecycle and linguistic acceptance as '
                'different results'
            ),
            'keep that question with its canonical subject owner',
        ),
        (
            (
                'each new result with schema version 3 records the full '
                'blockers array'
            ),
            "accept and approved_with_exact_corrections use an empty blockers "
            "array",
            "blocked uses a nonempty blockers array",
            "exact path",
            "frozen logical-unit identity",
            "finding",
            "formal issue 9 rule identifiers",
            "review receipt preserves the complete blockers array",
            "exact candidate and frozen review scope bindings",
            "blocked result with an empty blockers array is invalid",
            "preserve schema 1 and schema 2 historical results and receipts "
            "without migration",
        ),
        (
            (
                'it proves these identities: - source. - exact candidate. - '
                'frozen review scope. - receipt. - document state and initial '
                'review result - final content.'
            ),
            'only the frozen candidate and its one set of exact corrections',
            "does not judge linguistic conformance",
        ),
        (
            "do not review an untouched legacy document",
            "use the supplied git baseline to find each material change",
            "older review-state identity must not expand this scope",
            "review a new document in full",
        ),
        (
            "review only the complete logical units that contain those changes",
            "do not review unchanged legacy or accepted canonical prose again",
        ),
        (
            "durable review state at document level",
            'initial review result, and locked lifecycle status',
            "keep the meanings of existing schema 1 entries unchanged",
            "do not keep persistent sentence, paragraph, or logical-unit "
            "workflow state",
        ),
        (
            "reject a replacement review result or a change outside that set",
            (
                'different filename, reviewer, or candidate to start the same '
                'cycle again'
            ),
            "not a claim that the document received linguistic accept",
        ),
    )
    for concepts in required_policy_concepts:
        require(
            all(concept in policy_section for concept in concepts),
            "documentation policy lost simplified lifecycle control: "
            + " / ".join(concepts),
        )

    required_skill_concepts = (
        (
            "complete frozen review scope",
            "all applicable issue 9 requirements",
            "only linguistic conformance review",
        ),
        (
            "accept",
            "approved_with_exact_corrections",
            "blocked",
        ),
        (
            "all necessary exact replacements in this review",
            "path, byte range, and frozen preimage",
            "do not run a second documentation review",
        ),
        (
            "complete set of blocked findings in this review",
            "at least one finding",
            "for each finding, give the finding wording and exact path",
            "applicable formal issue 9 rule identifiers",
            "side, bounds, and sha-256 of the frozen logical unit",
            "set blocker_set_complete to true",
            "blockers array is empty",
        ),
        (
            "validates exact reviewed corrections against frozen preimages",
            "implementing agent applies those corrections once",
            "does not examine canonical prose for conformance",
            "change your verdict",
            (
                'record lifecycle completion in the locked state independently '
                'from linguistic acceptance'
            ),
            'unresolved question about a fact stays with its subject owner',
        ),
    )
    for concepts in required_skill_concepts:
        require(
            all(concept in skill_section for concept in concepts),
            "documentation review lost simplified lifecycle control: "
            + " / ".join(concepts),
        )

    required_checklist_concepts = (
        ("document class", "content category", "all applicable issue 9 requirements"),
        (
            "controlled vocabulary",
            "technical term",
            "controlled meaning",
            "part of speech",
        ),
        (
            "technical-term register",
            "technical-term category",
            "controlled vocabulary does not identify the tracktemplate item",
        ),
        ("person, tool, or system", "each operation"),
        ("each pronoun", "noun to which it refers", "state and result"),
        ("rule 2", "noun group"),
        ("different instruction", "condition before its instruction"),
        ("sentence construction", "paragraph structure"),
        ("all other applicable issue 9 requirements",),
        ("evidence claim", "source"),
        ("resolve all unresolved terminology",),
        (
            "for each blocked finding",
            "exact path",
            "frozen logical-unit identity",
            "finding",
            "applicable formal issue 9 rule identifiers",
        ),
        (
            "set contains all blocked findings",
            "blocked verdict",
            "set is not empty",
        ),
        ("complete logical unit",),
    )
    for concepts in required_checklist_concepts:
        require(
            all(concept in checklist_section for concept in concepts),
            "documentation checklist lost linguistic-review coverage: "
            + " / ".join(concepts),
        )
    for retired_concept in (
        "author-side assurance",
        "temporary author-review worklist",
        "read-only challenge",
    ):
        require(
            retired_concept not in checklist_section,
            "documentation checklist retained retired assurance machinery: "
            + retired_concept,
        )

    required_workflow_concepts = (
        "tracktemplate-documentation-review",
        "for new or materially changed canonical technical prose, use "
        "tracktemplate-technical-author-lead automatically",
        'write all candidate documents once',
        "freeze one exact candidate",
        (
            'use the document identity and supplied git baseline to identify '
            'the complete logical units that changed'
        ),
        "review a new document in full",
        "exclude unchanged legacy prose",
        "one independent documentation reviewer",
        "accept",
        "approved_with_exact_corrections",
        "blocked",
        "for blocked, record the complete finding set",
        "the finding set must not be empty",
        "for each finding, record its exact path and frozen logical-unit identity",
        "exact path",
        "frozen logical-unit identity",
        "formal issue 9 rule identifiers",
        'apply the set of exact corrections once against verified preimages',
        'record the locked state for the final content',
        'preserve the initial verdict and receipt',
        'do final deterministic validation',
        "do not repeat linguistic review",
        "finish the bounded d-gov-018 authoring and review lifecycle",
        "do not start another documentation, quality, publication, wording, or "
        "semantic review",
        (
            'write once and use one review. if necessary, apply one set of '
            'exact corrections. record the locked state. do final deterministic'
            ' validation. finish the cycle'
        ),
        (
            'blocked verdict lets the implementing agent make the one '
            'correction set'
        ),
        'completed lifecycle does not change the initial linguistic verdict',
        'do not use a replacement candidate to start the same cycle again',
        "cannot ask for or start another documentation review, wording pass, "
        "semantic reinterpretation, or improvement cycle",
        "only linguistic conformance review",
        "do not do a second documentation review",
        'identifies changes outside the one correction set',
        "does not give or change the linguistic verdict",
        "deterministic pre-check is only a review aid",
    )
    require(
        all(concept in workflow_section for concept in required_workflow_concepts),
        "AGENT_WORKFLOWS lost the simplified documentation lifecycle",
    )


def main() -> None:
    require(SKILLS_ROOT.is_dir(), "missing .agents/skills directory")

    skill_directories = sorted(path for path in SKILLS_ROOT.iterdir() if path.is_dir())
    require(skill_directories, "no repository skills found")

    names: list[str] = []
    markdown_documents: list[Path] = [
        AGENTS,
        WORKFLOWS,
        PRODUCT_VISION,
        ENGINEERING_POLICY,
        TERMINOLOGY,
    ]

    for directory in skill_directories:
        skill_file = directory / "SKILL.md"
        text = read(skill_file)
        fields = parse_frontmatter(skill_file, text)
        name = fields["name"]
        description = fields["description"]

        require(
            1 <= len(name) <= 64,
            f"skill name must contain between 1 and 64 characters: {name!r}",
        )
        require(
            1 <= len(description) <= 1024,
            (
                f"{skill_file.relative_to(ROOT)} description must contain "
                "between 1 and 1024 characters"
            ),
        )
        require(VALID_NAME_RE.fullmatch(name) is not None, f"invalid skill name: {name}")
        require(
            name == directory.name,
            f"skill name {name!r} does not match directory {directory.name!r}",
        )
        validate_skill_line_budget(skill_file, text)
        unexpected_entries = sorted(
            path.name
            for path in directory.iterdir()
            if path.name not in ALLOWED_SKILL_ENTRIES
        )
        require(
            not unexpected_entries,
            (
                f"{directory.relative_to(ROOT)} has unsupported skill entries: "
                + ", ".join(unexpected_entries)
            ),
        )
        validate_skill_resource_routing(directory, text)
        validate_progress_skill_metadata(directory, name)
        names.append(name)
        markdown_documents.extend(sorted(directory.rglob("*.md")))

    require(len(names) == len(set(names)), "duplicate skill names")

    workflows = read(WORKFLOWS)
    validate_progress_delivery_structure()
    validate_technical_author_lifecycle(
        read(
            SKILLS_ROOT
            / "tracktemplate-technical-author-lead"
            / "SKILL.md"
        ),
        read(
            SKILLS_ROOT
            / "tracktemplate-technical-author-lead"
            / "agents"
            / "openai.yaml"
        ),
        workflows,
    )
    ide_skill = read(
        SKILLS_ROOT / "tracktemplate-ide-workspace-alignment" / "SKILL.md"
    )
    continuation = read(SKILLS_ROOT / "tracktemplate-continue" / "SKILL.md")
    validate_reporting_contract(workflows, continuation)
    validate_reporting_mutations(workflows, continuation)
    validate_ide_workspace_alignment_contract(ide_skill, continuation)
    validate_ide_workspace_alignment_mutations(ide_skill, continuation)
    validate_continue_invocation_policy(workflows)
    validate_vision_led_workflows(workflows)
    validate_documentation_profile_routing(names, workflows)
    registered_headings = REGISTER_HEADING_RE.findall(workflows)
    registered_paths = REGISTER_PATH_RE.findall(workflows)
    path_names = [name for _, name in registered_paths]

    require(
        len(registered_headings) == len(set(registered_headings)),
        "duplicate skill heading in reference/AGENT_WORKFLOWS.md",
    )
    require(
        len(path_names) == len(set(path_names)),
        "duplicate skill path in reference/AGENT_WORKFLOWS.md",
    )
    require(
        set(registered_headings) == set(names),
        "skill register headings do not match .agents/skills directories",
    )
    require(
        set(path_names) == set(names),
        "skill register paths do not match .agents/skills directories",
    )

    for path_text, name in registered_paths:
        expected = ROOT / path_text
        require(expected.is_file(), f"registered skill path is missing: {path_text}")
        require(
            expected.parent.name == name,
            f"registered skill path/name mismatch: {path_text}",
        )

    agents = read(AGENTS)
    require(
        "reference/AGENT_WORKFLOWS.md" in agents,
        "AGENTS.md does not route to reference/AGENT_WORKFLOWS.md",
    )
    require(
        "reference/ENGINEERING_POLICY.md" in agents,
        "AGENTS.md does not route to reference/ENGINEERING_POLICY.md",
    )
    require(
        "reference/current/PHASE_EVIDENCE.md" in agents,
        "AGENTS.md does not route to the fixed current phase record",
    )
    require(
        "reference/PRODUCT_VISION.md" in agents,
        "AGENTS.md does not route to the canonical Product Vision",
    )
    require(
        100 <= len(agents.splitlines()) <= 140,
        "AGENTS.md must remain within its 100-140 line always-on budget",
    )
    require(
        len(agents.encode("utf-8")) < 12 * 1024,
        "AGENTS.md exceeded its 12 KiB always-on budget",
    )
    for name in names:
        require(
            f"${name}" in workflows,
            f"reference/AGENT_WORKFLOWS.md lacks invocation for ${name}",
        )
        require(
            f"${name}" not in agents,
            f"AGENTS.md duplicates specialist routing for ${name}",
        )

    validate_links(sorted(set(markdown_documents)))
    print("TrackTemplate agent-guidance validation passed")


if __name__ == "__main__":
    main()
