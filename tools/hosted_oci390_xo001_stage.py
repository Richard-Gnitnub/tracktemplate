"""Rebind the pinned XO-001 Flatpak transfer for one isolated OCI check."""

from contextlib import ExitStack
import json
from pathlib import Path
from runpy import run_path
import signal

from tools import hosted_c12_bc_validation as controls
from tools import hosted_l1_private_validation as native
from tools import hosted_xo001_svg_validation as flatpak
from tools import stage_xo001_svg_workbench as stage


ROOT = Path(__file__).resolve().parents[1]
OCI_PROFILE_ID = "phase11-xo001-svg-oci-comparison-test-only"
OCI_STAGE_SHA256 = "7bcf8a23dac01259c9fd83d54b3eb89f83b5ab2585b0af9cf6371063d25ebcc7"
OCI_INSTALLED_SHA256 = "c218b3e65192b9c10ebc2c3de6072ee3e1d011e74c67fafed880eec6e0b156b8"
OCI_CONTRACT_SHA256 = "9dde8f583eaccb3eeeb538679d33b7e491172784a52699c5918cbed49fe7a4b4"

# Exact observations from independently reviewed readiness on 337abd0.
OCI_RUNTIME = {'coin': 'SIM Coin 4.0.3',
 'freecad': '1.1.4',
 'freecad_commit': '4fd3bf320d9566a27e60069fc8387448aaa3a094',
 'freecad_executable_sha256': '68ebdcdd1e90138155ab861bf980a526aaa3706feeaa7b2a7012092d9ddb2a36',
 'freecad_revision': '20260928 (Git shallow)',
 'inventories': {'archive': {'bytes': 526,
                             'nonempty_lines': 4,
                             'sha256': 'feb27fee84b7ff82b39280cc656e0b57626a3a231688d5ed30542cfa0c3b36c5'},
                 'bundle': {'bytes': 45617,
                            'nonempty_lines': 327,
                            'sha256': '899ec868df2441309b5e5d64e4c808af1061093bc392c4d2ceb8663814551b7d'},
                 'os': {'bytes': 9830,
                        'nonempty_lines': 166,
                        'sha256': 'a428ef71a8b142a9302c6854690c72ac08d7fa4e292cd2e6b3b190d64ee94c4a'}},
 'machine': 'x86_64',
 'opencascade': '7.8.1',
 'part_sha256': 'c0a063363f61e75ad36cf350b4ae8542583ab05db827134eb5cf6c1e8d3b4a26',
 'pivy': '0.6.9',
 'pyside': '6.8.3',
 'python': '3.11.14',
 'python_implementation': 'CPython',
 'qt': '6.8.3',
 'qt_binding': 'PySide6',
 'system': 'Linux'}
OCI_RENDERER = {'gui_up': True,
 'platform': 'xcb',
 'renderer': 'llvmpipe (LLVM 20.1.2, 256 bits)',
 'vendor': 'Mesa',
 'version': '4.5 (Compatibility Profile) Mesa 25.2.8-0ubuntu0.24.04.5',
 'widget_valid': True}



def _version_list(version):
    return [int(part) for part in version.split(".")]


def _test_contract():
    # These are the matcher fields of the installed test copy. The native
    # entry separately checks the full binary, inventory and renderer record.
    runtime = OCI_RUNTIME
    fields = {
        "schema_version": 1,
        "freecad.available": True,
        "freecad.coin_version": runtime["coin"],
        "freecad.opencascade_version": runtime["opencascade"],
        "freecad.pyside_version": runtime["pyside"],
        "freecad.qt_binding": runtime["qt_binding"],
        "freecad.qt_version": runtime["qt"],
        "freecad.version_info": _version_list(runtime["freecad"]),
        "platform.flatpak_id": "",
        "platform.machine": runtime["machine"],
        "platform.packaging": "native-or-unknown",
        "platform.system": runtime["system"],
        "python.implementation": runtime["python_implementation"],
        "python.version": runtime["python"],
        "python.version_info": _version_list(runtime["python"]),
    }
    return stage._json_bytes({"runtime_baseline": {"qualified_profiles": [{
        "exact_match": fields,
        "profile_id": OCI_PROFILE_ID,
        "status": "single-xo001-svg-oci-test-only",
    }]}})


def _prepare_test_copy(destination, scope):
    addon = destination / stage.ADDON_ROOT
    installed_path = addon / stage.addon_builder.MANIFEST_NAME
    installed = stage._read_transfer_file(installed_path, 64 * 1024)
    if stage._identity(installed)["sha256"] != stage.INSTALLED_MANIFEST_SHA256:
        raise ValueError("Original installed Addon does not match Flatpak proof")

    contract_path = addon / stage.CONTRACT
    stage._read_verified(contract_path, stage.TEST_CONTRACT_IDENTITY,
                         "Original copied Flatpak test contract")
    manifest = json.loads(installed)
    contract = _test_contract()
    contract_identity = stage._identity(contract)
    if contract_identity["sha256"] != OCI_CONTRACT_SHA256:
        raise ValueError("Copied OCI test contract differs from frozen identity")
    manifest["files"][stage.CONTRACT].update(contract_identity)
    installed = stage._json_bytes(manifest)
    installed_identity = stage._identity(installed)
    if installed_identity["sha256"] != OCI_INSTALLED_SHA256:
        raise ValueError("Installed OCI manifest differs from frozen identity")

    scope["inputs"][contract_path.relative_to(destination).as_posix()] = contract_identity
    scope["inputs"][installed_path.relative_to(destination).as_posix()] = installed_identity
    scope.update(
        profile_id=OCI_PROFILE_ID,
        runtime=OCI_RUNTIME,
        renderer=OCI_RENDERER,
        installed_manifest_sha256=OCI_INSTALLED_SHA256,
    )
    rebound = stage._json_bytes(scope)
    if stage._identity(rebound)["sha256"] != OCI_STAGE_SHA256:
        raise ValueError("OCI stage differs from frozen identity")

    # Both targets belong to the exclusive staging tree and have passed the
    # original identity checks. Restore read-only file modes before launch.
    for path, content in ((contract_path, contract), (installed_path, installed)):
        path.chmod(0o600)
        try:
            path.write_bytes(content)
        finally:
            path.chmod(0o400)
    verify_addon = run_path(str(destination / stage.WORKBENCH_HELPER))["_verify_addon"]
    files = verify_addon(addon, stage.SOURCE_COMMIT, OCI_INSTALLED_SHA256)
    if len(files) != 158 or scope["installed_file_count"] != len(files):
        raise ValueError("Installed OCI Addon file count differs")

    manifest_path = destination / stage.STAGE_MANIFEST
    manifest_path.write_bytes(rebound)
    manifest_path.chmod(0o400)
    return scope


def rebind(repository, destination, *, transfer):
    """Verify the original Flatpak transfer, then bind the staged OCI copy."""
    destination = Path(destination).absolute()
    with ExitStack() as rollback:
        scope = stage.rebind(
            repository, destination, transfer=transfer,
            stage_manifest_sha256=flatpak.MANIFEST["sha256"],
        )
        rollback.callback(stage._discard_stage, destination, destination.lstat())
        rebound = _prepare_test_copy(destination, scope)
        rollback.pop_all()
    return rebound


def acquire(work, token):
    """Use the original asset limits and record safe acquisition evidence."""
    controls._start(work, "acquire")
    record = {"status": "FAIL", "stage": "download"}
    private = work / "private"
    try:
        archive = private / "inputs.tar"
        previous = signal.signal(signal.SIGALRM, controls._asset_timeout)
        try:
            signal.alarm(flatpak.ACQUIRE_SECONDS)
            native.download_asset(flatpak.SOURCE, archive,
                                  maximum_bytes=flatpak.SOURCE["bytes"], token=token)
        finally:
            signal.alarm(0)
            signal.signal(signal.SIGALRM, previous)
        record["stage"] = "rebind"
        transfer = private / "transfer"
        flatpak._extract(archive, transfer)
        rebound = rebind(ROOT, private / "stage", transfer=transfer)
        record.update(
            status="PASS", stage="complete", asset=flatpak.SOURCE,
            source_commit=stage.SOURCE_COMMIT, fixture=stage.FIXTURE_IDENTITY,
            stage_manifest_sha256=OCI_STAGE_SHA256,
            installed_manifest_sha256=OCI_INSTALLED_SHA256,
            installed_file_count=rebound["installed_file_count"],
            test_contract_sha256=OCI_CONTRACT_SHA256,
        )
    finally:
        controls._record(work / "evidence/acquire-result.json", record)
    return record
