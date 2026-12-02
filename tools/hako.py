#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import platform
import shutil
import subprocess
import sys
import sysconfig
from fnmatch import fnmatch
from importlib.machinery import EXTENSION_SUFFIXES
from pathlib import Path
from typing import Any, Dict, Mapping


DEFAULT_MANIFEST = "hakoniwa-build.yaml"
FOUNDATION_PYTHON_FLOOR = (3, 12)


class HakoError(RuntimeError):
    pass


class ConfigError(HakoError):
    pass


def repo_root() -> Path:
    return Path(__file__).resolve().parents[1]


def _parse_scalar(text: str) -> Any:
    value = text.strip()
    if value == "":
        return {}
    if value.lower() == "true":
        return True
    if value.lower() == "false":
        return False
    if value.startswith(('"', "'")) and len(value) >= 2 and value[-1] == value[0]:
        return value[1:-1]
    try:
        return int(value)
    except ValueError:
        return value


def load_simple_yaml(path: Path) -> Dict[str, Any]:
    root: Dict[str, Any] = {}
    stack: list[tuple[int, Dict[str, Any]]] = [(-1, root)]
    for lineno, raw in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        line = raw.split("#", 1)[0].rstrip()
        if not line.strip():
            continue
        stripped = line.lstrip(" ")
        indent = len(line) - len(stripped)
        if ":" not in stripped or stripped.startswith("-"):
            raise ConfigError(f"{path}:{lineno}: expected 'key: value'")
        key, value = stripped.split(":", 1)
        while stack and indent <= stack[-1][0]:
            stack.pop()
        if not stack:
            raise ConfigError(f"{path}:{lineno}: invalid indentation")
        parent = stack[-1][1]
        if key in parent:
            raise ConfigError(f"{path}:{lineno}: duplicate key: {key}")
        parsed = _parse_scalar(value)
        parent[key] = parsed
        if isinstance(parsed, dict):
            stack.append((indent, parsed))
    return root


def _exact_keys(value: Mapping[str, Any], expected: set[str], location: str) -> None:
    unknown = sorted(set(value) - expected)
    missing = sorted(expected - set(value))
    if unknown:
        raise ConfigError(f"unknown key(s) under {location}: {', '.join(unknown)}")
    if missing:
        raise ConfigError(f"missing required key(s) under {location}: {', '.join(missing)}")


def resolve_config(raw: Mapping[str, Any]) -> Dict[str, Any]:
    _exact_keys(raw, {"version", "build", "paths"}, "root")
    if raw["version"] != 1:
        raise ConfigError("version must be 1")
    if not isinstance(raw["build"], Mapping):
        raise ConfigError("build must be a mapping")
    if not isinstance(raw["paths"], Mapping):
        raise ConfigError("paths must be a mapping")
    _exact_keys(raw["build"], {"dir", "install_dir"}, "build")
    _exact_keys(raw["paths"], {"hakoniwa_core_root"}, "paths")
    for key in ("dir", "install_dir"):
        if not isinstance(raw["build"][key], str) or not raw["build"][key]:
            raise ConfigError(f"build.{key} must be a non-empty string")
    if not isinstance(raw["paths"]["hakoniwa_core_root"], str):
        raise ConfigError("paths.hakoniwa_core_root must be a string")
    return {
        "version": 1,
        "build": dict(raw["build"]),
        "paths": dict(raw["paths"]),
    }


def manifest_path(value: str | None) -> Path:
    if value is None:
        path = repo_root() / DEFAULT_MANIFEST
    else:
        path = Path(value)
        if not path.is_absolute():
            path = Path.cwd() / path
        path = path.resolve()
    if not path.is_file():
        raise ConfigError(f"build manifest not found: {path}")
    return path


def _path(value: str, base: Path) -> Path:
    path = Path(value).expanduser()
    if not path.is_absolute():
        path = base / path
    return path.resolve()


class Context:
    def __init__(
        self,
        args: argparse.Namespace,
        cfg: Mapping[str, Any],
        manifest: Path,
    ) -> None:
        self.root = repo_root()
        state_dir = getattr(args, "state_dir", None)
        self.state_dir = Path(state_dir).expanduser().resolve() if state_dir else None
        self.manifest = manifest
        self.build_dir = _path(args.build_dir or cfg["build"]["dir"], self.root)
        self.install_dir = _path(
            args.install_dir or cfg["build"]["install_dir"],
            self.root,
        )
        core_value = args.core_root or cfg["paths"]["hakoniwa_core_root"]
        self.core_root = _path(core_value, self.root) if core_value else None
        system = platform.system()
        self.os_name = {
            "Darwin": "macos",
            "Linux": "linux",
            "Windows": "windows",
        }.get(system, system.lower())
        machine = platform.machine().lower()
        self.arch = {
            "x86_64": "x64",
            "amd64": "x64",
            "aarch64": "arm64",
        }.get(machine, machine)

    @property
    def hako_state_dir(self) -> Path:
        return self.state_dir or self.root / ".hako"

    @property
    def venv_dir(self) -> Path:
        return self.install_dir / "python"

    @property
    def venv_python(self) -> Path:
        if self.os_name == "windows":
            return self.venv_dir / "Scripts" / "python.exe"
        return self.venv_dir / "bin" / "python"


def _run(command: list[str], cwd: Path) -> None:
    print(">", subprocess.list2cmdline(command))
    subprocess.run(command, cwd=cwd, check=True)


def _hakopy_path(ctx: Context) -> Path | None:
    if ctx.core_root is None:
        return None
    receipt = _read_core_receipt(ctx)
    python_contract = receipt.get("python", {})
    artifact = python_contract.get("artifact")
    if not isinstance(artifact, str) or not artifact:
        core_python = ctx.core_root / "share" / "hakoniwa" / "python"
        extension = ".pyd" if ctx.os_name == "windows" else ".so"
        candidates = sorted(
            {
                (core_python / f"hakopy{suffix}").resolve()
                for suffix in EXTENSION_SUFFIXES
                if suffix.endswith(extension)
                and (core_python / f"hakopy{suffix}").is_file()
            },
            key=lambda path: path.name,
        )
        if len(candidates) != 1:
            rendered = ", ".join(path.name for path in candidates) or "none"
            raise HakoError(
                "Core Component Receipt is missing python.artifact and the "
                "compatible legacy hakopy artifact is not unique: "
                f"{rendered}"
            )
        print(
            "WARNING: Core Component Receipt is missing python.artifact; "
            f"using the single interpreter-recognized legacy artifact: {candidates[0]}",
            file=sys.stderr,
        )
        return candidates[0]

    relative = Path(artifact)
    if relative.is_absolute():
        raise HakoError(
            f"Core Component Receipt python.artifact must be relative: {artifact}"
        )
    core_root = ctx.core_root.resolve()
    resolved = (core_root / relative).resolve()
    try:
        resolved.relative_to(core_root)
    except ValueError as exc:
        raise HakoError(
            "Core Component Receipt python.artifact escapes the Core prefix: "
            f"{artifact}"
        ) from exc

    extension = ".pyd" if ctx.os_name == "windows" else ".so"
    untagged_name = f"hakopy{extension}"
    tagged_name = resolved.name.startswith("hakopy.") and resolved.name.endswith(
        extension
    )
    if resolved.name != untagged_name and not tagged_name:
        raise HakoError(
            "Core Component Receipt python.artifact is not a hakopy extension "
            f"for {ctx.os_name}: {artifact}"
        )
    return resolved


def _require_hakopy(ctx: Context) -> Path:
    hakopy = _hakopy_path(ctx)
    if hakopy is None:
        raise HakoError(
            "Foundation Core hakopy is required; set paths.hakoniwa_core_root "
            "or --core-root"
        )
    if not hakopy.is_file():
        raise HakoError(f"Core Receipt-declared hakopy artifact not found: {hakopy}")
    return hakopy


def _normalized_python_abi(soabi: str, extension_suffix: str) -> str:
    if soabi:
        return soabi
    suffix = extension_suffix.strip()
    for extension in (".pyd", ".so"):
        if suffix.endswith(extension):
            tag = suffix[1 : -len(extension)] if suffix.startswith(".") else ""
            return tag if tag and tag not in {"pyd", "so"} else ""
    return ""


def _runtime_python_metadata() -> Dict[str, Any]:
    extension_suffix = sysconfig.get_config_var("EXT_SUFFIX") or ""
    return {
        "implementation": platform.python_implementation(),
        "major": sys.version_info.major,
        "minor": sys.version_info.minor,
        "soabi": _normalized_python_abi(
            sysconfig.get_config_var("SOABI") or "", extension_suffix
        ),
    }


def _version_floor(value: Any) -> tuple[int, int] | None:
    if not isinstance(value, str):
        return None
    parts = value.split(".")
    if len(parts) != 2:
        return None
    try:
        return int(parts[0]), int(parts[1])
    except ValueError:
        return None


def _python_contract_error(
    python_contract: Mapping[str, Any],
    runtime: Mapping[str, Any] | None = None,
) -> str | None:
    runtime = _runtime_python_metadata() if runtime is None else runtime
    binding_mode = python_contract.get("binding_mode")
    if binding_mode == "abi3":
        floor = _version_floor(python_contract.get("abi_floor"))
        if floor is None:
            return "Core abi3 Receipt has an invalid or missing python.abi_floor"
        if python_contract.get("implementation") != "CPython":
            return "Core abi3 Receipt must declare CPython"
        if runtime.get("implementation") != "CPython":
            return "Core abi3 hakopy requires CPython"
        version = runtime.get("major"), runtime.get("minor")
        if not all(isinstance(part, int) for part in version) or version < floor:
            return (
                "Core abi3 hakopy requires CPython "
                f"{floor[0]}.{floor[1]} or later"
            )
        return None
    if binding_mode == "soabi" or (
        binding_mode is None and python_contract.get("soabi")
    ):
        expected = python_contract.get("soabi")
        if not isinstance(expected, str) or not expected:
            return "Core soabi Receipt has an invalid or missing python.soabi"
        if runtime.get("soabi") != expected:
            return (
                "Core hakopy SOABI does not match the selected Python: "
                f"Receipt={expected}, Python={runtime.get('soabi') or 'unavailable'}"
            )
        return None
    if binding_mode not in {None, "legacy"}:
        return f"Core Receipt has unsupported python.binding_mode: {binding_mode}"
    return None


def _is_hakopy_extension(path: Path) -> bool:
    return any(
        fnmatch(path.name, pattern)
        for pattern in (
            "hakopy.so",
            "hakopy.pyd",
            "hakopy.abi3.so",
            "hakopy.cpython-*.so",
            "hakopy.cp*-*.pyd",
        )
    )


def _remove_stale_hakopy_artifacts(expected: Path) -> list[Path]:
    removed: list[Path] = []
    for candidate in expected.parent.iterdir():
        if candidate == expected or not candidate.is_file():
            continue
        if _is_hakopy_extension(candidate):
            candidate.unlink()
            removed.append(candidate)
            print(f"Removed stale hakopy artifact: {candidate}")
    return removed


def _visible_hakopy_artifacts(
    ctx: Context, search_paths: list[str] | None = None
) -> list[Path]:
    roots = list(sys.path if search_paths is None else search_paths)
    if ctx.core_root is not None:
        roots.append(str(ctx.core_root / "share" / "hakoniwa" / "python"))
    found: set[Path] = set()
    for entry in roots:
        root = Path(entry or Path.cwd())
        if not root.is_dir():
            continue
        for candidate in root.iterdir():
            if candidate.is_file() and _is_hakopy_extension(candidate):
                found.add(candidate.resolve())
    return sorted(found)


def _is_supported_foundation_python(major: int, minor: int) -> bool:
    return major == 3 and minor >= FOUNDATION_PYTHON_FLOOR[1]


def doctor(ctx: Context) -> list[str]:
    errors: list[str] = []
    if not _is_supported_foundation_python(
        sys.version_info.major, sys.version_info.minor
    ):
        errors.append("Python 3.12 or later is required")
    for module in ("pip",):
        result = subprocess.run(
            [sys.executable, "-c", f"import {module}"],
            check=False,
            capture_output=True,
        )
        if result.returncode:
            errors.append(f"Python build prerequisite is missing: {module}")
    try:
        receipt = _read_core_receipt(ctx)
        compatibility_error = _python_contract_error(receipt.get("python", {}))
        if compatibility_error:
            errors.append(compatibility_error)
        _require_hakopy(ctx)
    except HakoError as exc:
        errors.append(str(exc))
    visible_hakopy = _visible_hakopy_artifacts(ctx)
    if len(visible_hakopy) > 1:
        print(
            "WARNING: multiple hakopy extensions are visible to the selected Python: "
            + ", ".join(str(path) for path in visible_hakopy),
            file=sys.stderr,
        )
    return errors


def _yaml_scalar(value: Any) -> str:
    if isinstance(value, int):
        return str(value)
    return json.dumps(str(value), ensure_ascii=False)


def write_resolved(ctx: Context, operation: str) -> Path:
    path = ctx.hako_state_dir / "resolved-build.yaml"
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(
        "\n".join(
            [
                "version: 1",
                f"manifest: {_yaml_scalar(ctx.manifest)}",
                f"operation: {_yaml_scalar(operation)}",
                "platform:",
                f"  os: {_yaml_scalar(ctx.os_name)}",
                f"  architecture: {_yaml_scalar(ctx.arch)}",
                f"  python: {_yaml_scalar(platform.python_version())}",
                "build:",
                f"  dir: {_yaml_scalar(ctx.build_dir)}",
                f"  install_dir: {_yaml_scalar(ctx.install_dir)}",
                f"  venv_dir: {_yaml_scalar(ctx.venv_dir)}",
                "resolved_paths:",
                f"  hakoniwa_core_root: {_yaml_scalar(ctx.core_root or '')}",
            ]
        )
        + "\n",
        encoding="utf-8",
    )
    return path


def build(ctx: Context) -> None:
    ctx.build_dir.mkdir(parents=True, exist_ok=True)
    for stale_wheel in ctx.build_dir.glob("hakoniwa_pdu-*.whl"):
        stale_wheel.unlink()
    _run(
        [
            sys.executable,
            "-m",
            "pip",
            "wheel",
            "--no-deps",
            "--wheel-dir",
            str(ctx.build_dir),
            str(ctx.root),
        ],
        ctx.root,
    )


def _wheel(ctx: Context) -> Path:
    wheels = sorted(ctx.build_dir.glob("hakoniwa_pdu-*.whl"))
    if len(wheels) != 1:
        raise HakoError(
            f"expected one hakoniwa_pdu wheel under {ctx.build_dir}; "
            "run hako.py build first"
        )
    return wheels[0]


def _site_packages(ctx: Context) -> Path:
    result = subprocess.run(
        [
            str(ctx.venv_python),
            "-c",
            "import site; print(site.getsitepackages()[0])",
        ],
        check=True,
        capture_output=True,
        text=True,
    )
    return Path(result.stdout.strip()).resolve()


def pip_show(ctx: Context) -> Dict[str, str]:
    result = subprocess.run(
        [str(ctx.venv_python), "-m", "pip", "show", "hakoniwa-pdu"],
        check=False,
        capture_output=True,
        text=True,
    )
    if result.returncode:
        raise HakoError("Foundation venv does not contain hakoniwa-pdu")
    metadata: Dict[str, str] = {}
    for line in result.stdout.splitlines():
        if ": " in line:
            key, value = line.split(": ", 1)
            metadata[key] = value
    for key in ("Name", "Version", "Location"):
        if not metadata.get(key):
            raise HakoError(f"pip show output is missing {key}")
    location = Path(metadata["Location"]).resolve()
    try:
        location.relative_to(ctx.venv_dir.resolve())
    except ValueError as exc:
        raise HakoError(
            f"pip show resolved a non-Foundation installation: {location}"
        ) from exc
    return metadata


def _read_core_receipt(ctx: Context) -> Dict[str, Any]:
    if ctx.core_root is None:
        raise HakoError("Foundation Core root is not resolved")
    path = (
        ctx.core_root
        / "share"
        / "hakoniwa"
        / "receipts"
        / "hakoniwa-core-pro.yaml"
    )
    if not path.is_file():
        raise HakoError(f"Core Component Receipt not found: {path}")
    result: Dict[str, Any] = {"build_limits": {}, "python": {}}
    section = ""
    for raw in path.read_text(encoding="utf-8").splitlines():
        if raw and not raw.startswith(" ") and raw.endswith(":"):
            section = raw[:-1]
            continue
        if not raw.startswith("  ") or raw.startswith("    ") or ":" not in raw:
            continue
        key, value = raw.strip().split(":", 1)
        parsed = _parse_scalar(value)
        if section == "component" and key in {"version", "source_revision"}:
            result[key] = parsed
        elif section == "build_limits":
            result["build_limits"][key] = parsed
        elif section == "python" and key in {
            "binding_mode",
            "implementation",
            "executable",
            "version",
            "major",
            "minor",
            "abi",
            "abi_floor",
            "soabi",
            "extension_suffix",
            "artifact",
        }:
            result["python"][key] = parsed
    return result


def _command_output(command: list[str], cwd: Path) -> str:
    result = subprocess.run(
        command,
        cwd=cwd,
        check=False,
        capture_output=True,
        text=True,
    )
    return result.stdout.strip() if result.returncode == 0 else "unknown"


def write_receipt(ctx: Context, package: Mapping[str, str]) -> Path:
    receipt_root = ctx.install_dir / "share" / "hakoniwa" / "receipts"
    resolved_relative = (
        Path("share")
        / "hakoniwa"
        / "receipts"
        / "resolved"
        / "hakoniwa-pdu-python.yaml"
    )
    (ctx.install_dir / resolved_relative).parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(
        ctx.hako_state_dir / "resolved-build.yaml",
        ctx.install_dir / resolved_relative,
    )
    dependency = _read_core_receipt(ctx)
    limits = dependency["build_limits"]
    revision = _command_output(["git", "rev-parse", "HEAD"], ctx.root)
    lines = [
        "schema_version: 1",
        "component:",
        "  id: hakoniwa-pdu-python",
        f"  version: {_yaml_scalar(package['Version'])}",
        f"  source_revision: {_yaml_scalar(revision)}",
        "platform:",
        f"  os: {_yaml_scalar(ctx.os_name)}",
        f"  architecture: {_yaml_scalar(ctx.arch)}",
        f"  toolchain: {_yaml_scalar(ctx.venv_python)}",
        "install:",
        f"  prefix: {_yaml_scalar(ctx.install_dir)}",
        "capabilities:",
        "  hako_launcher: true",
        "  launcher_background_lifecycle: true",
        "  shm_backend: true",
        "  external_rpc: true",
        "  websocket: true",
        "build_limits:",
    ]
    for key, value in limits.items():
        lines.append(f"  {key}: {value}")
    lines.extend(
        [
            "dependencies:",
            "  hakoniwa-core-pro:",
            f"    version: {_yaml_scalar(dependency['version'])}",
            f"    source_revision: {_yaml_scalar(dependency['source_revision'])}",
            "    build_limits:",
        ]
    )
    for key, value in limits.items():
        lines.append(f"      {key}: {value}")
    lines.extend(
        [
            "artifacts:",
            '  - path: "python"',
            "    kind: python-venv",
            f"resolved_manifest: {_yaml_scalar(resolved_relative.as_posix())}",
        ]
    )
    receipt_path = receipt_root / "hakoniwa-pdu-python.yaml"
    receipt_path.parent.mkdir(parents=True, exist_ok=True)
    receipt_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return receipt_path


def install(ctx: Context) -> None:
    wheel = _wheel(ctx)
    if not ctx.venv_python.is_file():
        _run([sys.executable, "-m", "venv", str(ctx.venv_dir)], ctx.root)
    _run(
        [
            str(ctx.venv_python),
            "-m",
            "pip",
            "install",
            "--upgrade",
            "setuptools",
            "cffi",
            str(wheel),
        ],
        ctx.root,
    )
    _run(
        [
            str(ctx.venv_python),
            "-m",
            "pip",
            "install",
            "--force-reinstall",
            "--no-deps",
            str(wheel),
        ],
        ctx.root,
    )
    hakopy = _require_hakopy(ctx)
    _remove_stale_hakopy_artifacts(hakopy)
    core_python = hakopy.parent
    (_site_packages(ctx) / "hakoniwa_foundation_core.pth").write_text(
        str(core_python) + "\n",
        encoding="utf-8",
    )
    package = pip_show(ctx)
    _smoke_import(ctx)
    print(
        f"Foundation pip show: {package['Name']} {package['Version']} "
        f"({package['Location']})"
    )
    receipt = write_receipt(ctx, package)
    print(f"Component Receipt: {receipt}")


def _smoke_import(ctx: Context) -> None:
    _run(
        [
            str(ctx.venv_python),
            "-c",
            (
                "import hakopy; "
                "import hakoniwa_pdu.apps.launcher.hako_launcher; "
                "import hakoniwa_pdu.apps.launcher.hako_launcher_control; "
                "import hakoniwa_pdu.apps.launcher.hako_launcher_ctl; "
                "import hakoniwa_pdu.impl.shm_communication_service"
            ),
        ],
        ctx.root,
    )


def smoke(ctx: Context) -> None:
    package = pip_show(ctx)
    _smoke_import(ctx)
    print(
        f"Foundation PDU Python smoke passed: {package['Name']} "
        f"{package['Version']} ({package['Location']})"
    )


def create_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Hakoniwa PDU Python build driver")
    parser.add_argument(
        "command",
        choices=["doctor", "configure", "build", "install", "smoke"],
    )
    parser.add_argument("--config", default=None)
    parser.add_argument("--build-dir", default=None)
    parser.add_argument("--install-dir", default=None)
    parser.add_argument("--core-root", default=None)
    parser.add_argument("--state-dir", default=None, help="generated state directory (default: repository root/.hako; relative to cwd)")
    return parser


def main(argv: list[str] | None = None) -> int:
    args = create_parser().parse_args(argv)
    manifest = manifest_path(args.config)
    cfg = resolve_config(load_simple_yaml(manifest))
    ctx = Context(args, cfg, manifest)
    errors = doctor(ctx)
    print(
        f"Hakoniwa PDU Python: {ctx.os_name}-{ctx.arch}, "
        f"Python {platform.python_version()}"
    )
    print(f"Build directory: {ctx.build_dir}")
    print(f"Install prefix : {ctx.install_dir}")
    print(f"Foundation venv: {ctx.venv_dir}")
    print(f"Core root      : {ctx.core_root or 'not resolved'}")
    resolved = write_resolved(ctx, args.command)
    print(f"Resolved configuration: {resolved}")
    if args.command == "doctor":
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1 if errors else 0
    if errors:
        raise HakoError("doctor found blocking prerequisites: " + "; ".join(errors))
    if args.command == "build":
        build(ctx)
    elif args.command == "install":
        install(ctx)
    elif args.command == "smoke":
        smoke(ctx)
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except (HakoError, subprocess.CalledProcessError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(2)
