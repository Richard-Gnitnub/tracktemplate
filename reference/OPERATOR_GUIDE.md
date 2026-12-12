# TrackTemplate operator guide

These procedures cover the [tested development Addon](current/PHASE_EVIDENCE.md#phase-10-exit-3-acceptance-panel).
See the [project plan](PROJECT_PLAN.md) for beta status.

## Before installation

1. Get the Addon, its exact source identity and the approved FreeCAD host
   profile from the packaging owner. Get copies of the input documents for
   each workflow you will use.
2. Compare the FreeCAD build and its bundled components with that profile.
   See the [compatibility contract](contracts/phase1-compatibility.json).
   If you find a difference, stop and report it to the packaging owner.
3. Save your work and close FreeCAD. Keep a copy of the FreeCAD user data
   and the source documents before you install or update the Addon.

The installation tests used development Addon `0.1.0` on Flatpak FreeCAD
`1.1.4 R45039` with CPython `3.13.16` and Qt and PySide `6.11.3`.
That host profile had approval for the tests only.
The [installation evidence](current/PHASE_EVIDENCE.md#phase-10-exit-3-acceptance-panel)
identifies the exact package source and host.

## Install or update the Addon

### Direct installation

1. Find `Mod` in the FreeCAD user-data directory for the selected profile.
2. For an update, move the existing `tracktemplate_dev` directory to a
   backup location outside `Mod`.
3. Copy the supplied Addon directory to `Mod`. Use `tracktemplate_dev`
   as the directory name. Check that `package.xml` is directly inside
   `tracktemplate_dev`.

### Addon Manager with local Git

1. Use the local Git repository from the packaging owner as the Addon
   Manager source. Use the installation procedure for the supplied profile.
2. For an update, use the same Addon Manager installation and Git source.
   Check the installed version after Addon Manager completes the update.

The [Addon Manager test](current/PHASE_EVIDENCE.md#two-routes-for-addon-installation)
used its installation API with a local Git repository. Public catalogue
installation needs its own evidence.

## First start

1. Start FreeCAD. Select **TrackTemplate (Development)** in the Workbench
   selector.
2. Check that the **TrackTemplate** menu appears.
3. Open a copy of the supplied 360 mm Exit transition document.
   Check that FreeCAD opens the document and shows the saved Exit.
4. Close the copy. Keep the original document and the previous Addon.

## Workbench commands

Use working copies. The [command evidence](current/PHASE_EVIDENCE.md#phase-10-exit-1-acceptance-panel)
gives the tested inputs and results.

### Transitions

1. Open a document. Use **Create Transition** to enter the values for one
   Entry or Exit.
2. Select that transition in the active document. Use **Edit Transition**
   to change its values. Save to a new file if you want to keep the input.
3. With one transition selected, use **Validate Transition**. Check the
   result and the measured centreline length. If the check reports an
   error, keep the diagnostic with the document copy.

### Straight B8 reference turnout

1. Open the supplied straight centreline document. Select the centreline.
   Use **Create B8 Turnout** to create the straight Normal B8 record.
2. Select the turnout record. Use **Build B8 Reference Turnout**.
3. Select the reviewed folder with `models/B8-J2-X9-98-chairs.FCStd` and
   `fit/solid-fit-plan.json`. Check that the reference turnout opens in a
   separate document.

The [B8 source conditions](current/PHASE_EVIDENCE.md#build-b8-reference-turnout-in-the-workbench)
identify the required centreline and the limits of the reference model.

### Export one format

1. Start the command for your input.

   - For SET-001, make the prepared curved plain-line document active.
     Use **Core Generate SET-001**.
   - For XO-001, select the whole **XO-001 Integrated Cutting Profile**
     object in the active document tree. Use **Selected Export XO-001**.
     For STL or STEP, the document also needs the matching solid.

2. Select one available format. To change formats, clear the selected box
   first. Select **Include CSV inventory** if you need it.
3. Select **Choose output folder**. Select the parent folder for the
   export. For XO-001, read the confirmation about chair assignment and
   fit before you continue.
4. Check the result and open the reported output folder. For SET-001,
   keep the dependency manifest with the format files.

See the [export evidence](current/PHASE_EVIDENCE.md#exit-10-4-offline-validation-matrix)
for the validated SVG, DXF, STL and STEP inputs.
Keep the applicable source and notices with chair packages. See [NOTICE](../NOTICE.md).
The B8 model has reference-only status. Use the
[licensing boundaries](LICENSING_BOUNDARIES.md) for output use.

## If a check fails

- If the Workbench is missing, check the Addon location, installed version
  and FreeCAD host profile. Keep the FreeCAD diagnostic for the packaging
  owner.
- If a command is disabled, check the active Workbench, document and
  selection against the procedure.
- If export reports an error, keep the diagnostic and the document copy.
  Check the output location before you repeat the export.
- To return to a previous direct installation, close FreeCAD. Move the new
  Addon directory out of `Mod`. Put the saved previous directory back.
  Keep the source documents and user-data backup.
