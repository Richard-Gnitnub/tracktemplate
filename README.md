# TrackTemplate

TrackTemplate is an in-development FreeCAD-native Workbench for the parametric
design, visualisation and production of model railway track templates.

See the [project plan](reference/PROJECT_PLAN.md) for the current phase and
acceptance status.

Use the [operator guide](reference/OPERATOR_GUIDE.md) for the tested
development Addon procedures.

## Repository orientation

- [Product vision](reference/PRODUCT_VISION.md)
- [Current project status](reference/PROJECT_PLAN.md)
- [Current phase evidence](reference/current/PHASE_EVIDENCE.md)
- [Capability matrix](reference/CAPABILITY_MATRIX.md)
- [Architecture](reference/ARCHITECTURE.md)
- [Engineering policy](reference/ENGINEERING_POLICY.md)
- [Validation strategy](reference/VALIDATION.md)
- [Licensing boundaries](reference/LICENSING_BOUNDARIES.md)
- [Provenance](reference/PROVENANCE.md)
- [Contributor and agent workflows](reference/AGENT_WORKFLOWS.md)

`AdvancedTurnout.FCMacro` is the immutable B14 legacy comparison oracle. The
long B15 macro is the accepted behavioural reference. `TrackTemplate.FCMacro`
and the modular `tracktemplate` package are the B16 development checkpoint.

## Development checks

The tracked CI workflow parses Python and macro sources and runs every
standalone validator in `tests/validate_*.py`. That matrix includes contract,
dependency-direction, frozen-hash, Markdown-link and project-progress controls.

FreeCAD host, real-GUI, persistence, exact-output and performance checks remain
separate evidence layers selected from [VALIDATION.md](reference/VALIDATION.md);
a green standalone CI run does not imply those checks passed.
