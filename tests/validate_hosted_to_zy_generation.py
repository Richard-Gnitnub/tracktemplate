"""Exercise fixed ZY generation controls with inert process/file doubles."""

from copy import deepcopy
import hashlib
import importlib
import io
import json
import os
from pathlib import Path
import subprocess
import sys
import tarfile
import tempfile
import unittest
from unittest.mock import Mock, patch
from urllib.error import HTTPError


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))


def encoded(value):
    return (json.dumps(value, sort_keys=True, indent=2) + "\n").encode()


def identity(raw):
    return {"sha256": hashlib.sha256(raw).hexdigest(), "bytes": len(raw)}


def member(archive, name, raw, *, kind=tarfile.REGTYPE):
    item = tarfile.TarInfo(name)
    item.size, item.mode, item.type = len(raw), 0o600, kind
    archive.addfile(item, io.BytesIO(raw))


class ZyGenerationControls(unittest.TestCase):
    """Only inert shell syntax runs; no service/compiler/native/network."""

    def setUp(self):
        self.generation = importlib.import_module(
            "tools.hosted_to_zy_generation"
        )
        self.temporary = tempfile.TemporaryDirectory()
        self.addCleanup(self.temporary.cleanup)
        self.work = Path(self.temporary.name)
        (self.work / "evidence").mkdir()

    def input_archive(self, changes=(), *, linked=False):
        files = {"source/a.py": b"source\n", "x2/build_x2_zy.py": b"entry\n"}
        manifest = {
            "file_count": 2,
            "total_bytes": sum(map(len, files.values())),
            "files": [
                {"member": name, **identity(raw)}
                for name, raw in files.items()
            ],
        }
        raw = encoded(manifest)
        archive = self.work / "inputs.tar"
        with tarfile.open(archive, "x", format=tarfile.USTAR_FORMAT) as stream:
            member(stream, "known-input-manifest.json", raw)
            for name, data in files.items():
                member(
                    stream,
                    name,
                    data,
                    kind=tarfile.SYMTYPE if linked else tarfile.REGTYPE,
                )
            for name, data in changes:
                member(stream, name, data)
        return archive, raw, files

    def repository_response(self):
        response = io.BytesIO(encoded({
            "private": False,
            "full_name": self.generation.coordinator.INPUT_REPOSITORY,
            "owner": {"login": "Richard-Gnitnub"},
        }))
        response.status = 200
        return response

    def test_readiness_acquisition_authenticates_only_public_api_gets(self):
        g = self.generation
        fixture, manifest, files = self.input_archive()
        archive = fixture.read_bytes()
        metadata_url = (
            "https://api.github.com/repos/Richard-Gnitnub/tracktemplate"
        )
        asset_url = metadata_url + "/releases/assets/1"
        storage = "https://release-assets.githubusercontent.com/fixture"
        environment = {
            "GITHUB_SHA": "a" * 40,
            "GITHUB_RUN_ID": "22",
            "L1_ZY_ACQUISITION_TOKEN": "offline-token",
        }
        authorization = "Bearer offline-token"
        cases = ((False, False), (True, False), (True, True))
        for index, (redirect, damaged) in enumerate(cases):
            with self.subTest(redirect=redirect, damaged=damaged):
                work = self.work / str(index)
                (work / "evidence").mkdir(parents=True)
                data = b"!" + archive[1:] if damaged else archive
                responses = {
                    metadata_url: self.repository_response(),
                    asset_url: (
                        HTTPError(asset_url, 302, "redirect",
                                  {"Location": storage}, None)
                        if redirect else io.BytesIO(data)
                    ),
                    storage: io.BytesIO(data),
                }

                def open_request(request, *, timeout):
                    self.assertEqual(timeout, 30)
                    url = request.full_url
                    if (url != storage
                            and not request.get_header("Authorization")):
                        raise HTTPError(
                            url, 403, "quota exhausted", {
                                "X-RateLimit-Limit": "60",
                                "X-RateLimit-Remaining": "0",
                            }, None,
                        )
                    self.assertNotIn("L1_ZY_ACQUISITION_TOKEN", os.environ)
                    self.assertNotIn("Authorization", request.headers)
                    response = responses[url]
                    if isinstance(response, HTTPError):
                        raise response
                    return response

                opener = Mock()
                opener.open.side_effect = open_request
                with (
                    patch.dict(os.environ, environment, clear=True),
                    patch.multiple(
                        g,
                        MANIFEST_SHA256=identity(manifest)["sha256"],
                        ENTRY_SHA256=identity(
                            files["x2/build_x2_zy.py"]
                        )["sha256"],
                        INPUT_COUNT=len(files),
                        INPUT_BYTES=sum(map(len, files.values())),
                        ARCHIVE_SHA256=identity(archive)["sha256"],
                        ARCHIVE_BYTES=len(archive),
                    ),
                    patch.object(g.coordinator, "validate_host"),
                    patch.object(g.coordinator.urllib.request, "build_opener",
                                 return_value=opener),
                ):
                    (work / "control.json").write_bytes(encoded(self.control()))
                    if damaged:
                        with self.assertRaisesRegex(
                            ValueError, "Input archive changed"
                        ):
                            g.acquire("readiness", work)
                        self.assertFalse((work / "approved").exists())
                        self.assertFalse((work / "run-config.json").exists())
                    else:
                        g.acquire("readiness", work)
                        evidence = (
                            work / "evidence/input-verification.json"
                        ).read_text()
                        self.assertEqual(json.loads(evidence)["archive"],
                                         identity(archive))
                        self.assertNotIn("offline-token", evidence)
                        for name, raw in files.items():
                            self.assertEqual(
                                (work / "approved" / name).read_bytes(), raw
                            )
                expected = [(metadata_url, authorization),
                            (asset_url, authorization)]
                if redirect:
                    expected.append((storage, None))
                self.assertEqual([
                    (call.args[0].full_url,
                     call.args[0].get_header("Authorization"))
                    for call in opener.open.call_args_list
                ], expected)

    def test_acquisition_refusal_stops_without_retry_or_token_exposure(self):
        g = self.generation
        (self.work / "control.json").write_bytes(encoded(self.control()))
        token_name = "L1_ZY_ACQUISITION_TOKEN"
        cases = (
            ("readiness", "", None, 0),
            ("readiness", "offline-token", "metadata", 1),
            ("readiness", "offline-token", "asset", 2),
            ("native", "offline-token", "metadata", 1),
        )
        for stage, token, failed_request, count in cases:
            with self.subTest(stage=stage, failed_request=failed_request):
                body = Mock()
                refusal = HTTPError(
                    "https://api.github.com/SENSITIVE", 403, "SENSITIVE",
                    {"Authorization": "Bearer offline-token",
                     "Location": "https://SENSITIVE",
                     "X-RateLimit-Remaining": "0"}, body,
                )
                opener = Mock()
                opener.open.side_effect = (
                    [self.repository_response(), refusal] if count == 2
                    else [refusal]
                )
                environment = {"GITHUB_SHA": "a" * 40, "GITHUB_RUN_ID": "22",
                               token_name: token}
                with (
                    patch.dict(os.environ, environment, clear=True),
                    patch.object(g, "validate_control"),
                    patch.object(g.coordinator, "validate_host"),
                    patch.object(g.coordinator.urllib.request, "build_opener",
                                 return_value=opener),
                    self.assertRaises(ValueError) as caught,
                ):
                    g.acquire(stage, self.work)
                if failed_request is None:
                    self.assertEqual(str(caught.exception),
                                     "GitHub acquisition token unavailable")
                else:
                    self.assertEqual(str(caught.exception), (
                        f"Public {failed_request} request failed: "
                        '{"category":"http","headers":'
                        '{"X-RateLimit-Remaining":0},"status":403}'
                    ))
                    self.assertTrue(caught.exception.__suppress_context__)
                self.assertEqual(opener.open.call_count, count)
                for call in opener.open.call_args_list:
                    self.assertEqual(call.args[0].get_header("Authorization"),
                                     "Bearer offline-token")
                self.assertFalse((self.work / "inputs.tar").exists())
                self.assertFalse((self.work / "run-config.json").exists())
                body.read.assert_not_called()

    def test_workflow_token_is_read_only_and_limited_to_zy_acquire(self):
        workflow = (ROOT / ".github/workflows/l1-private-validation.yml").read_text()
        acquire = workflow.split("id: acquire\n", 1)[1].split("      - name:", 1)[0]
        self.assertIn("permissions:\n  contents: read\n  actions: read\n\n", workflow)
        self.assertEqual(workflow.count("permissions:"), 1)
        self.assertEqual(workflow.count("L1_ZY_ACQUISITION_TOKEN"), 1)
        self.assertEqual(workflow.count("github.token"), 1)
        self.assertIn(
            "env:\n          L1_ZY_ACQUISITION_TOKEN: >-\n"
            "            ${{ inputs.workload == 'to-zy-generation' && "
            "github.token || '' }}",
            acquire,
        )

    def test_fixed_scope_and_old_selectors(self):
        g = self.generation
        self.assertEqual(
            g.MANIFEST_SHA256,
            "3ff851541917e251809a5512348ae234b7499adca203bf4bde4263359d74667d",
        )
        self.assertEqual(
            g.ENTRY_SHA256,
            "e4fc8566f07651bc931b36d553a21e78eae40dd4b4f20d7b39b478034ec7c190",
        )
        self.assertEqual(g.INPUT_COUNT, 71)
        self.assertEqual(g.INPUT_BYTES, 4009495)
        self.assertEqual(g.ARCHIVE_BYTES, 4085760)
        from tools import hosted_l1_private_validation as native

        for value in ("l1", "to-single", "to-crossing", "to-zy-generation"):
            self.assertEqual(
                native.selected_workload(
                    {"TRACKTEMPLATE_NATIVE_WORKLOAD": value}
                ),
                value,
            )
        with self.assertRaises(ValueError):
            native.selected_workload({"TRACKTEMPLATE_NATIVE_WORKLOAD": "zy"})

    def test_exact_archive_and_exclusive_inputs(self):
        archive, raw, files = self.input_archive()
        g = self.generation
        with patch.multiple(
            g,
            MANIFEST_SHA256=identity(raw)["sha256"],
            INPUT_COUNT=2,
            INPUT_BYTES=sum(map(len, files.values())),
            ARCHIVE_BYTES=archive.stat().st_size,
        ):
            result = g.extract_inputs(archive, self.work / "approved")
            self.assertEqual(result, json.loads(raw))
            for name, data in files.items():
                self.assertEqual(
                    (self.work / "approved" / name).read_bytes(), data
                )
            with self.assertRaises((ValueError, FileExistsError)):
                g.extract_inputs(archive, self.work / "approved")

    def test_archive_refuses_extra_duplicate_traversal_and_links(self):
        cases = (
            ("extra", b"x"),
            ("source/a.py", b"source\n"),
            ("../escaped", b"x"),
            ("/absolute", b"x"),
            ("source//other", b"x"),
        )
        for index, change in enumerate(cases):
            with self.subTest(change=change):
                directory = self.work / str(index)
                directory.mkdir()
                previous = self.work
                self.work = directory
                archive, raw, files = self.input_archive((change,))
                self.work = previous
                with patch.multiple(
                    self.generation,
                    MANIFEST_SHA256=identity(raw)["sha256"],
                    INPUT_COUNT=2,
                    INPUT_BYTES=sum(map(len, files.values())),
                    ARCHIVE_BYTES=archive.stat().st_size,
                ):
                    with self.assertRaises(ValueError):
                        self.generation.extract_inputs(
                            archive, directory / "out"
                        )
                    self.assertFalse((directory / "out").exists())
        directory = self.work / "linked"
        directory.mkdir()
        previous, self.work = self.work, directory
        archive, raw, files = self.input_archive(linked=True)
        self.work = previous
        with patch.multiple(
            self.generation,
            MANIFEST_SHA256=identity(raw)["sha256"],
            INPUT_COUNT=2,
            INPUT_BYTES=sum(map(len, files.values())),
            ARCHIVE_BYTES=archive.stat().st_size,
        ):
            with self.assertRaises(ValueError):
                self.generation.extract_inputs(archive, directory / "out")

    def test_archive_changed_member_and_manifest_fail_before_extract(self):
        archive, raw, files = self.input_archive()
        data = archive.read_bytes()
        archive.write_bytes(data.replace(b"source\n", b"SOURCE\n"))
        with patch.multiple(
            self.generation,
            MANIFEST_SHA256=identity(raw)["sha256"],
            INPUT_COUNT=2,
            INPUT_BYTES=sum(map(len, files.values())),
            ARCHIVE_BYTES=archive.stat().st_size,
        ):
            with self.assertRaises(ValueError):
                self.generation.extract_inputs(archive, self.work / "out")
        self.assertFalse((self.work / "out").exists())

    def test_compiler_identity_is_actual_and_complete(self):
        g = self.generation
        driver = self.work / "fpc"
        backend = self.work / "ppcx64"
        config = self.work / "fpc.cfg"
        rtl = self.work / "system.ppu"
        for path in (driver, backend, config, rtl):
            path.write_bytes(path.name.encode())
        record = {
            "status": "PASS_COMPILER_READINESS",
            "version": "3.2.2",
            "package_version": "3.2.2+dfsg-32",
            "architecture": "x86_64",
            "compiler_path": str(driver),
            "binary_identity": identity(driver.read_bytes()),
            "package_provenance": {"packages": ["fixture-only"]},
            "toolchain_aliases": [
                {"path": str(driver), "resolved": str(driver)}
            ],
            "toolchain_files": [
                {
                    "path": str(path),
                    "role": role,
                    **identity(path.read_bytes()),
                }
                for path, role in (
                    (driver, "driver"),
                    (backend, "backend"),
                    (config, "config"),
                    (rtl, "rtl"),
                )
            ],
        }
        self.assertEqual(g.validate_compiler(record), driver)
        for field, value in (
            ("compiler_path", "fpc"),
            ("package_version", "3.2.2"),
            ("package_provenance", {}),
            ("toolchain_files", record["toolchain_files"][:-1]),
        ):
            with self.subTest(field=field):
                changed = deepcopy(record)
                changed[field] = value
                with self.assertRaises(ValueError):
                    g.validate_compiler(changed)
        backend.write_bytes(b"changed")
        with self.assertRaises(ValueError):
            g.validate_compiler(record)

    def _compiler_fixture(self):
        files = []
        for name, role in (("fpc", "driver"), ("ppcx64", "backend"),
                           ("fpc.cfg", "config"), ("system.ppu", "rtl")):
            path = self.work / name
            path.write_bytes(name.encode())
            files.append({"path": str(path), "role": role,
                          **identity(path.read_bytes())})
        driver = files[0]["path"]
        return {
            "status": "PASS_COMPILER_READINESS", "version": "3.2.2",
            "package_version": "3.2.2+dfsg-32", "architecture": "x86_64",
            "compiler_path": driver, "binary_identity": identity(b"fpc"),
            "package_provenance": {"fixture": True},
            "toolchain_files": files,
            "toolchain_aliases": [{"path": driver, "resolved": driver}],
        }

    def _compiler_failure(self, record):
        with self.assertRaises(ValueError) as raised:
            self.generation.validate_compiler(record)
        message = str(raised.exception)
        self.assertTrue(message.startswith("Compiler toolchain changed: "))
        self.assertLess(len(message), 8192)
        self.assertNotIn("\n", message)
        return json.loads(message.split(": ", 1)[1])

    def test_compiler_first_mismatch_reports_actual_bytes_and_stops(self):
        g = self.generation
        record = self._compiler_fixture()
        row = record["toolchain_files"][2]
        record["toolchain_files"] = [row, *record["toolchain_files"][:2],
                                     record["toolchain_files"][3]]
        path = Path(row["path"])
        path.write_bytes(b"changed actual bytes")
        Path(record["toolchain_files"][-1]["path"]).unlink()
        with patch.object(g, "identity", wraps=g.identity) as observed:
            result = self._compiler_failure(record)
        self.assertEqual(result["index"], 0)
        self.assertEqual(result["path"], str(path))
        self.assertEqual(result["role"], "config")
        self.assertEqual(result["expected"], identity(b"fpc.cfg"))
        self.assertEqual(result["actual"], identity(b"changed actual bytes"))
        self.assertEqual(result["config"]["expected"]["status"],
                         "unavailable")
        self.assertEqual([call.args[0] for call in observed.call_args_list],
                         [Path(record["compiler_path"]), path])

    def test_compiler_diagnostic_escapes_and_bounds_untrusted_fields(self):
        record = self._compiler_fixture()
        path = self.work / 'odd\n"\u202e.cfg'
        path.write_bytes(b"SECRET CONFIG CONTENT")
        for role in (None, True, 'role\n"\u202e' + "x" * 10000):
            with self.subTest(role_type=type(role).__name__):
                row = {"path": str(path), "role": role,
                       "sha256": "SECRET" * 10000, "bytes": True}
                changed = deepcopy(record)
                changed["toolchain_files"].insert(0, row)
                result = self._compiler_failure(changed)
                self.assertEqual(result["actual"],
                                 identity(b"SECRET CONFIG CONTENT"))
                self.assertEqual(result["expected"],
                                 {"bytes": None, "sha256": None})
                self.assertEqual(result["path"], str(path))
                self.assertNotIn("SECRET", json.dumps(result))
                self.assertNotIn("config", result)
                if type(role) is str:
                    self.assertEqual(result["role"], role[:64])
                    self.assertTrue(result["role_truncated"])
                else:
                    self.assertIsNone(result["role"])

        long_path = self.work
        for _ in range(6):
            long_path /= "p" * 100
        long_path.mkdir(parents=True)
        long_path /= "member"
        long_path.write_bytes(b"actual")
        changed = deepcopy(record)
        changed["toolchain_files"].insert(0, {
            "path": str(long_path), "role": "support", **identity(b"old"),
        })
        result = self._compiler_failure(changed)
        self.assertEqual(result["path"], str(long_path)[:512])
        self.assertTrue(result["path_truncated"])

    def test_compiler_timestamp_diagnostic_does_not_normalize_directives(self):
        g = self.generation
        record = self._compiler_fixture()
        row = record["toolchain_files"][2]
        path = Path(row["path"])
        header = (b"# Config file generated by fpcmkcfg on "
                  b"2026-11-14 - 01:00:00\n")
        remainder = b"# preceding\n#IFDEF CPUX86_64\n-Fu/rtl\n#ENDIF\n"
        original = b"# preceding\n" + header + remainder[12:]
        path.write_bytes(original)
        row.update(identity(original))
        with patch.object(g, "COMPILER_CONFIG_PATH", path):
            expected = g._compiler_config_diagnostic(path, identity(original))
            self.assertEqual(expected, {
                "status": "available", "header": identity(header),
                "remainder": identity(remainder),
            })
            row["config_diagnostic"] = expected
            for raw, same_remainder in (
                (original.replace(b"01:00:00", b"02:00:00"), True),
                (original.replace(b"#IFDEF", b"#IFNDEF"), False),
                (original.replace(b"-Fu/rtl", b"-Fu/other"), False),
                (original.replace(b"# preceding", b"# other comment"), False),
            ):
                with self.subTest(raw=raw):
                    path.write_bytes(raw)
                    actual = self._compiler_failure(record)["config"]
                    self.assertEqual(actual["expected"], expected)
                    self.assertEqual(actual["actual"]["remainder"]
                                     == expected["remainder"], same_remainder)
            # Matching fabricated derived values never override raw identity.
            row["config_diagnostic"] = actual["actual"]
            self._compiler_failure(record)

    def test_compiler_config_diagnostic_unavailable_is_not_admission(self):
        g = self.generation
        record = self._compiler_fixture()
        row = record["toolchain_files"][2]
        path = Path(row["path"])
        prefix = b"# Config file generated by fpcmkcfg on "
        header = prefix + b"2026-11-14 - 01:00:00\n"
        cases = (b"# no header\n", header + header, prefix + b"broken\n",
                 b" " + header, prefix + b"x" * 300 + b" - time\n",
                 header.rstrip(b"\n"), header + b"x" * 1024)
        with (
            patch.object(g, "COMPILER_CONFIG_PATH", path),
            patch.object(g.payload, "MAX_CONTROL_BYTES", 1024),
        ):
            for raw in cases:
                with self.subTest(size=len(raw)):
                    path.write_bytes(raw)
                    value = g._compiler_config_diagnostic(path, identity(raw))
                    self.assertEqual(value["status"], "unavailable")
                    self.assertNotIn("header", value)
                    self.assertNotIn("remainder", value)
                    self._compiler_failure(record)
            path.write_bytes(header)
            value = g._compiler_config_diagnostic(path, identity(b"stale"))
            self.assertEqual(value["status"], "unavailable")
            with patch.object(Path, "open", side_effect=OSError("SECRET")):
                value = g._compiler_config_diagnostic(path, identity(header))
            self.assertEqual(value["status"], "unavailable")
            self.assertNotIn("SECRET", json.dumps(value))

    def test_compiler_config_diagnostic_is_exact_path_and_role_only(self):
        g = self.generation
        record = self._compiler_fixture()
        row = record["toolchain_files"][2]
        path = Path(row["path"])
        path.write_bytes(
            b"# Config file generated by fpcmkcfg on date - time\n"
        )
        self.assertEqual(g._compiler_config_diagnostic(path, g.identity(path))
                         ["status"], "unavailable")
        with patch.object(g, "COMPILER_CONFIG_PATH", path):
            row["config_diagnostic"] = {"status": "available",
                                        "header": "SECRET" * 10000}
            result = self._compiler_failure(record)
            self.assertEqual(result["config"]["expected"]["status"],
                             "unavailable")
            self.assertNotIn("SECRET", json.dumps(result))
            row["role"] = "support"
            extra = dict(row, role="config", path=str(self.work / "absent"))
            record["toolchain_files"].append(extra)
            self.assertNotIn("config", self._compiler_failure(record))

    def test_compiler_capture_records_diagnostic_without_process_execution(
        self,
    ):
        g = self.generation
        fixture = self._compiler_fixture()
        path = self.work / "fpc.cfg"
        header = b"# Config file generated by fpcmkcfg on date - time\n"
        path.write_bytes(
            b"# before\n" + header + b"#IFDEF CPUX86_64\n-Fu/rtl\n"
        )
        for name in ("as", "ld"):
            (self.work / name).write_bytes(name.encode())
        actual_resolve = Path.resolve

        def resolve(item, *args, **kwargs):
            if str(item) == "/etc/fpc.cfg":
                return path
            return actual_resolve(item, *args, **kwargs)

        def command(args, deadline):
            self.assertEqual(deadline, 100.0)
            output = ""
            if args[:2] == ["dpkg-query", "-W"]:
                output = (args[-1]
                          + "\t3.2.2+dfsg-32\tamd64\tinstall ok installed")
            elif args[:2] == ["dpkg-query", "-L"]:
                output = "\n".join(row["path"] for row in
                                   fixture["toolchain_files"])
            elif args[-1] == "-iV":
                output = "3.2.2"
            elif args[-1] == "-iTP":
                output = "x86_64"
            return subprocess.CompletedProcess(args, 0, output, "")

        with (
            patch.object(g, "COMPILER_CONFIG_PATH", path),
            patch.object(g.shutil, "which", side_effect=lambda name: str(
                self.work / name)),
            patch.object(Path, "resolve", resolve),
            patch.object(g, "bounded_command", side_effect=command),
        ):
            record = g.capture_compiler(100.0)
        configs = [row for row in record["toolchain_files"]
                   if row["role"] == "config"]
        self.assertEqual(len(configs), 1)
        self.assertEqual(configs[0]["config_diagnostic"], {
            "status": "available", "header": identity(header),
            "remainder": identity(b"# before\n#IFDEF CPUX86_64\n-Fu/rtl\n"),
        })
        self.assertTrue(all(
            "config_diagnostic" not in row
            for row in record["toolchain_files"] if row["role"] != "config"
        ))

    def test_compiler_link_and_changed_ancestor_are_rejected(self):
        target = self.work / "target"
        target.write_bytes(b"compiler")
        link = self.work / "fpc"
        link.symlink_to(target)
        with self.assertRaises(ValueError):
            self.generation.compiler_path(link)
        parent = self.work / "alias"
        parent.symlink_to(self.work, target_is_directory=True)
        with self.assertRaises(ValueError):
            self.generation.compiler_path(parent / "target")

    def test_deadline_only_decreases_and_host_limits_are_exact(self):
        g = self.generation
        self.assertEqual(g.remaining_seconds(7300.0, 100.1), 7199)
        self.assertEqual(g.remaining_seconds(7300.0, 7000.9), 299)
        for now in (7299.1, 7300, 8000):
            with self.assertRaises(ValueError):
                g.remaining_seconds(7300, now)
        properties = g.preparation_properties(7199)
        for name, value in {
            "MemoryMax": str(4096 * 1024**2),
            "MemoryHigh": str(4096 * 1024**2),
            "MemorySwapMax": "0",
            "CPUQuota": "100%",
            "TasksMax": "128",
            "RuntimeMaxSec": "7199",
            "KillMode": "control-group",
            "Restart": "no",
            "LimitCORE": "0",
        }.items():
            self.assertEqual(properties[name], value)

    def test_live_resource_failures_stop_before_handoff(self):
        sample = {
            "memory.current": "100",
            "memory.peak": "100",
            "memory.swap.current": "0",
            "pids.current": "3",
            "memory.events": "high 0\nmax 0\noom 0\noom_kill 0\n",
            "cpu.stat": "usage_usec 10\n",
            "memory.pressure": "some avg10=0.00 avg60=0.00 avg300=0.00 total=0\nfull avg10=0.00 avg60=0.00 avg300=0.00 total=0\n",
            "cgroup.events": "populated 1\n",
            "cgroup.procs": "1\n2\n3\n",
        }
        host = {
            "MemAvailable": 13 * 1024**3,
            "SwapTotal": 0,
            "SwapFree": 0,
            "memory_pressure": sample["memory.pressure"],
        }
        self.generation.validate_sample(sample, host)
        for field, value in (
            ("memory.swap.current", "1"),
            ("memory.events", "high 1\nmax 0\noom 0\noom_kill 0\n"),
            ("pids.current", "129"),
            ("memory.peak", str(4096 * 1024**2 + 1)),
            ("cpu.stat", None),
            ("memory.pressure", "bad"),
        ):
            with self.subTest(field=field):
                changed = dict(sample, **{field: value})
                with self.assertRaises(ValueError):
                    self.generation.validate_sample(changed, host)
        with self.assertRaises(ValueError):
            self.generation.validate_sample(
                sample, dict(host, MemAvailable=8192 * 1024**2 - 1)
            )

    def test_native_never_starts_after_failed_or_unclean_preparation(self):
        g = self.generation
        for prep in (
            {"status": "FAIL", "cleanup": True},
            {"status": "PASS", "cleanup": False},
        ):
            with (
                self.subTest(prep=prep),
                patch.object(g, "run_preparation", return_value=prep),
                patch.object(g, "run_native") as native,
            ):
                with self.assertRaises(ValueError):
                    g.generation_sequence(self.work, {}, object(), 7200.0)
                native.assert_not_called()

    def test_native_receives_remaining_budget_and_same_lease(self):
        g = self.generation
        lease = object()
        with (
            patch.object(
                g,
                "run_preparation",
                return_value={
                    "status": "PASS",
                    "cleanup": True,
                },
            ),
            patch.object(g.time, "monotonic", return_value=7000.25),
            patch.object(
                g, "run_native", return_value={"status": "PASS"}
            ) as native,
        ):
            result = g.generation_sequence(self.work, {}, lease, 7300.0)
            self.assertEqual(result["native"], {"status": "PASS"})
            self.assertEqual(native.call_args.kwargs["seconds"], 299)
            self.assertIs(native.call_args.kwargs["lease"], lease)

    def construction_readiness(self):
        g = self.generation
        return {
            "status": "PASS",
            "stage": "readiness",
            "run_id": g.CONSTRUCTION_READINESS_RUN,
            "source_commit": g.CONSTRUCTION_READINESS_SOURCE,
            "manifest_sha256": g.MANIFEST_SHA256,
            "compiler": g.compiler_evidence.COMPILER_RECORD,
            "cleanup": True,
            "independent_review": "PASS",
            "evidence_sha256": g.CONSTRUCTION_READINESS_REVIEW_SHA256,
            "native_tests": 1,
            "skips": 0,
            "input_integrity": True,
            "runtime_profile_id": g.READINESS_PROFILE,
        }

    def test_construction_binds_only_reviewed_predecessor(self):
        g = self.generation
        record = self.construction_readiness()
        control = {"source_commit": "a" * 40, "compiler": record["compiler"]}
        g.validate_readiness(record, control, 22)
        for field, value in (
            ("source_commit", "c" * 40),
            ("run_id", 22),
            ("cleanup", False),
            ("stage", "native"),
            ("compiler", {}),
            ("evidence_sha256", "0" * 64),
            ("runtime_profile_id", g.pilot.EXPECTED_PROFILE),
            ("input_integrity", False),
        ):
            with self.subTest(field=field):
                changed = dict(record, **{field: value})
                with self.assertRaises(ValueError):
                    g.validate_readiness(changed, control, 22)
        with self.assertRaises(ValueError):
            g.validate_readiness(record, control, g.CONSTRUCTION_READINESS_RUN)

    def test_replacement_runtime_is_exact_and_not_ordinary_qualified(self):
        from tracktemplate import bootstrap

        g = self.generation
        record = {
            "freecad": {
                "available": True,
                "version_info": [1, 1, 4],
                "opencascade_version": "7.8.1",
                "qt_binding": "PySide6",
                "qt_version": "6.11.3",
                "pyside_version": "6.11.3",
                "coin_version": "SIM Coin 4.0.10",
            },
            "python": {
                "implementation": "CPython", "version_info": [3, 13, 16],
            },
            "platform": {
                "system": "Linux", "machine": "x86_64",
                "packaging": "flatpak", "flatpak_id": "org.freecad.FreeCAD",
            },
        }
        canonical = ROOT / "reference/contracts/phase1-compatibility.json"
        evaluation = bootstrap.evaluate_runtime(
            record, bootstrap.load_contract(canonical),
        )
        self.assertEqual(evaluation["status"], "unqualified")
        with self.assertRaises(bootstrap.RuntimeQualificationError):
            bootstrap.require_qualified_runtime(canonical, record)
        result = g.verify_readiness_runtime(record, evaluation)
        self.assertEqual(result["profile_id"], g.READINESS_PROFILE)
        self.assertEqual(len(result["observed"]), 12)
        self.assertEqual(result["ordinary_status"], "unqualified")
        for field, value in (
            ("qt_version", "6.11.2"),
            ("version_info", [True, 1, 4]),
            ("available", 1),
        ):
            with self.subTest(field=field):
                changed = deepcopy(record)
                changed["freecad"][field] = value
                with self.assertRaises(ValueError):
                    g.verify_readiness_runtime(changed, evaluation)
        with self.assertRaises(ValueError):
            g.verify_readiness_runtime(record, {"status": "qualified"})

    def test_failure_projection_preserves_only_first_failed_raw_request(self):
        g = self.generation
        generated = self.work / "generated"
        (generated / "generated-raw").mkdir(parents=True)
        rows = []
        for index, name in enumerate(("first", "second", "third")):
            rows.append(
                {"name": name, "request_identity": identity(name.encode())}
            )
            if index == 2:
                continue
            out = generated / "generated-raw" / (name + ".faces.json")
            err = generated / "generated-raw" / (name + ".stderr")
            out.write_bytes(
                b'{"status":"PASS","marker":"raw-success"}'
                if not index
                else b"original-partial"
            )
            err.write_bytes(b"" if not index else b"original-error")
            if not index:
                Path(str(out) + ".process.json").write_bytes(
                    encoded({"returncode": 0})
                )
        record = g.preserve_generation_failure(
            generated, rows, self.work / "evidence"
        )
        self.assertEqual(record["request"], "second")
        self.assertEqual(
            (self.work / "evidence/failed-request.stdout").read_bytes(),
            b"original-partial",
        )
        self.assertEqual(
            (self.work / "evidence/failed-request.stderr").read_bytes(),
            b"original-error",
        )
        self.assertFalse(
            any(
                b"raw-success" in p.read_bytes()
                for p in (self.work / "evidence").iterdir()
            )
        )

    def test_native_first_cause_allowlist_excludes_full_result(self):
        g = self.generation
        generated = self.work / "generated"
        (generated / "native-x2/components").mkdir(parents=True)
        for name, data in (
            (
                "native-x2/components/component-results.json",
                b'{"cause":"original"}',
            ),
            ("native-x2/ZY.failure.txt", b"original normalization traceback"),
            ("native-x2/result.json", b"private recipe and vertices"),
        ):
            (generated / name).write_bytes(data)
        result = g.preserve_native_failure(generated, self.work / "evidence")
        self.assertEqual(
            set(result), {"component-results.json", "ZY.failure.txt"}
        )
        self.assertEqual(
            (self.work / "evidence/ZY.failure.txt").read_bytes(),
            b"original normalization traceback",
        )
        self.assertFalse((self.work / "evidence/result.json").exists())

    def control(self):
        g = self.generation
        return {
            "schema": 1,
            "workload": g.WORKLOAD,
            "stage": "readiness",
            "scope_id": g.SCOPE,
            "source_commit": "a" * 40,
            "workflow_commit": "a" * 40,
            "manifest_sha256": g.MANIFEST_SHA256,
            "entry_sha256": g.ENTRY_SHA256,
            "execution_enabled": True,
            "independent_review": "PASS",
            "independent_review_sha256": "b" * 64,
            "dispatch_nonce": "c" * 32,
            "limits": g.resource_contract("readiness"),
            "handling_decision": {
                "status": "APPROVED",
                "sha256": g.OWNER_DECISION_SHA256,
                "manifest_sha256": g.MANIFEST_SHA256,
                "independent_review_sha256": "d" * 64,
            },
            "access_review": {
                "status": "PASS",
                "audited_at_utc": "2026-11-13T00:00:00Z",
                "owner": "Richard-Gnitnub",
                "environment": "l1-private-validation",
                "branches": ["main"],
                "tags": [],
                "input_repository": "Richard-Gnitnub/tracktemplate",
                "repository_public": True,
                "active_runs": 0,
                "queued_runs": 0,
                "waiting_runs": 0,
            },
            "recovery": {
                "status": "PASS",
                "manifest_sha256": g.MANIFEST_SHA256,
                "independent_review_sha256": "e" * 64,
                "source_commit": "a" * 40,
            },
            "source_publication": {
                "status": "PASS",
                "manifest_sha256": g.MANIFEST_SHA256,
                "independent_review_sha256": "f" * 64,
            },
            "input_archive": {
                "asset_id": 1,
                "sha256": g.ARCHIVE_SHA256,
                "bytes": g.ARCHIVE_BYTES,
            },
            "control_files_sha256": {
                name: hashlib.sha256((ROOT / name).read_bytes()).hexdigest()
                for name in g.CONTROL_FILES
            },
            "compiler": None,
            "compiler_record_asset": None,
            "readiness_review": None,
            "runtime_readiness_decision_sha256": g.READINESS_DECISION_SHA256,
        }

    def test_exact_owner_source_archive_and_serial_contract(self):
        g, control = self.generation, self.control()
        environment = {"GITHUB_SHA": "a" * 40, "GITHUB_RUN_ID": "22"}
        g.validate_control(control, "readiness", environment)
        cases = (
            (("execution_enabled",), 1),
            (("source_commit",), "0" * 40),
            (("independent_review_sha256",), "0" * 64),
            (("manifest_sha256",), "1" * 64),
            (("entry_sha256",), "2" * 64),
            (("handling_decision", "sha256"), "3" * 64),
            (("runtime_readiness_decision_sha256",), "3" * 64),
            (("input_archive", "sha256"), "4" * 64),
            (("input_archive", "bytes"), g.ARCHIVE_BYTES + 1),
            (("recovery", "source_commit"), "5" * 40),
            (("source_publication", "status"), "PENDING"),
            (("access_review", "repository_public"), False),
            (("access_review", "branches"), ["main", "other"]),
            (("access_review", "waiting_runs"), 1),
            (("access_review", "active_runs"), False),
            (("limits", "swap_bytes"), False),
            (("limits", "timeout_seconds"), 7200),
            (("compiler",), {"sha256": "7" * 64, "bytes": 4}),
        )
        for keys, value in cases:
            with self.subTest(keys=keys):
                changed = deepcopy(control)
                row = changed
                for key in keys[:-1]:
                    row = row[key]
                row[keys[-1]] = value
                with self.assertRaises(ValueError):
                    g.validate_control(changed, "readiness", environment)
        changed = deepcopy(control)
        changed["control_files_sha256"].pop(g.CONTROL_FILES[-1])
        with self.assertRaises(ValueError):
            g.validate_control(changed, "readiness", environment)
        changed = dict(control)
        del changed["runtime_readiness_decision_sha256"]
        with self.assertRaises(ValueError):
            g.validate_control(changed, "readiness", environment)
        changed = dict(control, stage="native", limits=g.resource_contract("native"))
        with self.assertRaisesRegex(ValueError, "scope or execution review"):
            g.validate_control(changed, "native", environment)

    def test_native_control_requires_exact_owner_and_compiler_artifact(self):
        g = self.generation
        control = self.control()
        del control["runtime_readiness_decision_sha256"]
        compiler = g.compiler_evidence.COMPILER_RECORD
        control.update(
            stage="native",
            limits=g.resource_contract("native"),
            construction_decision_sha256=g.CONSTRUCTION_DECISION_SHA256,
            readiness_review=self.construction_readiness(),
            compiler=compiler,
            compiler_record_asset={
                "artifact_id": g.compiler_evidence.READINESS_ARTIFACT_ID,
                **compiler,
            },
        )
        control["input_archive"]["asset_id"] = 745231450
        environment = {"GITHUB_SHA": "a" * 40, "GITHUB_RUN_ID": "22"}
        g.validate_control(control, "native", environment)
        for field, value in (
            ("construction_decision_sha256", g.READINESS_DECISION_SHA256),
            ("compiler", dict(compiler, bytes=compiler["bytes"] - 1)),
            ("compiler_record_asset", {"asset_id": 746032058, **compiler}),
            ("input_archive", dict(control["input_archive"], asset_id=1)),
        ):
            with self.subTest(field=field), self.assertRaises(ValueError):
                g.validate_control(dict(control, **{field: value}), "native", environment)

    def test_source_owner_rejects_identity_command_and_deadline_changes(self):
        g = self.generation
        intent = {
            "unit": "tracktemplate-zy-source-123.service",
            "seconds": 33,
            "command": ["/usr/bin/python3", "/fixed/entry.py"],
        }
        group = (
            f"/user.slice/user-{g.os.getuid()}.slice/user@{g.os.getuid()}.service/"
            "app.slice/" + intent["unit"]
        )
        state = {
            "Id": intent["unit"],
            "MainPID": "31415",
            "ControlPID": "0",
            "ProcessCommandLine": intent["command"],
            "ProcessStart": "12345",
            "ControlGroup": group,
            "InvocationID": "a" * 32,
            "KillMode": "control-group",
            "Restart": "no",
            "SendSIGKILL": "yes",
            "RuntimeMaxUSec": "33s",
            "TimeoutStopUSec": "5s",
            "ExecStart": "{ path=/usr/bin/python3 ; argv[]=/usr/bin/python3 /fixed/entry.py ; }",
        }
        owner = g.source_owner(state, intent)
        for key, value in (
            ("InvocationID", "b" * 32),
            ("ControlGroup", "/foreign"),
            ("RuntimeMaxUSec", "7200s"),
            ("KillMode", "process"),
            ("ExecStart", "{ argv[]=/bin/other ; }"),
        ):
            with self.subTest(key=key), self.assertRaises(ValueError):
                g.source_owner(dict(state, **{key: value}), intent, owner)

    def test_output_allowlist_and_same_run_primary_readback(self):
        g = self.generation
        for name in (
            "guard/control.json",
            "compiler-readiness.json",
            "failed-request.stdout",
            "component-results.json",
            "ZY.failure.txt",
            "x2-native-summary.json",
            "ZY-X2-Y.FCStd",
        ):
            g.evidence_name(name)
        for name in (
            "native-x2/result.json",
            "generated-raw/a.faces.json",
            "source/secret.py",
            "unexpected.txt",
            "../escape",
        ):
            with self.subTest(name=name), self.assertRaises(ValueError):
                g.evidence_name(name)
        (self.work / "evidence/assessment.json").write_bytes(
            b'{"status":"FAIL"}'
        )
        g.evidence_archive(self.work, self.work / "evidence.tar")
        with tarfile.open(self.work / "evidence.tar") as archive:
            self.assertEqual(
                set(archive.getnames()),
                {"evidence/assessment.json", "evidence-manifest.json"},
            )
        (self.work / "readback-primary").mkdir()
        (self.work / "readback-primary/evidence.tar").write_bytes(b"wrong")
        with (
            patch.dict(
                g.os.environ,
                {
                    "L1_PRIMARY_UPLOAD": "success",
                    "L1_PRIMARY_DOWNLOAD": "success",
                    "L1_PRIMARY_ID": "123",
                },
            ),
            patch.object(g, "cleanup_owned") as cleanup,
        ):
            self.assertEqual(g.publish(self.work), 1)
            cleanup.assert_not_called()

    def gate_state(self):
        g = self.generation
        command = [
            "/bin/sh",
            "-c",
            'kill -STOP "$$" || exit; exec "$@"',
            "zy-source",
            "/usr/bin/python3",
            "-B",
            "/fixed/entry.py",
        ]
        intent = {
            "unit": "tracktemplate-zy-source-123.service",
            "command": command,
            "seconds": 33,
            "lease_id": "lease",
        }
        state = {
            "Id": intent["unit"],
            "MainPID": "31415",
            "ControlPID": "0",
            "ControlGroup": (
                f"/user.slice/user-{g.os.getuid()}.slice/"
                f"user@{g.os.getuid()}.service/app.slice/" + intent["unit"]
            ),
            "InvocationID": "a" * 32,
            "KillMode": "control-group",
            "Restart": "no",
            "SendSIGKILL": "yes",
            "RuntimeMaxUSec": "33s",
            "TimeoutStopUSec": "5s",
            "ExecStart": (
                "{ path=/bin/sh ; argv[]=/bin/sh -c "
                'kill -STOP "$$" || exit; exec "$@" zy-source '
                "/usr/bin/python3 -B /fixed/entry.py ; "
                "ignore_errors=no ; start_time=[now] ; }"
            ),
            "ProcessCommandLine": command,
            "ProcessStart": "12345",
            "ProcessState": "T",
            "CgroupProcesses": ["31415"],
            "ActiveState": "active",
            "ExecMainExitTimestampMonotonic": "0",
        }
        return intent, state

    def test_real_service_gate_disables_expansion_and_stop_failure_refuses(
        self,
    ):
        g, launches = self.generation, []
        lease = Mock(lease_id="lease")
        lease.read.return_value = {}

        def capture(arguments, _deadline, **_kwargs):
            launches.append(arguments)
            raise ValueError("inert stop before any service execution")

        with (
            patch.object(g, "verify_inputs"),
            patch.object(g, "source_unit", return_value="unit.service"),
            patch.object(g, "remaining_seconds", return_value=33),
            patch.object(g, "show_unit", return_value={"MainPID": "0"}),
            patch.object(g, "bounded_command", side_effect=capture),
            patch.object(g, "source_cleanup", return_value={"cleanup": True}),
        ):
            result = g.run_preparation(
                self.work, {"stage": "readiness"}, lease, 999
            )
        self.assertEqual(result["status"], "FAIL")
        self.assertEqual(len(launches), 1)
        argv = launches[0]
        self.assertIn("--expand-environment=no", argv)
        script = argv[argv.index("/bin/sh") + 2]
        inert = subprocess.run(
            [
                "/bin/sh",
                "-c",
                "kill() { return 7; }; " + script,
                "zy-source",
                "/bin/sh",
                "-c",
                "printf UNAUTHORISED",
            ],
            capture_output=True,
            timeout=2,
            check=False,
        )
        self.assertNotEqual(inert.returncode, 0)
        self.assertEqual(inert.stdout, b"")

    def test_complete_gate_argv_and_cleanup_identity(self):
        g = self.generation
        intent, state = self.gate_state()
        properties = {
            key: value
            for key, value in state.items()
            if key
            not in (
                "ProcessCommandLine",
                "ProcessStart",
                "ProcessState",
                "CgroupProcesses",
            )
        }
        command = Mock(
            returncode=0,
            stdout="\n".join(
                key + "=" + value for key, value in properties.items()
            ),
        )
        raw = b"\0".join(arg.encode() for arg in intent["command"]) + b"\0"
        with (
            patch.object(g, "bounded_command", return_value=command),
            patch.object(g.guard, "_process_start", return_value="12345"),
            patch.object(Path, "read_bytes", return_value=raw),
            patch.object(
                Path,
                "read_text",
                side_effect=["State:\tT (stopped)", "31415\n"],
            ),
        ):
            observed = g.show_unit(intent["unit"], 105)
        self.assertEqual(observed["ProcessCommandLine"], intent["command"])
        self.assertEqual(observed["ProcessState"], "T")
        owner = g.source_owner(state, intent)
        for index, replacement in (
            (0, "/bin/other"),
            (2, "exec unwanted"),
            (6, "/different/entry.py"),
        ):
            changed = deepcopy(state)
            changed["ProcessCommandLine"][index] = replacement
            with self.subTest(index=index), self.assertRaises(ValueError):
                g.source_owner(changed, intent)
        ended = dict(
            state,
            MainPID="0",
            ControlGroup="",
            ProcessStart=None,
            ProcessCommandLine=None,
            ActiveState="inactive",
        )
        self.assertEqual(g.source_owner(ended, intent, owner), owner)
        with self.assertRaises(ValueError):
            g.source_owner(dict(ended, InvocationID="b" * 32), intent, owner)
        (self.work / "evidence/source-intent.json").write_bytes(
            encoded(intent)
        )
        (self.work / "evidence/source-ownership.json").write_bytes(
            encoded(owner)
        )
        with (
            patch.dict(g.os.environ, {"GITHUB_RUN_ID": "123"}),
            patch.object(g, "show_unit", side_effect=[state, ended]),
            patch.object(g, "bounded_command") as stop,
            patch.object(g.guard, "_empty", return_value=True),
        ):
            cleanup = g.source_cleanup(self.work)
        self.assertIs(cleanup["cleanup"], True)
        self.assertEqual(
            stop.call_args.args[0],
            ["systemctl", "--user", "stop", intent["unit"]],
        )
        # A command mismatch must not supply a cleanup owner.
        changed = dict(state, ProcessCommandLine=["/bin/other"])
        with self.assertRaises(ValueError):
            g.source_owner(changed, intent)

    def run_source_observation(
        self, name, *, terminal_changes=None, final_changes=None,
        host_changes=None, live_changes=None, no_live=False,
        final_group_present=False, deadline_expired=False,
    ):
        """Run the real monitor against inert service and kernel snapshots."""
        g = self.generation
        work = self.work / name
        (work / "evidence").mkdir(parents=True)
        lease = Mock(lease_id="lease")
        lease.read.return_value = {}
        sample = {
            "memory.current": "100", "memory.peak": "100",
            "memory.swap.current": "0", "pids.current": "1",
            "memory.events": "high 0\nmax 0\noom 0\noom_kill 0\n",
            "cpu.stat": "usage_usec 10\n",
            "memory.pressure": (
                "some avg10=0.00 avg60=0.00 avg300=0.00 total=0\n"
                "full avg10=0.00 avg60=0.00 avg300=0.00 total=0\n"
            ),
            "cgroup.events": "populated 1\n", "cgroup.procs": "31415\n",
        }
        host = {
            "MemAvailable": 13 * 1024**3, "SwapTotal": 0, "SwapFree": 0,
            "memory_pressure": sample["memory.pressure"],
        }
        final = dict.fromkeys(g.pilot.SAMPLE_FIELDS)
        final.update(final_changes or {})
        sample.update(live_changes or {})
        snapshots, present = {}, [True]
        clock = [100]
        samples = [final] if no_live else [sample, final]
        original_exists, original_read = Path.exists, Path.read_text
        limits = {
            "memory.max": str(4096 * 1024**2),
            "memory.high": str(4096 * 1024**2),
            "memory.swap.max": "0", "cpu.max": "100000 100000",
            "pids.max": "128",
        }

        def gate(_work, intent, _deadline):
            _, state = self.gate_state()
            state["ProcessCommandLine"] = intent["command"]
            state["ExecStart"] = (
                "{ argv[]=" + " ".join(intent["command"])
                + " ; ignore_errors=no ; }"
            )
            owner = g.source_owner(state, intent)
            snapshots["running"] = dict(state, ProcessState="S")
            snapshots["terminal"] = dict(
                state, MainPID="0", ControlGroup="", ProcessStart=None,
                ProcessCommandLine=None, ExecMainExitTimestampMonotonic="1",
                ExecMainCode="1", ExecMainStatus="0", Result="success",
                ActiveState="active", SubState="exited",
            )
            snapshots["terminal"].update(terminal_changes or {})
            return owner, state

        def show(_unit, _deadline):
            if not snapshots:
                return {"MainPID": "0"}
            return snapshots["terminal" if not present[0] else "running"]

        def measure(_group):
            value = samples.pop(0)
            if not samples:
                present[0] = final_group_present
                clock[0] = 134 if deadline_expired else 100
            return value

        def exists(path):
            if str(path).startswith("/sys/fs/cgroup/"):
                return present[0]
            return original_exists(path)

        def read_text(path, *args, **kwargs):
            if str(path).startswith("/sys/fs/cgroup/"):
                return limits[path.name]
            return original_read(path, *args, **kwargs)

        hosts = [dict(host, **(host_changes or {}))]
        if not no_live:
            hosts.insert(0, host)
        with (
            patch.dict(g.os.environ, {"GITHUB_RUN_ID": "123"}),
            patch.object(g, "verify_inputs"),
            patch.object(g, "wait_source_gate", side_effect=gate),
            patch.object(g, "show_unit", side_effect=show),
            patch.object(g, "bounded_command"),
            patch.object(g, "source_cleanup", return_value={"cleanup": True}),
            patch.object(g.guard, "_sample", side_effect=measure),
            patch.object(g, "host_sample", side_effect=hosts),
            patch.object(g.time, "monotonic", side_effect=lambda: clock[0]),
            patch.object(g.time, "sleep"),
            patch.object(Path, "exists", exists),
            patch.object(Path, "read_text", read_text),
        ):
            result = g.run_preparation(
                work, {"stage": "readiness"}, lease, 133
            )
        rows = [
            json.loads(line) for line in
            (work / "evidence/source-measurements.jsonl").read_text()
            .splitlines()
        ]
        self.assertEqual(rows[-1]["cgroup"], final if not samples else sample)
        return result, snapshots, rows

    def test_removed_source_group_refreshes_exact_terminal_evidence(self):
        _, live = self.gate_state()
        for index, group in enumerate(("", live["ControlGroup"])):
            with self.subTest(retained_group=group):
                result, states, rows = self.run_source_observation(
                    "race-" + str(index),
                    terminal_changes={"ControlGroup": group},
                )
                self.assertEqual(result["status"], "PASS", result["errors"])
                self.assertEqual(result["live_samples"], 1)
                self.assertEqual(
                    result["resource_accounting"], "sampled-lower-bound"
                )
                observed = result["removed_group_observation"]
                self.assertEqual(
                    observed["initial_state"], states["running"]
                )
                self.assertEqual(
                    observed["terminal_state"], states["terminal"]
                )
                self.assertEqual(observed["sample"], rows[-1]["cgroup"])
                self.assertIs(observed["group_removed"], True)

    def test_removed_group_requires_successful_unchanged_terminal_owner(self):
        changes = (
            {"InvocationID": "b" * 32}, {"MainPID": "991"},
            {"ControlPID": "991"}, {"ControlGroup": "/foreign"},
            {"ExecStart": "changed ; ignore_errors=no ; }"},
            {"RuntimeMaxUSec": "34s"},
            {"ExecMainExitTimestampMonotonic": "0"},
            {"ExecMainCode": "2"}, {"ExecMainStatus": "1"},
            {"Result": "timeout"},
        )
        for index, change in enumerate(changes):
            with self.subTest(change=change):
                result, _, _ = self.run_source_observation(
                    "terminal-" + str(index), terminal_changes=change
                )
                self.assertEqual(result["status"], "FAIL")
                self.assertTrue(result["errors"])

    def test_removed_group_never_excuses_telemetry_or_deadline_failures(self):
        cases = (
            {"no_live": True}, {"final_group_present": True},
            {"final_changes": {"memory.current": "1"}},
            {"host_changes": {"MemAvailable": 1}},
            {"host_changes": {"SwapTotal": 1}},
            {"host_changes": {"memory_pressure": "unavailable"}},
            {"live_changes": {"memory.events": "high 1\nmax 0\noom 0\n"}},
            {"deadline_expired": True},
        )
        for index, options in enumerate(cases):
            with self.subTest(options=options):
                result, _, _ = self.run_source_observation(
                    "resource-" + str(index), **options
                )
                self.assertEqual(result["status"], "FAIL")
                self.assertTrue(result["errors"])

    def cleanup_fixture(self, name):
        g = self.generation
        work = self.work / name
        (work / "evidence").mkdir(parents=True)
        intent, state = self.gate_state()
        owner = g.source_owner(state, intent)
        gone = dict(
            state, MainPID="0", ControlPID="0", ControlGroup="",
            InvocationID="", RuntimeMaxUSec="infinity", ExecStart="",
            ActiveState="inactive", SubState="dead", ProcessStart=None,
            ProcessCommandLine=None,
        )
        for filename, value in (
            ("source-intent.json", intent), ("source-ownership.json", owner),
        ):
            (work / "evidence" / filename).write_bytes(encoded(value))
        with (
            patch.dict(g.os.environ, {"GITHUB_RUN_ID": "123"}),
            patch.object(g, "show_unit", side_effect=[state, gone]),
            patch.object(g, "bounded_command") as stop,
            patch.object(g.guard, "_empty", return_value=True),
        ):
            first = g.source_cleanup(work)
        self.assertIs(first["cleanup"], True)
        self.assertIs(first["group_removed"], True)
        stop.assert_called_once()
        proof = {"status": "FAIL", "finalization": first}
        (work / "evidence/source-result.json").write_bytes(encoded(proof))
        return work, owner, gone, proof

    def test_repeated_cleanup_requires_prior_owned_removal_and_fresh_absence(
        self,
    ):
        g = self.generation
        work, owner, gone, _ = self.cleanup_fixture("repeat")
        original = (work / "evidence/source-result.json").read_bytes()
        with (
            patch.dict(g.os.environ, {"GITHUB_RUN_ID": "123"}),
            patch.object(g, "show_unit", return_value=gone),
            patch.object(g, "bounded_command") as stop,
            patch.object(g.guard, "_empty", return_value=True),
            patch.object(
                g.guard, "_process_start", side_effect=FileNotFoundError
            ),
        ):
            for _ in range(2):
                result = g.source_cleanup(work)
                self.assertIs(result["cleanup"], True, result["errors"])
                self.assertEqual(result["owner"], owner)
            stop.assert_not_called()
        self.assertEqual(
            (work / "evidence/source-result.json").read_bytes(), original
        )

    def test_repeated_cleanup_refuses_foreign_or_unproved_state(self):
        g = self.generation
        cases = (
            ("missing-proof", {}, None, True, None),
            ("changed-proof", {}, "owner", True, None),
            ("not-removed", {}, "group_removed", True, None),
            ("failed-proof", {}, "cleanup", True, None),
            ("foreign", {"InvocationID": "b" * 32}, None, True, None),
            ("pid", {"MainPID": "991"}, None, True, None),
            ("control", {"ControlPID": "991"}, None, True, None),
            ("group", {"ControlGroup": "/foreign"}, None, True, None),
            ("residue", {}, None, False, None),
            ("same-pid", {}, None, True, "12345"),
        )
        for name, change, corrupt, empty, process_start in cases:
            with self.subTest(name=name):
                work, _, gone, proof = self.cleanup_fixture(name)
                path = work / "evidence/source-result.json"
                if name == "missing-proof":
                    path.unlink()
                elif corrupt:
                    proof["finalization"][corrupt] = False
                    path.write_bytes(encoded(proof))
                with (
                    patch.dict(g.os.environ, {"GITHUB_RUN_ID": "123"}),
                    patch.object(
                        g, "show_unit", return_value=dict(gone, **change)
                    ),
                    patch.object(g, "bounded_command") as stop,
                    patch.object(g.guard, "_empty", return_value=empty),
                    patch.object(
                        g.guard, "_process_start", return_value=process_start
                    ),
                ):
                    result = g.source_cleanup(work)
                self.assertIs(result["cleanup"], False)
                self.assertTrue(result["errors"])
                stop.assert_not_called()

    def test_stop_gate_waits_for_same_pid_and_refuses_late_changes(self):
        g = self.generation
        intent, stopped = self.gate_state()
        running = dict(stopped, ProcessState="R")
        with (
            patch.object(g, "show_unit", side_effect=[running, stopped]),
            patch.object(g.time, "monotonic", return_value=100),
            patch.object(g.time, "sleep") as sleep,
            patch.object(g, "bounded_command") as command,
        ):
            owner, state = g.wait_source_gate(self.work, intent, 105)
        self.assertEqual(owner["pid"], 31415)
        self.assertEqual(state["ProcessState"], "T")
        sleep.assert_called_once()
        command.assert_not_called()
        for index, change in enumerate(
            (
                {"MainPID": "31416"},
                {"InvocationID": "b" * 32},
                {"ProcessStart": "changed"},
                {"CgroupProcesses": ["31415", "9"]},
                {"ExecMainExitTimestampMonotonic": "1"},
            )
        ):
            directory = self.work / str(index)
            (directory / "evidence").mkdir(parents=True)
            with (
                self.subTest(change=change),
                patch.object(
                    g,
                    "show_unit",
                    side_effect=[running, dict(stopped, **change)],
                ),
                patch.object(g.time, "monotonic", return_value=100),
                patch.object(g.time, "sleep"),
                patch.object(g, "bounded_command") as command,
                self.assertRaises(ValueError),
            ):
                g.wait_source_gate(directory, intent, 105)
            command.assert_not_called()
        directory = self.work / "timeout"
        (directory / "evidence").mkdir(parents=True)
        clock = [100]

        def late_wake(_seconds):
            clock[0] = 106

        with (
            patch.object(g, "show_unit", return_value=running),
            patch.object(g.time, "monotonic", side_effect=lambda: clock[0]),
            patch.object(g.time, "sleep", side_effect=late_wake),
            patch.object(g, "bounded_command") as command,
            self.assertRaises(ValueError),
        ):
            g.wait_source_gate(directory, intent, 105)
        command.assert_not_called()

    def test_partial_metadata_keeps_first_failure_bytes_before_cleanup(self):
        g = self.generation
        cases = (
            (b'{"returncode":', b'{"status":"FAIL"}'),
            (b"[]", b'{"status":"FAIL"}'),
            (b'{"returncode":0}', b"[]"),
            (None, b"original partial raw bytes"),
        )
        for index, (metadata, raw) in enumerate(cases):
            work = self.work / str(index)
            evidence = work / "evidence"
            evidence.mkdir(parents=True)
            generated = work / "generated"
            streams = generated / "generated-raw"
            streams.mkdir(parents=True)
            rows = [
                {
                    "name": name,
                    "request_identity": identity(name.encode()),
                    "historical_raw_identity": None,
                }
                for name in ("first", "second")
            ]
            (streams / "first.faces.json").write_bytes(b'{"status":"PASS"}')
            (streams / "first.faces.json.process.json").write_bytes(
                b'{"returncode":0}'
            )
            (streams / "first.stderr").write_bytes(b"")
            (streams / "second.faces.json").write_bytes(raw)
            (streams / "second.stderr").write_bytes(b"original stderr")
            if metadata is not None:
                (streams / "second.faces.json.process.json").write_bytes(
                    metadata
                )
            with self.subTest(metadata=metadata, raw=raw):
                result = g.preserve_generation_failure(
                    generated, rows, evidence
                )
                self.assertEqual(result["request"], "second")
                self.assertEqual(
                    (evidence / "failed-request.stdout").read_bytes(), raw
                )
                self.assertEqual(
                    (evidence / "failed-request.stderr").read_bytes(),
                    b"original stderr",
                )
                self.assertTrue(result["parse_limitations"])
                if metadata is not None:
                    self.assertEqual(
                        (
                            evidence / "failed-request.process.json"
                        ).read_bytes(),
                        metadata,
                    )
                self.assertNotIn(
                    "first.faces.json", [p.name for p in evidence.iterdir()]
                )

    def test_failed_stream_copy_blocks_staging_retirement(self):
        g = self.generation
        generated = self.work / "generated"
        streams = generated / "generated-raw"
        streams.mkdir(parents=True)
        (streams / "failed.faces.json").write_bytes(b"partial original")
        (streams / "failed.stderr").write_bytes(b"original error")
        rows = [
            {
                "name": "failed",
                "request_identity": identity(b"request"),
                "historical_raw_identity": None,
            }
        ]
        approved = self.work / "approved/x2"
        approved.mkdir(parents=True)
        (approved / "x2-generation-settings.json").write_bytes(
            encoded({"requests": rows})
        )
        (self.work / "evidence/process-finalization.json").write_bytes(
            encoded({"cleanup": True})
        )
        with patch.object(
            g, "preserve_copy", side_effect=OSError("copy failed")
        ):
            with self.assertRaises(OSError):
                g.preserve_generation_failure(
                    generated, rows, self.work / "evidence"
                )
        with (
            patch.object(g, "verify_inputs"),
            patch.object(g.shutil, "rmtree") as retire,
            self.assertRaises((ValueError, OSError)),
        ):
            g.cleanup_owned(self.work)
        retire.assert_not_called()
        self.assertEqual(
            (streams / "failed.faces.json").read_bytes(), b"partial original"
        )

    def _entry_import_probe(self, extra):
        # A separate -I interpreter reproduces ignored PYTHON* settings.
        script = r'''
import hashlib
import importlib
import json
import os
from pathlib import Path
import sys
import types

root, work, extra = Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3] == '1'
sys.path.insert(0, str(root))
sys.dont_write_bytecode = True
g = importlib.import_module('tools.hosted_to_zy_generation')
entry = importlib.import_module('tests.hosted_to_zy_generation_suite')
approved = work / 'approved'
package = approved / 'source/runtime/tracktemplate'
package.mkdir(parents=True)
record = {'freecad': {'available': True}, 'python': {}, 'platform': {}}
for dotted, value in g.READINESS_RUNTIME_FIELDS.items():
    section, name = dotted.split('.', 1)
    record[section][name] = value
files = {
    'source/runtime/tracktemplate/__init__.py': b'DEVELOPMENT_CHECKPOINT = "B16"\n',
    'source/runtime/tracktemplate/bootstrap.py': (
        (root / 'tracktemplate/bootstrap.py').read_bytes()
        + ('\nfrom pathlib import Path\n'
           'def runtime_record():\n'
           + ('    Path(__file__).with_name("unexpected.txt").write_text("x")\n'
              if extra else '')
           + '    return ' + repr(record) + '\n').encode()
    ),
    'source/runtime/reference/contracts/phase1-compatibility.json': (
        root / 'reference/contracts/phase1-compatibility.json'
    ).read_bytes(),
    'x2/build_x2_zy.py': b'raise AssertionError("construction invoked")\n',
}
rows = []
for name, raw in files.items():
    path = approved / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(raw)
    path.chmod(0o400)
    rows.append({'member': name, 'sha256': hashlib.sha256(raw).hexdigest(),
                 'bytes': len(raw)})
raw = json.dumps({'files': rows}).encode()
(approved / g.MANIFEST_MEMBER).write_bytes(raw)
g.MANIFEST_SHA256 = hashlib.sha256(raw).hexdigest()
config = {
    'stage': 'readiness', 'repository_root': str(root),
    'approved_directory': str(approved),
    'generated_directory': str(work / 'generated'),
    'evidence_directory': str(work / 'evidence'),
    'manifest_sha256': g.MANIFEST_SHA256, 'entry_sha256': g.ENTRY_SHA256,
    'runtime_readiness_decision_sha256': g.READINESS_DECISION_SHA256,
    'source_commit': 'a' * 40, 'run_id': 42,
}
config_path = work / 'run-config.json'
raw = json.dumps(config).encode()
config_path.write_bytes(raw)
os.environ['TRACKTEMPLATE_ZY_RUN_CONFIG'] = str(config_path)
os.environ['TRACKTEMPLATE_ZY_RUN_CONFIG_SHA256'] = (
    hashlib.sha256(raw).hexdigest()
)
sys.modules['FreeCAD'] = types.SimpleNamespace(listDocuments=lambda: {})
sys.dont_write_bytecode = False
sys.pycache_prefix = None
assert sys.flags.ignore_environment == 1
failure = None
try:
    entry.ZyGeneration('test_readiness').run_stage('readiness')
except ValueError as error:
    failure = str(error)
result = json.loads((work / 'evidence/native-result.json').read_text())
assert not list(approved.rglob('*.pyc')), (
    'Approved source import wrote bytecode'
)
assert not list(approved.rglob('__pycache__')), 'Approved source gained cache'
assert sys.dont_write_bytecode is True
if extra:
    assert failure == 'Approved staging membership changed', failure
    assert result['status'] == 'FAIL'
    assert 'Approved staging membership changed' in (
        work / 'evidence/native-failure.txt').read_text()
else:
    assert failure is None, failure
    assert result['status'] == 'PASS'
    assert result['input_bindings_unchanged'] is True
    assert result['geometry_constructed'] is False
    assert result['runtime_readiness']['ordinary_status'] == 'unqualified'
    assert result['runtime_readiness']['observed'] == g.READINESS_RUNTIME_FIELDS
assert not (work / 'generated').exists()
print('INERT_ENTRY_IMPORT_PASS')
'''
        result = subprocess.run(
            [sys.executable, "-I", "-c", script, str(ROOT),
             str(self.work), str(int(extra))],
            env={
                "PYTHONDONTWRITEBYTECODE": "1",
                "PYTHONPYCACHEPREFIX": str(self.work / "ignored-cache"),
            },
            capture_output=True, text=True, check=False, timeout=20,
        )
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("INERT_ENTRY_IMPORT_PASS", result.stdout)

    def test_embedded_entry_preserves_inputs_when_environment_is_ignored(self):
        self._entry_import_probe(False)

    def test_embedded_entry_still_refuses_unexpected_approved_member(self):
        self._entry_import_probe(True)

    def _run_finalization_case(self, name, *, stop_code=0, mutation=None,
                               query_error=None, stop_error=None,
                               cleanup=True, native_ok=True, fired=False,
                               intent_change=None, exhausted=False,
                               loaded_timer=False, post_mutation=None,
                               stop_stderr=None):
        from contextlib import ExitStack, contextmanager
        from types import SimpleNamespace

        g = self.generation
        work = self.work / name
        evidence = work / "evidence"
        evidence.mkdir(parents=True)
        (work / "control.json").write_bytes(encoded({
            "stage": "readiness", "source_commit": "a" * 40,
        }))
        (evidence / "compiler-readiness.json").write_bytes(encoded({}))
        native = evidence / "guard"
        native.mkdir()
        (native / "result.json").write_bytes(encoded({
            "cleanup_proved": cleanup,
        }))
        timer = "tracktemplate-zy-deadline-42"
        held = {"value": False}
        lease = SimpleNamespace(path=work / "lease", lease_id="b" * 32)
        clock = [100.0]
        stops, queries = [], []

        @contextmanager
        def acquire(_directory):
            held["value"] = True
            try:
                yield lease
            finally:
                held["value"] = False

        def arm(_work, actual_lease, deadline):
            self.assertIs(actual_lease, lease)
            intent = {
                "run_id": 42, "pid": g.os.getpid(), "process_start": "123",
                "lease_path": str(lease.path), "lease_id": lease.lease_id,
                "deadline": deadline, "source_commit": "a" * 40,
            }
            if intent_change:
                intent.update(intent_change)
            (evidence / "absolute-deadline.json").write_bytes(encoded(intent))
            (evidence / "absolute-deadline-armed.json").write_bytes(
                encoded({"unit": timer})
            )
            return timer

        def command(*args):
            if args[:2] == ("flatpak", "info"):
                if args[-2] == "--show-runtime":
                    return g.pilot.RUNTIME
                return (
                    g.pilot.OBSERVATION_APP_COMMIT
                    if args[-1] == g.guard.APP_ID
                    else g.pilot.OBSERVATION_RUNTIME_COMMIT
                )
            return ""

        def invoke(arguments, **kwargs):
            self.assertTrue(
                held["value"], "Lease released before cancellation"
            )
            self.assertGreater(kwargs["timeout"], 0)
            self.assertLessEqual(kwargs["timeout"], 10)
            if "stop" in arguments:
                stops.append(arguments)
                if stop_error:
                    raise stop_error
                stderr = (
                    f"Failed to stop {timer}.service: Unit {timer}.service "
                    "not loaded.\n"
                ) if stop_code else ""
                return subprocess.CompletedProcess(
                    arguments, stop_code, "original stop stdout",
                    stderr if stop_stderr is None else stop_stderr,
                )
            self.assertIn("show", arguments)
            unit = next(value for value in arguments
                        if value.endswith((".timer", ".service")))
            queries.append(unit)
            if query_error:
                raise query_error
            values = {
                "Id": unit, "LoadState": "not-found",
                "ActiveState": "inactive", "SubState": "dead", "Job": "",
            }
            if unit.endswith(".service"):
                values.update(MainPID="0", ControlPID="0", ControlGroup="",
                              InvocationID="", ExecMainCode="0",
                              ExecMainStatus="0")
            else:
                values["Unit"] = ""
                if loaded_timer:
                    values.update(LoadState="loaded", Unit=timer + ".service")
                    if not stops:
                        values.update(ActiveState="active", SubState="waiting")
            if post_mutation and stops:
                post_mutation(unit, values)
            if mutation:
                mutation(unit, values)
            fields = []
            for index, value in enumerate(arguments):
                if value in ("-p", "--property"):
                    fields.append(arguments[index + 1])
                elif value.startswith("--property="):
                    fields.append(value.split("=", 1)[1])
            raw = "\n".join(f"{key}={values[key]}" for key in fields
                            if key in values) + "\n"
            if name == "duplicate":
                raw += "Id=" + unit + "\n"
            if exhausted:
                clock[0] += 6
            return subprocess.CompletedProcess(arguments, 0, raw, "")

        def native_run(*_args, **_kwargs):
            if fired:
                (evidence / "absolute-deadline-fired.json").write_bytes(b"{}")
            return {"status": "PASS" if native_ok else "FAIL"}

        with ExitStack() as stack:
            for owner, attribute, value in (
                (g, "validate_control", Mock()),
                (g, "validate_compiler", Mock()),
                (g, "verify_inputs", Mock()),
                (g.coordinator, "validate_host", Mock()),
                (g.coordinator, "require_finalization_time", Mock()),
                (g.coordinator, "command", command),
                (g.guard, "acquire_validation_lease", acquire),
                (g.guard, "_residual", Mock()),
                (g.guard, "_process_start", lambda _pid: "123"),
                (g, "deadline_intent", arm),
                (g, "run_preparation", Mock(return_value={
                    "status": "PASS", "cleanup": True,
                })),
                (g, "run_native", native_run),
                (g, "source_cleanup", Mock(return_value={
                    "cleanup": cleanup, "errors": [],
                })),
                (g.subprocess, "run", invoke),
                (g.time, "monotonic", lambda: clock[0]),
            ):
                stack.enter_context(patch.object(owner, attribute, value))
            stack.enter_context(patch.dict(g.os.environ, {
                "GITHUB_RUN_ID": "42", "GITHUB_SHA": "a" * 40,
            }))
            code = g.run("readiness", work)
        self.assertFalse(held["value"])
        result = json.loads((evidence / "assessment.json").read_bytes())
        return code, result, stops, queries

    def test_run_cancels_deadline_with_lease_and_preserves_original_stop(self):
        for code, loaded in ((0, False), (5, False), (5, True)):
            with self.subTest(stop_code=code, loaded_timer=loaded):
                actual, result, stops, queries = self._run_finalization_case(
                    f"absent-{code}-{loaded}", stop_code=code,
                    loaded_timer=loaded,
                )
                self.assertEqual(actual, 0)
                self.assertEqual(result["status"], "PASS")
                self.assertEqual(len(stops), 1)
                self.assertEqual(set(queries), {
                    "tracktemplate-zy-deadline-42.timer",
                    "tracktemplate-zy-deadline-42.service",
                })
                proof = result["absolute_timer_stop"]
                self.assertEqual(proof["returncode"], code)
                self.assertEqual(proof["stdout"], "original stop stdout")
                self.assertEqual(proof["stderr"],
                                 ("Failed to stop tracktemplate-zy-deadline-42"
                                  ".service: Unit tracktemplate-zy-deadline-42"
                                  ".service not loaded.\n") if code else "")
                self.assertIs(proof["proved"], True)
                self.assertTrue(proof["observations"])
        actual, result, _, _ = self._run_finalization_case(
            "native-failed", stop_code=5, native_ok=False,
        )
        self.assertEqual(actual, 1)
        self.assertEqual(result["status"], "FAIL")
        self.assertTrue(result["errors"])
        self.assertIs(result["absolute_timer_stop"]["proved"], True)

    def test_run_refuses_uncertain_or_foreign_deadline_cancellation(self):
        def change(field, value, suffix=None):
            def mutate(unit, values):
                if suffix is None or unit.endswith(suffix):
                    if value is None:
                        values.pop(field, None)
                    else:
                        values[field] = value
            return mutate

        cases = (
            ("active", {"mutation": change("ActiveState", "active")}),
            ("foreign", {"mutation": change("Id", "foreign.timer")}),
            ("pending", {"mutation": change("Job", "17")}),
            ("missing", {"mutation": change("LoadState", None)}),
            ("unknown", {"mutation": change("LoadState", "error")}),
            ("duplicate", {}),
            ("live-pid", {"mutation": change("MainPID", "17", ".service")}),
            ("residue", {"mutation": change(
                "ControlGroup", "/foreign", ".service")}),
            ("query-timeout", {"query_error": subprocess.TimeoutExpired(
                ["systemctl", "show"], 1, output="partial query")}),
            ("query-error", {"query_error": OSError("query unavailable")}),
            ("stop-timeout", {"stop_error": subprocess.TimeoutExpired(
                ["systemctl", "stop"], 1, output="partial stop")}),
            ("stop-failed", {"stop_code": 1}),
            ("unrelated-exit5", {"stop_code": 5,
                                 "stop_stderr": "Permission denied\n"}),
            ("fired", {"fired": True}),
            ("cleanup-failed", {"cleanup": False}),
            ("foreign-intent", {"intent_change": {"run_id": 99}}),
            ("foreign-lease", {"intent_change": {"lease_id": "c" * 32}}),
            ("foreign-pid", {"intent_change": {"pid": 99}}),
            ("changed-start", {"intent_change": {"process_start": "999"}}),
            ("budget", {"exhausted": True}),
            ("replacement-after-stop", {"post_mutation": change(
                "Id", "foreign.service", ".service")}),
            ("active-after-stop", {"loaded_timer": True,
                                   "post_mutation": change(
                                       "ActiveState", "active", ".timer")}),
        )
        for name, options in cases:
            with self.subTest(name=name):
                code, result, stops, _ = self._run_finalization_case(
                    name, **options,
                )
                self.assertEqual(code, 1)
                self.assertEqual(result["status"], "FAIL")
                self.assertFalse(result.get("absolute_timer_stop", {}).get(
                    "proved", False))
                if name in ("query-timeout", "stop-timeout"):
                    self.assertIn("partial " + name.split("-")[0],
                                  json.dumps(result))
                if name in ("foreign", "foreign-intent", "foreign-lease",
                            "foreign-pid", "changed-start", "cleanup-failed",
                            "fired"):
                    self.assertEqual(stops, [])

    def _config_install_fixture(self, name="run"):
        g = self.generation
        work = self.work / name
        work.mkdir()
        (work / "evidence").mkdir()
        source = self.work / (name + ".cfg")
        body = b"#IFDEF CPUX86_64\n-Fu/usr/lib/fpc/units\n#ENDIF\n"
        header = b"# Config file generated by fpcmkcfg on 2026-11-14 - 02:25:41\n"
        source.write_bytes(header + body)
        return g, work, source, header, body

    def test_config_install_preserves_body_and_is_deterministic(self):
        outputs = []
        fixed = b"# Config file generated by fpcmkcfg on TrackTemplate - deterministic\n"
        for number, timestamp in enumerate((b"02:25:41", b"02:42:49")):
            g, work, source, header, body = self._config_install_fixture(
                "deterministic" + str(number)
            )
            original = header.replace(b"02:25:41", timestamp) + body
            source.write_bytes(original)
            with patch.object(g, "COMPILER_CONFIG_PATH", source), patch.object(
                g, "COMPILER_CONFIG_REMAINDER", identity(body)
            ):
                receipt = g.prepare_compiler_config(work)
                copied = work / "compiler-config/fpc.cfg"
                outputs.append(copied.read_bytes())
                self.assertEqual(outputs[-1], fixed + body)
                self.assertEqual(source.read_bytes(), original)
                self.assertEqual(copied.stat().st_mode & 0o777, 0o400)
                self.assertEqual(receipt["original"], identity(original))
                self.assertEqual(receipt["remainder"], identity(body))
                self.assertEqual(receipt["prepared"], identity(fixed + body))
                with self.assertRaises(ValueError):
                    g.verify_compiler_config(work)
                source.write_bytes(copied.read_bytes())
                self.assertEqual(g.verify_compiler_config(work),
                                 identity(fixed + body))
        self.assertEqual(outputs[0], outputs[1])

    def test_config_install_refuses_other_content_or_ambiguous_header(self):
        for index, change in enumerate(("body", "missing", "duplicate",
                                        "malformed", "oversized")):
            g, work, source, header, body = self._config_install_fixture(
                "invalid" + str(index)
            )
            candidates = {
                "body": header + body.replace(b"#IFDEF", b"#IFNDEF"),
                "missing": body,
                "duplicate": header + header + body,
                "malformed": header.replace(b" - ", b"\x00") + body,
                "oversized": header + b"x" * (g.payload.MAX_CONTROL_BYTES + 1),
            }
            source.write_bytes(candidates[change])
            with patch.object(g, "COMPILER_CONFIG_PATH", source), patch.object(
                g, "COMPILER_CONFIG_REMAINDER", identity(body)
            ), self.subTest(change=change), self.assertRaises(ValueError):
                g.prepare_compiler_config(work)
            self.assertFalse((work / "compiler-config").exists())
            self.assertEqual(source.read_bytes(), candidates[change])

    def test_config_install_refuses_links_or_occupied_staging(self):
        g, work, source, header, body = self._config_install_fixture()
        linked = self.work / "alias.cfg"
        linked.symlink_to(source)
        with patch.object(g, "COMPILER_CONFIG_PATH", linked), patch.object(
            g, "COMPILER_CONFIG_REMAINDER", identity(body)
        ), self.assertRaises(ValueError):
            g.prepare_compiler_config(work)
        (work / "compiler-config").mkdir()
        marker = work / "compiler-config/keep"
        marker.write_bytes(b"existing")
        with patch.object(g, "COMPILER_CONFIG_PATH", source), patch.object(
            g, "COMPILER_CONFIG_REMAINDER", identity(body)
        ), self.assertRaises((ValueError, FileExistsError)):
            g.prepare_compiler_config(work)
        self.assertEqual(marker.read_bytes(), b"existing")
        self.assertEqual(source.read_bytes(), header + body)

    def test_config_install_rechecks_copy_receipt_and_installed_bytes(self):
        for index, change in enumerate(("copy", "receipt", "installed",
                                        "linked-copy", "linked-work")):
            g, work, source, header, body = self._config_install_fixture(
                "tamper" + str(index)
            )
            with patch.object(g, "COMPILER_CONFIG_PATH", source), patch.object(
                g, "COMPILER_CONFIG_REMAINDER", identity(body)
            ):
                g.prepare_compiler_config(work)
                copied = work / "compiler-config/fpc.cfg"
                source.write_bytes(copied.read_bytes())
                if change == "copy":
                    copied.chmod(0o600)
                    copied.write_bytes(copied.read_bytes() + b"#IFDEF EVIL\n")
                elif change == "receipt":
                    receipt = work / "evidence/compiler-config-preparation.json"
                    value = json.loads(receipt.read_bytes())
                    value["prepared"] = identity(b"forged")
                    receipt.write_bytes(encoded(value))
                elif change == "installed":
                    source.write_bytes(header + body)
                elif change == "linked-copy":
                    copied.unlink()
                    copied.symlink_to(source)
                else:
                    alias = self.work / "linked-work"
                    alias.symlink_to(work, target_is_directory=True)
                    work = alias
                with self.subTest(change=change), self.assertRaises(ValueError):
                    g.verify_compiler_config(work)

    def test_config_install_preserves_preimage_when_source_changes(self):
        g, work, source, header, body = self._config_install_fixture()
        original_write = g.write

        def changed_source(path, value):
            original_write(path, value)
            source.write_bytes(header + body + b"-dCHANGED\n")

        with patch.object(g, "COMPILER_CONFIG_PATH", source), patch.object(
            g, "COMPILER_CONFIG_REMAINDER", identity(body)
        ), patch.object(g, "write", side_effect=changed_source):
            with self.assertRaises(ValueError):
                g.prepare_compiler_config(work)
        receipt = json.loads((work / "evidence/compiler-config-preparation.json")
                             .read_bytes())
        self.assertEqual(receipt["original"], identity(header + body))
        self.assertEqual(receipt["remainder"], identity(body))

    def test_config_copy_is_not_published_and_early_failure_cleans_it(self):
        g, work, source, header, body = self._config_install_fixture()
        with patch.object(g, "COMPILER_CONFIG_PATH", source), patch.object(
            g, "COMPILER_CONFIG_REMAINDER", identity(body)
        ):
            g.prepare_compiler_config(work)
        (work / "evidence/process-finalization.json").write_bytes(encoded({
            "cleanup": True, "source": {"never_started": True},
            "native": {"never_started": True},
        }))
        archive = work / "evidence.tar"
        g.evidence_archive(work, archive)
        with tarfile.open(archive) as stream:
            self.assertEqual(set(stream.getnames()), {
                "evidence/compiler-config-preparation.json",
                "evidence/process-finalization.json", "evidence-manifest.json",
            })
            receipt = stream.extractfile(
                "evidence/compiler-config-preparation.json"
            ).read()
            self.assertNotIn(header.strip(), receipt)
            self.assertNotIn(body.strip(), receipt)
        cleanup = g.cleanup_owned(work)
        self.assertTrue(cleanup["cleanup"])
        self.assertEqual([row["member"] for row in cleanup["removed_files"]],
                         ["compiler-config/fpc.cfg"])
        self.assertFalse((work / "compiler-config").exists())
        self.assertEqual(source.read_bytes(), header + body)

    def test_workflow_installs_only_fixed_config_between_unprivileged_checks(self):
        workflow = (ROOT / ".github/workflows/l1-private-validation.yml").read_text()
        section = workflow.split("id: install", 1)[1].split(
            "- name: Acquire only", 1
        )[0]
        prepare = "python3 tools/hosted_to_zy_generation.py compiler-config-prepare"
        install = 'sudo install -T -o root -g root -m 644 -- "$l1_work/compiler-config/fpc.cfg" /etc/fpc-3.2.2.cfg'
        verify = "python3 tools/hosted_to_zy_generation.py compiler-config-verify"
        self.assertLess(section.index("fp-compiler-3.2.2=3.2.2+dfsg-32"),
                        section.index(prepare))
        self.assertLess(section.index(prepare), section.index(install))
        self.assertLess(section.index(install), section.index(verify))
        self.assertEqual(section.count(install), 1)
        self.assertNotIn("sudo python", section)
        self.assertIn("timeout-minutes: 9", section)

    def test_import_safe_native_suite_and_readiness_has_no_construction(self):
        entry = importlib.import_module("tests.hosted_to_zy_generation_suite")
        self.assertTrue(hasattr(entry.ZyGeneration, "test_readiness"))
        self.assertTrue(hasattr(entry.ZyGeneration, "test_native"))
        self.assertNotIn("FreeCAD", sys.modules)
        self.assertNotIn("Part", sys.modules)
        self.assertNotIn("PySide6", sys.modules)


class RuntimeDownloadDiagnostics(unittest.TestCase):
    """Read producer-shaped journal doubles; never install a runtime."""

    def setUp(self):
        self.generation = importlib.import_module(
            "tools.hosted_to_zy_generation"
        )
        self.boot = "a" * 32
        self.start, self.end = 1795160000000000, 1795160001000000
        self.url = "https://dl.flathub.org/repo/objects/ab/" + "c" * 62 + ".filez"
        self.row = {
            "MESSAGE_ID": "f02bce89a54e4efab3a94a797d26204a",
            "OSTREE_REMOTE": "flathub", "OSTREE_URL": self.url,
            "MESSAGE": self.message(self.url), "_BOOT_ID": self.boot,
            "_UID": "0", "_EXE": "/usr/bin/flatpak", "_PID": "1234",
            "__REALTIME_TIMESTAMP": str(self.start + 123),
        }

    @staticmethod
    def message(url, status=404):
        return (f"libostree HTTP error from remote flathub for <{url}>: "
                f"Server returned HTTP {status}")

    def project(self, rows):
        raw = b"".join(json.dumps(row).encode() + b"\n" for row in rows)
        return self.generation._runtime_download_projection(
            raw, self.boot, self.start, self.end
        )

    def test_scoped_producer_record_projects_url_status_without_message(self):
        result = self.project([self.row])
        self.assertEqual(result, {
            "available": True, "correlation": "boot-time-executable",
            "boot_id": self.boot, "start_us": self.start, "end_us": self.end,
            "pid": 1234, "records": [{
                "url": self.url, "status": 404,
                "timestamp_us": self.start + 123,
            }],
        })
        for suffix in ("commit", "commitmeta", "dirtree", "dirmeta",
                       "tombstone-commit"):
            row = deepcopy(self.row)
            row["OSTREE_URL"] = self.url.replace("filez", suffix)
            row["MESSAGE"] = self.message(row["OSTREE_URL"], 503)
            self.assertEqual(self.project([row])["records"][0]["status"], 503)
        delta = "https://dl.flathub.org/repo/deltas/ab/" + "A" * 41 + "/0"
        row = {**self.row, "OSTREE_URL": delta, "MESSAGE": self.message(delta)}
        self.assertEqual(self.project([row])["records"][0]["url"], delta)
        for ending in ("superblock", "meta", "4294967295"):
            url = delta.rsplit("/", 1)[0] + "-" + "b_+" * 14 + "A/" + ending
            row = {**self.row, "OSTREE_URL": url, "MESSAGE": self.message(url)}
            self.assertEqual(self.project([row])["records"][0]["url"], url)
        self.assertNotIn("MESSAGE", json.dumps(result))

    def test_public_url_rejects_credentials_queries_traversal_and_controls(self):
        urls = (
            self.url.replace("https:", "http:"),
            self.url.replace("dl.flathub.org", "evil.example"),
            self.url.replace("dl.flathub.org", "dl.flathub.org.evil.example"),
            self.url.replace("dl.flathub.org", "SECRET@dl.flathub.org"),
            self.url + "?SECRET", self.url + "#SECRET", self.url + "\nSECRET",
            self.url.replace("/objects/", "/../objects/"),
            self.url.replace("/objects/", "/%2e%2e/objects/"),
            self.url.replace("/objects/", "//objects/"),
            self.url.replace(".filez", ".unknown"),
            "https://dl.flathub.org/repo/deltas/ab/../../SECRET",
            "https://dl.flathub.org/repo/" + "A" * 4096,
        )
        for url in urls:
            with self.subTest(url=url):
                row = {**self.row, "OSTREE_URL": url,
                       "MESSAGE": self.message(url)}
                with self.assertRaises(ValueError):
                    self.project([row])

    def test_scope_status_types_and_duplicate_fields_fail_closed(self):
        changes = {
            "MESSAGE_ID": "b" * 32, "OSTREE_REMOTE": "other",
            "_BOOT_ID": "b" * 32, "_UID": "1000", "_PID": "0",
            "_EXE": "/tmp/flatpak", "__REALTIME_TIMESTAMP": str(self.end + 1),
            "MESSAGE": self.message(self.url, 200),
        }
        for key, value in changes.items():
            with self.subTest(key=key), self.assertRaises(ValueError):
                self.project([{**self.row, key: value}])
        for key in self.row:
            for value in (None, True, 123, [self.row[key]]):
                with self.subTest(key=key, value=value):
                    with self.assertRaises(ValueError):
                        self.project([{**self.row, key: value}])
            row = deepcopy(self.row)
            del row[key]
            with self.assertRaises(ValueError):
                self.project([row])
        for message in (self.message(self.url) + " SECRET",
                        self.message(self.url.replace("filez", "commit")),
                        self.message(self.url, "４０４")):
            with self.assertRaises(ValueError):
                self.project([{**self.row, "MESSAGE": message}])
        raw = json.dumps(self.row).encode().replace(
            b'"_UID": "0"', b'"_UID": "0", "_UID": "0"'
        )
        for bad in (raw, b"not-json", b"[]", b"x" * 65537):
            with self.assertRaises(ValueError):
                self.generation._runtime_download_projection(
                    bad, self.boot, self.start, self.end
                )

    def test_empty_overflow_and_multiple_processes_are_unavailable(self):
        for rows in ([], [self.row] * 17,
                     [self.row, {**self.row, "_PID": "1235"}]):
            with self.subTest(count=len(rows)), self.assertRaises(ValueError):
                self.project(rows)

    def test_query_is_bounded_and_never_returns_raw_errors(self):
        g = self.generation
        with patch.object(g.Path, "read_text", return_value=self.boot), \
             patch.object(g.time, "time_ns", return_value=self.end * 1000), \
             patch.object(g, "_runtime_download_journal",
                          return_value=json.dumps(self.row).encode()) as query:
            result = g.runtime_download_failure(str(self.start))
        self.assertTrue(result["available"])
        command = query.call_args.args[0]
        self.assertEqual(command[:6],
                         ["sudo", "-n", "timeout", "--signal=KILL", "5s", "journalctl"])
        for item in ("--no-pager", "--boot=" + self.boot,
                     "--lines=17", "--output=json", "_UID=0",
                     "_EXE=/usr/bin/flatpak", "OSTREE_REMOTE=flathub",
                     "MESSAGE_ID=f02bce89a54e4efab3a94a797d26204a",
                     "--since=@1795160000.000000",
                     "--until=@1795160001.000000"):
            self.assertIn(item, command)
        self.assertNotIn("--all", command)
        for error in (OSError("SECRET"), ValueError("SECRET"),
                      subprocess.TimeoutExpired("SECRET", 5),
                      subprocess.CalledProcessError(1, "SECRET")):
            with patch.object(g.Path, "read_text", return_value=self.boot), \
                 patch.object(g.time, "time_ns", return_value=self.end * 1000), \
                 patch.object(g, "_runtime_download_journal", side_effect=error):
                result = g.runtime_download_failure(str(self.start))
            self.assertEqual(result, {"available": False,
                                      "reason": "journal-unavailable-or-invalid"})
            self.assertNotIn("SECRET", json.dumps(result))

    def test_journal_reader_caps_bytes_and_refuses_failed_command(self):
        g = self.generation
        original_popen = subprocess.Popen
        for script, accepted in (
            ("import sys; sys.stdout.buffer.write(b'{}')", True),
            ("import sys; sys.stdout.buffer.write(b'x'*65537)", False),
            ("import sys; sys.stderr.write('SECRET'); sys.exit(2)", False),
        ):
            def inert_process(*args, **kwargs):
                return original_popen([sys.executable, "-c", script], **kwargs)
            with patch.object(g.subprocess, "Popen", side_effect=inert_process):
                if accepted:
                    self.assertEqual(g._runtime_download_journal(["inert"]), b"{}")
                else:
                    with self.assertRaises((ValueError, subprocess.SubprocessError)):
                        g._runtime_download_journal(["inert"])

    def test_workflow_uses_replacement_only_for_zy_stages(self):
        g = self.generation
        text = (ROOT / ".github/workflows/l1-private-validation.yml").read_text()
        section = text.split("          sudo flatpak install", 1)[1].split(
            '          pilot_uid=', 1
        )[0]
        shell = "\n".join(
            line[10:] for line in section.split("\n", 1)[1].splitlines()
        )
        cases = (
            (g.WORKLOAD, "readiness", True),
            (g.WORKLOAD, "native", True),
            ("to-single", "readiness", False),
            ("l1", "readiness", False),
            ("to-crossing", "readiness", False),
        )
        for workload, stage, replacement in cases:
            with self.subTest(workload=workload, stage=stage):
                script = f'''set -euo pipefail
TRACKTEMPLATE_NATIVE_WORKLOAD={workload}
L1_STAGE={stage}
l1_work=/inert
sudo() {{ printf '%s\\n' "$@"; }}
python3() {{
  [ "$2" = zy-runtime-pins ] || return 98
  echo "{g.pilot.OBSERVATION_APP_COMMIT} {g.pilot.OBSERVATION_RUNTIME_COMMIT}"
}}
date() {{ echo 1795160000000000; }}
{shell}
'''
                result = subprocess.run(["bash", "-c", script],
                                        capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stderr)
                actual = [line.removeprefix("--commit=")
                          for line in result.stdout.splitlines()
                          if line.startswith("--commit=")]
                expected = g.runtime_pins(stage) if replacement else (
                    g.pilot.APP_COMMIT, g.pilot.RUNTIME_COMMIT,
                )
                self.assertEqual(actual, list(expected))

    def test_workflow_preserves_failure_and_queries_only_failed_zy_updates(self):
        text = (ROOT / ".github/workflows/l1-private-validation.yml").read_text()
        section = text.split("          sudo flatpak install", 1)[1].split(
            '          pilot_uid=', 1
        )[0]
        section = section.split("\n", 1)[1]
        shell = "\n".join(line[10:] for line in section.splitlines())
        self.assertIn("runtime-download-failure", shell)
        self.assertEqual(shell.count('zy_download_start="$(date +%s%6N)"'), 2)
        self.assertNotIn("remote-add", shell)
        self.assertNotIn("apt-get", shell)
        for workload in ("to-zy-generation", "to-single"):
            for fail_at in (0, 1, 2):
                for diagnostic_exit in (0, 9):
                    script = f'''set -euo pipefail
TRACKTEMPLATE_NATIVE_WORKLOAD={workload}
L1_STAGE=native
l1_work=/inert
calls=0
sudo() {{ calls=$((calls+1)); echo UPDATE-$calls; [ "$calls" != {fail_at} ] || return 47; }}
python3() {{
  if [ "$2" = zy-runtime-pins ]; then printf '%064d %064d\n' 0 0; return 0; fi
  echo DIAGNOSTIC; return {diagnostic_exit};
}}
date() {{ echo 1795160000000000; }}
{shell}
echo SUCCESS
'''
                    result = subprocess.run(["bash", "-c", script],
                                            capture_output=True, text=True)
                    expected = 47 if fail_at else 0
                    self.assertEqual(result.returncode, expected, result.stderr)
                    self.assertEqual(result.stdout.count("DIAGNOSTIC"),
                                     int(bool(fail_at) and workload == "to-zy-generation"))
                    self.assertEqual(result.stdout.count("UPDATE-"),
                                     1 if fail_at == 1 else 2)
                    self.assertEqual("SUCCESS" in result.stdout, not fail_at)
        script = f'''set -euo pipefail
TRACKTEMPLATE_NATIVE_WORKLOAD=to-zy-generation
L1_STAGE=native
l1_work=/inert
calls=0
sudo() {{ calls=$((calls+1)); echo UPDATE-$calls; }}
python3() {{
  if [ "$2" = zy-runtime-pins ]; then printf '%064d %064d\n' 0 0; return 0; fi
  echo DIAGNOSTIC;
}}
date() {{ [ "$calls" != 1 ] || return 23; echo 1795160000000000; }}
{shell}
echo SUCCESS
'''
        result = subprocess.run(["bash", "-c", script],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 23)
        self.assertNotIn("DIAGNOSTIC", result.stdout)
        self.assertEqual(result.stdout.count("UPDATE-"), 1)


if __name__ == "__main__":
    result = unittest.main(verbosity=2, exit=False).result
    if not result.wasSuccessful():
        raise SystemExit(1)
    print("Hosted fixed ZY generation controls passed")
