"""Contain the hosted OCI readiness and XO-001 launches."""

import contextlib
import json
import os
from pathlib import Path
import pwd
import re
import socket
import stat
import subprocess
import time

from tools import freecad_validation_guard as limits
from tools import hosted_l1_gui_validation as gui
from tools import hosted_transition_performance as shared


DOCKER = "/usr/bin/docker"
PROBE_SENTINEL = b"TRACKTEMPLATE_OCI390_READINESS_PASSED"
XO001_READY = b"TRACKTEMPLATE_OCI390_XO001_HOST_READY"
XO001_SENTINEL = b"TRACKTEMPLATE_XO001_SVG_WORKBENCH_PASSED"
XO001_MENU_SENTINEL = b"TRACKTEMPLATE_OCI390_XO001_MENU_PASSED"
FREECAD_SECONDS = 300
DISPLAY_SECONDS = 1000
XVFB_VERSION = "2:21.1.12-1ubuntu1.9"
MEMORY = 4096 * 1024**2
RESERVE = 8192 * 1024**2
# The local driver requires two files when compression is enabled.
CONTAINER_LOGGING = {
    "Type": "local",
    "Config": {"max-size": "256k", "max-file": "1", "compress": "false"},
}
KERNEL_LIMITS = {
    "memory.max": str(MEMORY), "memory.high": str(MEMORY),
    "memory.swap.max": "0", "cpu.max": "100000 100000", "pids.max": "128",
}
GATE_OPERATIONS = {
    "container-intent", "container-create", "container-owner",
    "deadline-arm", "container-start", "container-inspect",
    "container-configuration", "cgroup-membership", "cgroup-limits",
    "release-marker",
}
GATE_ERROR_KINDS = {
    "command-exit", "command-timeout", "os-error", "invalid-readback",
    "guard-rejection", "unexpected",
}
COMMAND_ERROR_REASONS = {
    "missing-bind-source": ("bind source path does not exist",),
    "mount-error": ("error mounting", "invalid mount config"),
    "permission-denied": ("permission denied", "operation not permitted", "access denied"),
    "missing-path": ("no such file or directory",),
    "read-only-filesystem": ("read-only file system",),
    "unsupported-option": ("unknown flag:", "unrecognized option"),
    "invalid-argument": ("invalid argument",),
    "service-bus": ("failed to connect to bus", "cannot connect to bus"),
    "daemon-unavailable": ("cannot connect to the docker daemon",),
}
DOCKER_START_TOKENS = {
    **COMMAND_ERROR_REASONS,
    "daemon-response": ("error response from daemon",),
    "container-state": ("already running", "marked for removal", "has stopped"),
    "overlay-storage": ("error creating overlay mount", "overlayfs", "failed to mount rootfs"),
    "disk-space": ("no space left on device", "disk quota exceeded"),
    "network-setup": ("initialize networking", "set up container networking", "network sandbox"),
    "logging-driver": ("logging driver", "failed to initialize logger", "log driver"),
    "containerd-task": ("failed to create task", "failed to start task"),
    "shim-task": ("shim task", "shim disconnected", "failed to start shim"),
    "oci-runtime": ("oci runtime", "runc create", "runc run"),
    "container-init": ("during container init", "unable to start container process"),
    "runtime-hook": ("error running hook", "failed to run hook", "prestart hook"),
    "apparmor": ("apparmor", "docker-default"),
    "seccomp": ("seccomp",),
    "cgroup": ("cgroup", "failed to write", "scope unit"),
    "mount-target": ("mount destination", "mountpoint", "mount via procfd"),
    "mount-propagation": ("not a shared mount", "mount propagation"),
    "readonly-rootfs": ("error setting rootfs as readonly", "readonly rootfs"),
    "rootfs-jail": ("jailing process inside rootfs", "pivot_root"),
    "mount-not-directory": ("not a directory",),
    "mount-existing-path": ("file exists",),
    "mount-source-type": ("mount a directory onto a file", "mount a file onto a directory"),
    "x11-socket": ("/tmp/.x11-unix/x99",),
    "xauthority": ("/run/oci390/xauthority",),
    "shared-memory": ("/dev/shm", "ipc namespace"),
    "working-directory": ("chdir to cwd", "working directory"),
    "entrypoint": ("exec:", "executable file not found", "exec format error"),
    "user-lookup": ("unable to find user", "unable to find group"),
    "timeout": ("deadline exceeded", "timed out"),
    "connection": ("connection refused", "connection reset", "transport is closing"),
}
DOCKER_CONTAINER_STATES = {
    "created", "running", "paused", "restarting", "removing", "exited", "dead",
}
X_SOCKET = Path("/tmp/.X11-unix/X99")
PROFILE_ENV = {
    "HOME": "user-home", "FREECAD_USER_HOME": "user-home",
    "FREECAD_USER_DATA": "user-data", "FREECAD_USER_TEMP": "temp",
    "TMPDIR": "temp", "XDG_CONFIG_HOME": "xdg-config", "XDG_DATA_HOME": "xdg-data",
    "XDG_CACHE_HOME": "xdg-cache", "XDG_RUNTIME_DIR": "xdg-runtime",
    "PYTHONPYCACHEPREFIX": "python-cache",
}
# Keep kernel accounting readable after the owned FreeCAD process exits.
_ENTRY_TEMPLATE = """
while [ ! -f /profile/start ]; do sleep 0.1; done
rc=0
/opt/freecad/AppRun --user-cfg {profile}/user.cfg --system-cfg {profile}/system.cfg /control/{macro} || rc=$?
printf '%s\\n' "$rc" > /profile/returncode.tmp
mv /profile/returncode.tmp /profile/returncode
while [ ! -f /profile/finish ]; do sleep 0.1; done
exit "$rc"
"""

ENTRY = _ENTRY_TEMPLATE.format(profile="/profile", macro="Readiness.FCMacro")
XO001_ENTRY = _ENTRY_TEMPLATE.format(profile="/evidence/profile", macro="XO001.FCMacro")


class GuardFailure(ValueError):
    """A fixed hosted guard failure discriminator."""


def _require(condition, label):
    if not condition:
        raise GuardFailure(label)


def _gate_failure(operation, error):
    code, reason = None, None
    if isinstance(error, subprocess.CalledProcessError):
        kind, code = "command-exit", error.returncode
        stderr = error.stderr
        if isinstance(stderr, bytes):
            stderr = stderr[:4096].decode(errors="replace")
        if isinstance(stderr, str):
            message = stderr[:4096].lower()
            reason = next((name for name, patterns in COMMAND_ERROR_REASONS.items()
                           if any(pattern in message for pattern in patterns)), None)
    elif isinstance(error, subprocess.TimeoutExpired):
        kind = "command-timeout"
    elif isinstance(error, OSError):
        kind, code = "os-error", error.errno
    elif isinstance(error, GuardFailure):
        kind = "guard-rejection"
    elif isinstance(error, (KeyError, TypeError, ValueError)):
        kind = "invalid-readback"
    else:
        kind = "unexpected"
    if type(code) is not int or not -255 <= code <= 4095:
        code = None
    return {"operation": operation, "kind": kind, "code": code, "reason": reason}


def public_gate_failure(record):
    """Allow only fixed diagnostic terms and numeric codes into the report."""
    if type(record) is not dict or record.keys() != {
        "operation", "kind", "code", "reason",
    }:
        return None
    operation, kind, code, reason = (
        record["operation"], record["kind"], record["code"], record["reason"],
    )
    if (type(operation) is not str or operation not in GATE_OPERATIONS
            or type(kind) is not str or kind not in GATE_ERROR_KINDS):
        return None
    if code is not None and (
        kind not in ("command-exit", "os-error") or type(code) is not int
        or not -255 <= code <= 4095
    ):
        return None
    if reason is not None and (
        kind != "command-exit" or type(reason) is not str
        or reason not in COMMAND_ERROR_REASONS
    ):
        return None
    return record


def _call(*args, timeout=15, **kwargs):
    return subprocess.run(args, check=True, capture_output=True, timeout=timeout, **kwargs)


def _text(*args, **kwargs):
    return _call(*args, **kwargs).stdout.decode().strip()


def _owner_name():
    run_id = os.environ["GITHUB_RUN_ID"]
    _require(re.fullmatch(r"[1-9][0-9]{0,19}", run_id), "run-identity")
    return f"tracktemplate-oci390-{run_id}"


def _listed(name):
    return _text(DOCKER, "container", "ls", "--all", "--quiet", "--no-trunc",
                 "--filter", f"name=^/{name}$")


def _container(owner):
    listing = _listed(owner["name"])
    if not listing:
        return None
    _require(re.fullmatch(r"[0-9a-f]{64}", listing), "container-ownership")
    record, = json.loads(_text(DOCKER, "container", "inspect", listing))
    _require(
        record["Id"] == listing and record["Name"] == "/" + owner["name"]
        and record["Image"] == owner["image"]
        and record["Config"]["Labels"]["org.tracktemplate.oci390"] == owner["name"]
        and owner.get("id", listing) == listing, "container-ownership",
    )
    return record



def _docker_error_tokens(message):
    if isinstance(message, bytes):
        message = message[:4096].decode(errors="replace")
    if not isinstance(message, str) or not message.strip():
        return []
    message = message[:4096].lower()
    tokens = [name for name, patterns in DOCKER_START_TOKENS.items()
              if any(pattern in message for pattern in patterns)]
    return tokens or ["unclassified"]


def _docker_start_failure(owner, stderr):
    result = {"state": None, "container_exit_code": None,
              "cli_error": _docker_error_tokens(stderr), "daemon_error": []}
    try:
        record = _container(owner)
        state = record["State"] if record is not None else {}
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError):
        return result
    if type(state) is not dict:
        return result
    status, code = state.get("Status"), state.get("ExitCode")
    if type(status) is str and status in DOCKER_CONTAINER_STATES:
        result["state"] = status
    if type(code) is int and 0 <= code <= 255:
        result["container_exit_code"] = code
    result["daemon_error"] = _docker_error_tokens(state.get("Error"))
    return result


def public_docker_start_failure(record):
    """Allow only known Docker states, bounded status and fixed error tokens."""
    if type(record) is not dict or record.keys() != {
        "state", "container_exit_code", "cli_error", "daemon_error",
    }:
        return None
    state, code = record["state"], record["container_exit_code"]
    if state is not None and (
        type(state) is not str or state not in DOCKER_CONTAINER_STATES
    ):
        return None
    if code is not None and (type(code) is not int or not 0 <= code <= 255):
        return None
    allowed = DOCKER_START_TOKENS.keys() | {"unclassified"}
    for key in ("cli_error", "daemon_error"):
        tokens = record[key]
        if (type(tokens) is not list or len(tokens) > len(allowed)
                or any(type(token) is not str or token not in allowed
                       for token in tokens)
                or len(set(tokens)) != len(tokens)
                or ("unclassified" in tokens and len(tokens) != 1)):
            return None
    return record


def _manager_unit():
    return f"user@{os.getuid()}.service"


def _manager_state():
    raw = _text("systemctl", "show", _manager_unit(), "--property=ActiveState",
                "--property=InvocationID", "--property=ControlGroup", "--property=Delegate")
    fields = dict(line.split("=", 1) for line in raw.splitlines())
    name = pwd.getpwuid(os.getuid()).pw_name
    _require(re.fullmatch(r"[a-z_][a-z0-9_-]{0,31}", name), "user-manager-identity")
    linger = subprocess.run(
        ["sudo", "-n", "/usr/bin/test", "-e", f"/var/lib/systemd/linger/{name}"],
        check=False, capture_output=True, timeout=15,
    )
    _require(linger.returncode in (0, 1) and not linger.stderr, "user-manager-linger")
    return {**fields, "username": name, "linger": linger.returncode == 0}


@contextlib.contextmanager
def _user_bus():
    runtime = f"/run/user/{os.getuid()}"
    values = {"XDG_RUNTIME_DIR": runtime, "DBUS_SESSION_BUS_ADDRESS": f"unix:path={runtime}/bus"}
    before = {key: os.environ.get(key) for key in values}
    try:
        os.environ.update(values)
        yield
    finally:
        for key, value in before.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value


def _ensure_user_manager(work):
    before = _manager_state()
    _require(before["ActiveState"] in ("active", "inactive"), "user-manager-state")
    gui.write(work / "evidence/oci-manager-intent.json", before)
    if before["ActiveState"] == "inactive":
        if not before["linger"]:
            _text("sudo", "-n", "loginctl", "enable-linger", before["username"])
        _text("sudo", "-n", "systemctl", "start", _manager_unit())
    after = _manager_state()
    gui.write(work / "evidence/oci-manager-owner.json", after)
    group = f"/user.slice/user-{os.getuid()}.slice/{_manager_unit()}"
    bus = Path(f"/run/user/{os.getuid()}/bus")
    deadline = time.monotonic() + 5
    while not bus.is_socket() and time.monotonic() < deadline:
        time.sleep(0.1)
    _require(after["ActiveState"] == "active" and after["ControlGroup"] == group
             and after["Delegate"] == "yes" and re.fullmatch(r"[0-9a-f]{32}", after["InvocationID"])
             and (before["ActiveState"] == "inactive"
                  or before["InvocationID"] == after["InvocationID"])
             and bus.is_socket() and bus.stat().st_uid == os.getuid()
             and {"cpu", "memory", "pids"} <= set(
                 (Path("/sys/fs/cgroup") / group.lstrip("/") / "cgroup.controllers").read_text().split()
             ), "user-manager-unproved")


def _restore_user_manager(work):
    intent = work / "evidence/oci-manager-intent.json"
    if not intent.exists():
        return True
    before = json.loads(intent.read_text())
    current = _manager_state()
    _require(current["username"] == before["username"], "user-manager-identity")
    if before["ActiveState"] == "active":
        return (current["ActiveState"] == "active"
                and current["InvocationID"] == before["InvocationID"]
                and current["linger"] == before["linger"])
    if current["ActiveState"] == "active":
        owner = work / "evidence/oci-manager-owner.json"
        saved = json.loads(owner.read_text()) if owner.exists() else {}
        _require(saved.get("InvocationID") == current["InvocationID"], "user-manager-ownership")
        _text("sudo", "-n", "systemctl", "stop", _manager_unit())
    if current["linger"] and not before["linger"]:
        _text("sudo", "-n", "loginctl", "disable-linger", before["username"])
    after = _manager_state()
    return after["ActiveState"] == "inactive" and after["linger"] == before["linger"]


def _properties(unit, *names):
    args = [arg for name in names for arg in ("--property", name)]
    text = _text("systemctl", "--user", "show", unit, *args)
    return dict(line.split("=", 1) for line in text.splitlines())


def _deadline_units(name):
    result = _text(
        "systemctl", "--user", "list-units", "--all", "--plain", "--no-legend",
        f"{name}.timer", f"{name}.service",
    )
    return {line.split()[0]: line.split()[2] for line in result.splitlines()}


def _arm(owner):
    name = owner["name"]
    _require(not _deadline_units(name), "deadline-ownership")
    _text(
        "systemd-run", "--user", "--quiet", f"--unit={name}",
        f"--on-active={FREECAD_SECONDS}s", "--timer-property=AccuracySec=10ms",
        "--timer-property=RandomizedDelaySec=0", "-p", "RuntimeMaxSec=15s",
        "-p", "MemoryMax=64M", "-p", "MemorySwapMax=0", "-p", "CPUQuota=25%",
        "-p", "TasksMax=16", DOCKER, "kill", owner["id"],
    )
    timer = _properties(name + ".timer", "ActiveState", "SubState", "TimersMonotonic",
                        "NextElapseUSecMonotonic")
    service = _properties(name + ".service", "ExecStart")
    _require(
        timer["ActiveState"] == "active" and timer["SubState"] == "waiting"
        and timer["NextElapseUSecMonotonic"] not in ("", "0", "infinity")
        and re.search(r"OnActiveUSec=(?:5min|300s)\s*;", timer["TimersMonotonic"])
        and f"argv[]={DOCKER} kill {owner['id']} ;" in service["ExecStart"],
        "deadline-unproved",
    )


def _group(pid, container_id):
    _require(type(pid) is int and pid > 0, "container-pid")
    membership = Path(f"/proc/{pid}/cgroup").read_text().strip()
    _require(membership == f"0::/system.slice/docker-{container_id}.scope",
             "container-membership")
    return Path("/sys/fs/cgroup") / membership.removeprefix("0::/")


def _set_and_read(group, pid):
    _text("sudo", "-n", "/usr/bin/tee", str(group / "memory.high"),
          input=f"{MEMORY}\n".encode())
    readback = {name: (group / name).read_text().strip() for name in KERNEL_LIMITS}
    _require(readback == KERNEL_LIMITS
             and str(pid) in (group / "cgroup.procs").read_text().split(),
             "kernel-limits")
    return readback


def _profile(work):
    profile = work / "private/profile"
    profile.mkdir(mode=0o700)
    for directory in set(PROFILE_ENV.values()):
        (profile / directory).mkdir(mode=0o700)
    (profile / "user.cfg").write_text(
        '<?xml version="1.0"?><FCParameters><FCParamGroup Name="Root">'
        '<FCParamGroup Name="BaseApp"><FCParamGroup Name="Preferences">'
        '<FCParamGroup Name="General"><FCText Name="AutoloadModule">'
        'PartWorkbench</FCText></FCParamGroup></FCParamGroup></FCParamGroup>'
        '</FCParamGroup></FCParameters>\n',
    )
    (profile / "system.cfg").write_text(
        '<?xml version="1.0"?><FCParameters><FCParamGroup Name="Root"/></FCParameters>\n',
    )
    return profile


def _xo001_stage(work):
    from tools.hosted_xo001_svg_validation import SYSTEM_CONFIG, USER_CONFIG

    stage = work / "private/stage"
    profile = stage / "profile"
    addon = profile / "user-data/Mod/tracktemplate_dev"
    _require(stage.resolve(strict=True) == stage and stage.is_dir()
             and addon.resolve(strict=True) == addon and addon.is_dir(),
             "xo001-stage")
    for name in ("input.FCStd", "stage-manifest.json"):
        path = stage / name
        _require(path.resolve(strict=True) == path and path.is_file(), "xo001-stage")
    (profile / "xdg-runtime").mkdir(mode=0o700)
    for name in {*PROFILE_ENV.values(), "cwd"}:
        directory = profile / name
        _require(directory.resolve(strict=True) == directory and directory.is_dir(),
                 "xo001-profile")
    for name, configuration in (("user.cfg", USER_CONFIG), ("system.cfg", SYSTEM_CONFIG)):
        with (profile / name).open("x", encoding="utf-8") as stream:
            stream.write(configuration)
    return stage


def _mount(source, target, *, readonly=True):
    _require(source.resolve(strict=True) == source and "," not in str(source),
             "mount-source")
    access = ",readonly" if readonly else ""
    return ["--mount", f"type=bind,source={source},target={target}{access}"]


def _binds(profile, control, probe, authority, *, xo001):
    mounts = {
        "/control": (control, False), "/profile": (profile, True),
        "/evidence": (probe, True), "/run/oci390/Xauthority": (authority, False),
        "/tmp/.X11-unix/X99": (X_SOCKET, False),
    }
    if xo001:
        for name in ("input.FCStd", "stage-manifest.json",
                     "profile/user-data/Mod/tracktemplate_dev"):
            mounts[f"/evidence/{name}"] = (probe / name, False)
    return mounts


def _environment(*, xo001):
    profile_root = "/evidence/profile" if xo001 else "/profile"
    return {
        **{key: f"{profile_root}/{value}" for key, value in PROFILE_ENV.items()},
        "DISPLAY": ":99", "XAUTHORITY": "/run/oci390/Xauthority",
        "LIBGL_ALWAYS_SOFTWARE": "1", "GALLIUM_DRIVER": "llvmpipe",
        "QT_QPA_PLATFORM": "xcb", "QT_XCB_NO_MITSHM": "1",
        "PYTHONDONTWRITEBYTECODE": "1", "LANG": "C.UTF-8", "LC_ALL": "C.UTF-8",
    }
def _create(owner, profile, control, probe, authority, *, xo001=False):
    return _create_container(
        owner, _environment(xo001=xo001),
        _binds(profile, control, probe, authority, xo001=xo001),
        workdir="/evidence/profile/cwd" if xo001 else "/profile",
        entry=XO001_ENTRY if xo001 else ENTRY,
    )


def _create_container(owner, environment, mounts, *, workdir, entry):
    return _text(
        DOCKER, "container", "create", "--name", owner["name"],
        "--label", f"org.tracktemplate.oci390={owner['name']}",
        "--hostname", socket.gethostname(), "--user", f"{os.getuid()}:{os.getgid()}",
        "--network", "none", "--ipc", "private", "--read-only", "--cap-drop", "ALL",
        "--security-opt", "no-new-privileges", "--restart", "no",
        "--memory", str(MEMORY), "--memory-swap", str(MEMORY),
        "--cpu-period", "100000", "--cpu-quota", "100000", "--pids-limit", "128",
        "--ulimit", "core=0", "--log-driver", CONTAINER_LOGGING["Type"],
        *(arg for name, value in CONTAINER_LOGGING["Config"].items()
          for arg in ("--log-opt", f"{name}={value}")),
        "--pull", "never", "--workdir", workdir,
        "--entrypoint", "/bin/sh",
        *(arg for pair in environment.items() for arg in ("--env", "=".join(pair))),
        *(arg for target, (source, writable) in mounts.items()
          for arg in _mount(source, target, readonly=not writable)),
        owner["image"], "-ec", entry,
    )



def _verify_configuration(record, profile, control, probe, authority, *, xo001=False):
    _verify_container_configuration(
        record, _binds(profile, control, probe, authority, xo001=xo001),
    )
    if xo001:
        config = record["Config"]
        environment = config["Env"]
        expected_env = _environment(xo001=True)
        _require(config["WorkingDir"] == "/evidence/profile/cwd"
                 and config["Entrypoint"] == ["/bin/sh"]
                 and config["Cmd"] == ["-ec", XO001_ENTRY]
                 and all(
                     [value for value in environment if value.startswith(f"{key}=")]
                     == [f"{key}={expected}"] for key, expected in expected_env.items()
                 ), "xo001-container-configuration")


def _verify_container_configuration(record, mounts):
    host = record["HostConfig"]
    expected = {
        "NetworkMode": "none", "IpcMode": "private", "ReadonlyRootfs": True,
        "Privileged": False, "CapDrop": ["ALL"], "Memory": MEMORY, "MemorySwap": MEMORY,
        "CpuPeriod": 100000, "CpuQuota": 100000, "PidsLimit": 128,
        "RestartPolicy": {"Name": "no", "MaximumRetryCount": 0},
        "LogConfig": CONTAINER_LOGGING,
    }
    actual = {row["Destination"]: (Path(row["Source"]), row["RW"])
              for row in record["Mounts"] if row["Type"] == "bind"}
    _require(all(host.get(name) == value for name, value in expected.items())
             and host["SecurityOpt"] in (["no-new-privileges"], ["no-new-privileges=true"])
             and not host.get("Devices") and not host.get("DeviceRequests")
             and record["Config"]["User"] == f"{os.getuid()}:{os.getgid()}"
             and len(record["Mounts"]) == len(mounts) and actual == mounts,
             "container-configuration")


def _safe_returncode(path):
    try:
        descriptor = os.open(path, os.O_RDONLY | os.O_NONBLOCK | os.O_NOFOLLOW)
    except FileNotFoundError:
        return None
    with os.fdopen(descriptor, "rb") as stream:
        _require(stat.S_ISREG(os.fstat(stream.fileno()).st_mode), "exit-receipt")
        value = stream.read(8)
    _require(re.fullmatch(rb"[0-9]{1,3}\n", value), "exit-receipt")
    return int(value)


def _has_freecad(group, container_id, sample):
    for string in sample["cgroup.procs"].split():
        pid = int(string)
        try:
            executable = Path(os.readlink(f"/proc/{pid}/exe"))
            if (executable.is_relative_to("/opt/freecad")
                    and executable.name.lower() == "freecad"
                    and _group(pid, container_id) == group):
                return True
        except FileNotFoundError:
            continue
    return False


def _empty_group(group):
    return not group.exists() or (
        (group / "cgroup.events").read_text().splitlines().count("populated 0") == 1
        and not (group / "cgroup.procs").read_text().strip()
        and (group / "pids.current").read_text().strip() == "0"
    )


def _mem_available():
    available = shared._host_memory()["MemAvailable"]
    _require(available >= RESERVE, "host-memory")
    return available


def _read_owner(path, name):
    owner = json.loads(path.read_text())
    _require(owner["name"] == name and re.fullmatch(r"sha256:[0-9a-f]{64}", owner["image"])
             and ("id" not in owner or re.fullmatch(r"[0-9a-f]{64}", owner["id"])),
             "container-ownership")
    return owner


def _remove_owned_container(owner):
    container = _container(owner)
    container_id = container["Id"] if container else owner.get("id")
    if container:
        _text(DOCKER, "container", "rm", "--force", container_id)
    group = Path(f"/sys/fs/cgroup/system.slice/docker-{container_id}.scope")
    return _container(owner) is None and _empty_group(group)


def cleanup(work):
    """Stop and recheck the exact container, then its deadline and display."""
    name = _owner_name()
    path = work / "evidence/oci-container-owner.json"
    if not path.exists():
        path = work / "evidence/oci-container-intent.json"
    result = dict.fromkeys(("container", "deadline", "display"), False)
    with contextlib.suppress(OSError, ValueError, TypeError, KeyError, subprocess.SubprocessError):
        if path.exists():
            owner = _read_owner(path, name)
            result["container"] = _remove_owned_container(owner)
        else:
            result["container"] = not _listed(name)

    with contextlib.suppress(OSError, ValueError, TypeError, KeyError, subprocess.SubprocessError):
        manager_active = _manager_state()["ActiveState"] == "active"
        if manager_active:
            with _user_bus():
                if result["container"]:
                    units = _deadline_units(name)
                    if units and path.exists() and "id" in _read_owner(path, name):
                        owner = _read_owner(path, name)
                        command = _properties(name + ".service", "ExecStart")["ExecStart"]
                        _require(f"argv[]={DOCKER} kill {owner['id']} ;" in command,
                                 "deadline-ownership")
                        _text("systemctl", "--user", "stop", *sorted(units))
                        units = _deadline_units(name)
                    result["deadline"] = all(state == "inactive" for state in units.values())
                result["display"] = gui.display_cleanup(work)["cleanup"] is True
        else:
            result["deadline"] = result["container"]
            result["display"] = (not X_SOCKET.exists() and not Path("/tmp/.X99-lock").exists())
        if result["container"] and result["deadline"] and result["display"]:
            result["display"] = False
            result["display"] = _restore_user_manager(work)
    return result


def validate_guard_report(report):
    """Check the limits and accounting required in an OCI PASS receipt."""
    _require(type(report) is dict and report.keys() == {
        "elapsed_seconds", "host_available_bytes", "kernel_limits", "payload_membership",
        "process_exit", "display_kernel_limits", "display", "resources",
        "deadline_seconds", "xvfb_version",
    } and type(report["elapsed_seconds"]) is float
        and 0 < report["elapsed_seconds"] <= FREECAD_SECONDS
        and type(report["host_available_bytes"]) is int and report["host_available_bytes"] >= RESERVE
        and report["kernel_limits"] == KERNEL_LIMITS and report["payload_membership"] is True
        and type(report["process_exit"]) is int and report["process_exit"] == 0
        and report["display_kernel_limits"] == gui.display_kernel_limits()
        and report["deadline_seconds"] == FREECAD_SECONDS
        and report["xvfb_version"] == XVFB_VERSION, "guard-report")
    for key, memory, tasks in (("resources", MEMORY, 128), ("display", 256 * 1024**2, 16)):
        row = report[key]
        _require(type(row) is dict and row.keys() == {
            "memory_peak_bytes", "tasks_peak", "cpu_usage_usec", "observations", "accounting",
        } and row["accounting"] == "sampled-lower-bound"
            and all(type(row[name]) is int for name in row.keys() - {"accounting"})
            and 0 < row["memory_peak_bytes"] <= memory and 0 < row["tasks_peak"] <= tasks
            and row["cpu_usage_usec"] > 0 and row["observations"] > 0, "guard-accounting")
    return report


def _check_sentinels(log, *, xo001, menu_only=False):
    _require(not menu_only or xo001, "probe-sentinel")
    _require(len(log) <= 64 * 1024, "probe-sentinel")
    lines = log.splitlines()
    if xo001:
        selected = XO001_MENU_SENTINEL if menu_only else XO001_SENTINEL
        opposite = XO001_SENTINEL if menu_only else XO001_MENU_SENTINEL
        _require(opposite not in lines, "probe-sentinel")
        expected = (XO001_READY, selected)
    else:
        expected = (PROBE_SENTINEL,)
    _require(all(lines.count(sentinel) == 1 for sentinel in expected), "probe-sentinel")


def run(work, image_id, control, assessment):
    """Start one gated FreeCAD readiness probe with an independent deadline."""
    return _run(work, image_id, control, assessment)


def run_xo001(work, image_id, control, assessment, *, menu_only=False):
    """Start the fixed XO-001 comparison or menu-only diagnostic."""
    return _run(work, image_id, control, assessment, xo001=True, menu_only=menu_only)


def _run(work, image_id, control, assessment, *, xo001=False, menu_only=False):
    assessment["guard_stage"] = "preflight"
    work, control = Path(work).absolute(), Path(control).absolute()
    _require(re.fullmatch(r"sha256:[0-9a-f]{64}", image_id) and os.getuid() != 0
             and _text(DOCKER, "info", "--format", "{{.CgroupDriver}} {{.CgroupVersion}}")
             == "systemd 2", "docker-preflight")
    macro = control / ("XO001.FCMacro" if xo001 else "Readiness.FCMacro")
    _require(macro.is_file() and (not xo001 or macro.resolve(strict=True) == macro),
             "entry-preflight")
    profile = _profile(work)
    if xo001:
        probe = _xo001_stage(work)
    else:
        probe = work / "private/probe"
        probe.mkdir(mode=0o700)
    owner = {"name": _owner_name(), "image": image_id}
    owner_path = work / "evidence/oci-container-owner.json"
    _require(_container(owner) is None, "container-preexisting")
    gate_operation = None
    try:
        assessment["guard_stage"] = "display"
        _ensure_user_manager(work)
        with _user_bus():
            xvfb = _text("dpkg-query", "-W", "-f=${Version}", "xvfb")
            _require(xvfb == XVFB_VERSION, "display-version")
            display = gui.start_display(work, timeout_seconds=DISPLAY_SECONDS)
            display_group = gui._display_group(display)
            display_samples = [limits._sample(display_group)]
            available = _mem_available()
            assessment["guard_stage"] = "gate"
            gate_operation = "container-intent"
            gui.write(work / "evidence/oci-container-intent.json", owner)
            authority = work / "display/Xauthority"
            gate_operation = "container-create"
            owner["id"] = _create(owner, profile, control, probe, authority, xo001=xo001)
            _require(re.fullmatch(r"[0-9a-f]{64}", owner["id"]), "container-id")
            gate_operation = "container-owner"
            gui.write(owner_path, owner)
            start = time.monotonic()
            gate_operation = "deadline-arm"
            _arm(owner)
            gate_operation = "container-start"
            _text(DOCKER, "container", "start", owner["id"])
            gate_operation = "container-inspect"
            state = _container(owner)
            gate_operation = "container-configuration"
            _verify_configuration(state, profile, control, probe, authority, xo001=xo001)
            gate_operation = "cgroup-membership"
            pid = state["State"]["Pid"]
            group = _group(pid, owner["id"])
            gate_operation = "cgroup-limits"
            kernel = _set_and_read(group, pid)
            gate_operation = "release-marker"
            (profile / "start").touch(exist_ok=False)
            gate_operation = None
            assessment["guard_stage"] = "probe"
            samples = []
            observed = False
            while time.monotonic() - start < FREECAD_SECONDS:
                sample = limits._sample(group)
                _require(sample["cgroup.procs"] is not None, "container-membership")
                if not observed:
                    observed = _has_freecad(group, owner["id"], sample)
                samples.append(sample)
                exit_status = _safe_returncode(profile / "returncode")
                if exit_status is not None:
                    break
                time.sleep(0.1)
            else:
                raise GuardFailure("probe-deadline")
            display_samples.append(limits._sample(display_group))
            gui.assess_display(display_samples)
            _require(observed and _group(pid, owner["id"]) == group, "payload-membership")
            result = shared._resource_summary(samples, 4096, 128)
            display_result = shared._resource_summary(display_samples, 256, 16)
            (profile / "finish").touch(exist_ok=False)
            waited = _text(DOCKER, "container", "wait", owner["id"])
            _require(waited == str(exit_status), "process-exit")
            assessment["guard"] = {
                "elapsed_seconds": round(time.monotonic() - start, 3),
                "host_available_bytes": available, "kernel_limits": kernel,
                "payload_membership": observed, "process_exit": exit_status,
                "display_kernel_limits": gui.display_kernel_limits(), "display": display_result,
                "resources": result, "deadline_seconds": FREECAD_SECONDS, "xvfb_version": xvfb,
            }
            _require(time.monotonic() - start < FREECAD_SECONDS and exit_status == 0,
                     "probe-process-exit")
            validate_guard_report(assessment["guard"])
            log = _call(DOCKER, "container", "logs", owner["id"]).stdout
            _check_sentinels(log, xo001=xo001, menu_only=menu_only)
            if xo001:
                assessment["xo001_sentinels"] = True
    except Exception as error:
        if isinstance(error, GuardFailure):
            assessment["guard_failure"] = str(error)
        if gate_operation is not None:
            assessment["gate_failure"] = _gate_failure(gate_operation, error)
        if gate_operation == "container-start" and isinstance(
            error, subprocess.CalledProcessError,
        ):
            assessment["docker_start_failure"] = _docker_start_failure(
                owner, error.stderr,
            )
        raise
    finally:
        assessment["cleanup"] = cleanup(work)
    _require(all(assessment["cleanup"].values()), "guard-cleanup")
    assessment["guard_stage"] = "complete"
