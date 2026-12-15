# TrackTemplate operator guide

Use these procedures for the [development Addon and test conditions](current/PHASE_EVIDENCE.md#phase-10-exit-3-acceptance-panel).
See the [project plan](PROJECT_PLAN.md) for beta status.

## Before installation

1. Get the Addon and its source commit from the packaging owner.
   Get the FreeCAD host profile with approval for the test.
   Get copies of the input documents for each workflow.
2. Compare the FreeCAD version, platform and bundled stack with that profile.
   See the [compatibility contract](contracts/phase1-compatibility.json).
   If you find a difference, stop. Tell the packaging owner about the difference.
3. Use **Save** for all documents with changes. Stop FreeCAD.
4. Make a copy of the FreeCAD user data and the source documents.

The installation tests used development Addon `0.1.0` on Flatpak FreeCAD
`1.1.4 R45039` with CPython `3.13.16` and Qt and PySide `6.11.3`.
That host profile had approval for the tests only.
The [installation evidence](current/PHASE_EVIDENCE.md#phase-10-exit-3-acceptance-panel)
gives the source commit and the host profile.

## Addon installation and replacement

### Direct installation

1. Find `Mod` in the FreeCAD user data for the supplied profile.
2. If you replace an Addon, move the previous `tracktemplate_dev` directory to a different location.
   Keep that location separate from `Mod`.
3. Put a copy of the supplied Addon directory in `Mod`.
   Use `tracktemplate_dev` as the directory name.
   Make sure that `package.xml` is in the top level of `tracktemplate_dev`.

### Addon Manager with local Git

1. Start FreeCAD with the supplied profile.
2. Use the local Git repository from the packaging owner as the Addon Manager source.
   Use the installation procedure that the packaging owner supplies for that profile.
3. If you replace an Addon, use the same Addon Manager installation and the same Git repository.
4. Make sure that the Addon has the correct version.
5. Stop FreeCAD before the first-start check.

The [Addon Manager test](current/PHASE_EVIDENCE.md#two-routes-for-addon-installation)
used the Addon Manager installation API with a local Git repository.
Use the applicable test evidence for installation from the public catalogue.

## First start

1. Start FreeCAD. Select **TrackTemplate (Development)** in the Workbench
   selector.
2. Make sure that FreeCAD shows the **TrackTemplate** menu.
3. Open a copy of the supplied 360 mm Exit document.
   Make sure that FreeCAD shows the Exit with a length of 360 mm.
4. Close the copy. Keep the source document and the previous Addon.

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

1. Open the supplied straight centreline document. Select the centreline.
   Use **Create B8 Turnout** to make the straight Normal B8 record.
2. Select the turnout record. Use **Build B8 Reference Turnout**.
3. Select the directory with `models/B8-J2-X9-98-chairs.FCStd` and
   `fit/solid-fit-plan.json`. Make sure that FreeCAD opens the reference turnout in a different document.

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
