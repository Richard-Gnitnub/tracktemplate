# TrackTemplate operator guide

For the internal RC1 test, use [direct installation](#direct-installation) only.
[D-P11-002](current/PHASE_EVIDENCE.md#phase-11-rc1-package-panel) identifies the Addon for this test.
The [project plan](PROJECT_PLAN.md) gives the release status.

## Before installation

1. Get the Addon and its source commit from the packaging owner.
   Get the approved test profile, the input files and the `companion` directory.
   Keep the source files. Use only copies for the tests.
2. Compare the FreeCAD and KDE Platform commits with the [approved host profile](current/PHASE_EVIDENCE.md#phase-10-beta-addon-admission-panel).
   Use Flatpak FreeCAD `1.1.4 R45039` with CPython `3.13.16` and Qt and PySide `6.11.3`.
   Use the contract in the Addon at `reference/contracts/phase1-compatibility.json`.
   If a value is different, stop. Tell the packaging owner about the difference.
3. Use **Save** for all open documents. Then stop FreeCAD.
4. Make a copy of the FreeCAD user data and the source documents.

Do not put the supplied `companion` directory in the Addon.
Open `companion/NOTICE.md` to read the licence and the two reference documents.
Keep `LICENSE`, `reference/PROVENANCE.md` and `reference/LICENSING_BOUNDARIES.md` in that directory.
The Addon does not contain the two reference documents.

## Addon installation and replacement

### Direct installation

1. Find `Mod` in the user data for the test profile.
   For a new installation, start with an empty `Mod` directory.
2. For a replacement, move the previous `tracktemplate_dev` directory to a location that is not in `Mod`.
   If you cannot move the directory, stop. Do not change the previous installation.
3. Put a copy of the supplied `tracktemplate_dev` directory in `Mod`.
   Make sure that `Mod/tracktemplate_dev/package.xml` shows TrackTemplate version `0.1.0`.
4. In `Mod/tracktemplate_dev`, use `sha256sum development-addon-manifest.json`.
   Compare the result with the [RC1 manifest SHA-256](current/PHASE_EVIDENCE.md#phase-11-rc1-package-panel).
   If the result is different from the RC1 value, do not start FreeCAD.
   Tell the packaging owner about the difference.
   If the values are different and you replaced an Addon, [restore the previous installation](#if-a-check-fails).

The beta has the same version number and a different manifest.

### Addon Manager with local Git

This procedure applies only to the [previous installation tests](current/PHASE_EVIDENCE.md#phase-10-exit-3-acceptance-panel).

1. Start FreeCAD with the supplied profile.
2. Use the local Git repository from the packaging owner as the Addon Manager source.
   Use the installation procedure that the packaging owner supplies for that profile.
3. If you replace an Addon, use the same Addon Manager installation and the same Git repository.
4. Make sure that the Addon has the correct version.
5. Stop FreeCAD before the first-start check.

The [Addon Manager test](current/PHASE_EVIDENCE.md#two-routes-for-addon-installation)
used the Addon Manager installation API with a local Git repository.
The test did not use the public catalogue.

## First start

1. For RC1, make sure that Richard gave approval for this FreeCAD test.
   Use the approved test profile with only this Addon in `Mod`.
   Start FreeCAD without access to the development checkout.
2. In the Workbench selector, select **TrackTemplate (Development)**.
3. Make sure that the **TrackTemplate** menu shows **Edit Transition**.
4. Open a copy of `inputs/exit/edited-transition.FCStd`.
   Make sure that the document contains one Exit.
   The [first start check](current/PHASE_EVIDENCE.md#rc1-installation-and-recovery) reads the saved data with the FreeCAD API.
   The identity for this Exit is `SET-001/curve-track/2/transition/exit`. The nominal length is 360 mm.
5. Do not use **Save**. Close the copy.

## Workbench commands

Use copies of the input documents. The [command evidence](current/PHASE_EVIDENCE.md#phase-10-exit-1-acceptance-panel)
gives the tested inputs and results.

### Transitions

1. Open a document. Use **Create Transition** to set the values for one Entry or Exit.
2. Use **Edit Transition** to show the red centreline.
3. Move the mouse pointer to the red centreline.
   If you use the standard FreeCAD shortcuts, push **G** two times to open **Clarify Selection**.
   In the `TransitionPreviewCentreline` menu, select the transition.
4. Use **Edit Transition** again. Make sure that the editor shows the correct identity and length.
   If **Apply** is not available, do steps 3 and 4 again.
   If you select only the transition object, **Apply** is not available.
5. Set the new length in **Transition length (mm)**. Select **Apply**.
   Use **Save As** with a different filename to keep the input file.
6. Close the new file. Open the new file again.
   In the active document, select one full transition object.
   Use **Validate Transition**.
   Read the result and the measured centreline length.
   If the result shows an error, keep the diagnostic with the document copy.

### Straight B8 reference turnout

For **Create B8 Turnout**, use a document with one straight centreline.
The `inputs/B8` directory does not contain this document.
The `inputs/B8` directory supplies the model and the plan for **Build B8 Reference Turnout** only.

1. Open a copy of the centreline document.
   The test used a 5000 mm centreline.
   The centreline started at X = 0 and Y = 0. Its direction was +X.
   The template width was 32 mm and the timber depth was 2 mm.
2. Select the centreline. Use **Create B8 Turnout** to make the straight Normal B8 record.
3. Select the new turnout record. Use **Build B8 Reference Turnout**.
4. Select `inputs/B8`. This directory must contain `models/B8-J2-X9-98-chairs.FCStd` and `fit/solid-fit-plan.json`.
5. Make sure that FreeCAD opens the reference turnout in a different document.

The [B8 source conditions](current/PHASE_EVIDENCE.md#build-b8-reference-turnout-in-the-workbench)
identify the required centreline and the limits of the reference model.

### Export one format

1. Start the command for your input.

   - For SET-001, make the prepared curved plain-line document active.
     Use **Core Generate SET-001**.
   - For XO-001, make sure that the active document contains the matching XO-001 solid.
     In the document tree, select the **XO-001 Integrated Cutting Profile** object.
     Use **Selected Export XO-001**.

2. Select one available format. To change the format, clear the selected box first.
   If the CSV file is necessary, select **Include CSV inventory**.
3. Select **Choose output folder**. Select the parent directory for the export.
   For XO-001, read the confirmation about chair assignment and fit before you continue.
4. Read the result. Open the output directory that the result identifies.
   For SET-001, keep the dependency manifest with the export files.

See the [export evidence](current/PHASE_EVIDENCE.md#exit-10-4-offline-validation-matrix)
for the validated SVG, DXF, STL and STEP inputs.
Keep the applicable source and notices with chair packages. See [NOTICE](../NOTICE.md).
The B8 model has reference-only status. Use the
[licensing boundaries](LICENSING_BOUNDARIES.md) for output use.

## If a check fails

- If FreeCAD does not show the Workbench, do a check of the Addon location,
  the Addon version and the FreeCAD host profile.
  Keep the FreeCAD diagnostic for the packaging owner.
- If a command is disabled, compare the active Workbench, document and
  selection with the procedure.
- If the export result shows an error, keep the diagnostic and the document copy.
  Before you export again, do a check of the output directory.
- To use a previous direct installation, stop FreeCAD.
  Move the replacement Addon directory out of `Mod`.
  Put the previous Addon directory in `Mod`.
  Keep the copies of the source documents and user data.
