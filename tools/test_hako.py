from __future__ import annotations

import importlib.util
import sysconfig
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch


MODULE_PATH = Path(__file__).with_name("hako.py")
SPEC = importlib.util.spec_from_file_location("hako_pdu_python_tool", MODULE_PATH)
assert SPEC is not None and SPEC.loader is not None
HAKO = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = HAKO
SPEC.loader.exec_module(HAKO)


class ManifestTests(unittest.TestCase):
    def write_core_receipt(
        self,
        core_root: Path,
        artifact: str,
        *,
        create_artifact: bool = True,
        binding_mode: str = "soabi",
        abi_floor: str = "3.12",
        soabi: str | None = None,
    ) -> Path:
        if soabi is None:
            soabi = HAKO._normalized_python_abi(
                sysconfig.get_config_var("SOABI") or "",
                sysconfig.get_config_var("EXT_SUFFIX") or "",
            )
        python_lines = [
            "python:",
            f"  binding_mode: {binding_mode}",
            '  implementation: "CPython"',
            '  version: "3.12.10"',
        ]
        if binding_mode == "abi3":
            python_lines.extend(
                [
                    '  abi: "abi3"',
                    f'  abi_floor: "{abi_floor}"',
                ]
            )
        elif binding_mode == "soabi":
            python_lines.append(f'  soabi: "{soabi}"')
        python_lines.append(f'  artifact: "{artifact}"')
        receipt = (
            core_root
            / "share"
            / "hakoniwa"
            / "receipts"
            / "hakoniwa-core-pro.yaml"
        )
        receipt.parent.mkdir(parents=True, exist_ok=True)
        receipt.write_text(
            "\n".join(
                [
                    "schema_version: 1",
                    "component:",
                    "  id: hakoniwa-core-pro",
                    '  version: "1.0.0"',
                    '  source_revision: "core-revision"',
                    "build_limits:",
                    "  asset_num: 16",
                    *python_lines,
                ]
            )
            + "\n",
            encoding="utf-8",
        )
        artifact_path = core_root / artifact
        if create_artifact:
            artifact_path.parent.mkdir(parents=True, exist_ok=True)
            artifact_path.touch()
        return artifact_path

    def config(self):
        return HAKO.resolve_config(
            HAKO.load_simple_yaml(HAKO.repo_root() / "hakoniwa-build.yaml")
        )

    def test_repository_manifest_is_valid(self):
        self.assertEqual(self.config()["version"], 1)

    def test_default_manifest_is_repository_relative(self):
        self.assertEqual(
            HAKO.manifest_path(None),
            HAKO.repo_root() / "hakoniwa-build.yaml",
        )

    def test_venv_is_inside_install_prefix(self):
        args = HAKO.create_parser().parse_args(["doctor"])
        ctx = HAKO.Context(
            args,
            self.config(),
            HAKO.repo_root() / "hakoniwa-build.yaml",
        )
        self.assertEqual(ctx.venv_dir, ctx.install_dir / "python")

    def test_pip_show_rejects_non_foundation_location(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            args = HAKO.create_parser().parse_args(
                ["smoke", "--install-dir", temp_dir]
            )
            ctx = HAKO.Context(
                args,
                self.config(),
                HAKO.repo_root() / "hakoniwa-build.yaml",
            )
            completed = HAKO.subprocess.CompletedProcess(
                args=[],
                returncode=0,
                stdout=(
                    "Name: hakoniwa-pdu\n"
                    "Version: 1.6.3\n"
                    "Location: /usr/local/lib/python3.12/site-packages\n"
                ),
                stderr="",
            )
            with patch.object(HAKO.subprocess, "run", return_value=completed):
                with self.assertRaisesRegex(HAKO.HakoError, "non-Foundation"):
                    HAKO.pip_show(ctx)

    def test_doctor_does_not_require_host_setuptools(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            core = Path(temp_dir)
            args = HAKO.create_parser().parse_args(
                ["doctor", "--core-root", str(core)]
            )
            ctx = HAKO.Context(
                args,
                self.config(),
                HAKO.repo_root() / "hakoniwa-build.yaml",
            )
            extension = ".pyd" if ctx.os_name == "windows" else ".so"
            self.write_core_receipt(
                core,
                f"share/hakoniwa/python/hakopy{extension}",
            )

            with patch.object(HAKO.subprocess, "run") as run:
                run.return_value = HAKO.subprocess.CompletedProcess(
                    args=[], returncode=0
                )
                errors = HAKO.doctor(ctx)

            self.assertEqual(errors, [])
            commands = [call.args[0] for call in run.call_args_list]
            self.assertEqual(
                commands,
                [[sys.executable, "-c", "import pip"]],
            )

    def test_abi3_receipt_accepts_supported_cpython_metadata(self):
        contract = {
            "binding_mode": "abi3",
            "implementation": "CPython",
            "abi_floor": "3.12",
        }
        for minor in (12, 13, 14):
            with self.subTest(minor=minor):
                self.assertIsNone(
                    HAKO._python_contract_error(
                        contract,
                        {
                            "implementation": "CPython",
                            "major": 3,
                            "minor": minor,
                            "soabi": f"cpython-3{minor}",
                        },
                    )
                )

    def test_abi3_receipt_rejects_cpython_311_metadata(self):
        error = HAKO._python_contract_error(
            {
                "binding_mode": "abi3",
                "implementation": "CPython",
                "abi_floor": "3.12",
            },
            {
                "implementation": "CPython",
                "major": 3,
                "minor": 11,
                "soabi": "cpython-311",
            },
        )
        self.assertIn("3.12 or later", error)

    def test_soabi_receipt_requires_exact_soabi(self):
        contract = {"binding_mode": "soabi", "soabi": "cpython-312-test"}
        runtime = {
            "implementation": "CPython",
            "major": 3,
            "minor": 12,
            "soabi": "cpython-312-test",
        }
        self.assertIsNone(HAKO._python_contract_error(contract, runtime))
        runtime["soabi"] = "cpython-313-test"
        self.assertIn("does not match", HAKO._python_contract_error(contract, runtime))

    def test_old_receipt_with_soabi_still_requires_exact_match(self):
        runtime = {
            "implementation": "CPython",
            "major": 3,
            "minor": 12,
            "soabi": "cpython-312-test",
        }
        self.assertIsNone(
            HAKO._python_contract_error({"soabi": "cpython-312-test"}, runtime)
        )
        self.assertIn(
            "does not match",
            HAKO._python_contract_error({"soabi": "cpython-311-test"}, runtime),
        )

    def test_foundation_python_accepts_312_and_314_but_rejects_311(self):
        self.assertFalse(HAKO._is_supported_foundation_python(3, 11))
        self.assertTrue(HAKO._is_supported_foundation_python(3, 12))
        self.assertTrue(HAKO._is_supported_foundation_python(3, 14))
        self.assertFalse(HAKO._is_supported_foundation_python(4, 0))

    def test_stale_hakopy_cleanup_keeps_only_receipt_artifact(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            python_dir = Path(temp_dir)
            expected = python_dir / "hakopy.abi3.so"
            expected.touch()
            stale = [
                python_dir / "hakopy.so",
                python_dir / "hakopy.cpython-312-test.so",
                python_dir / "hakopy.cp312-win_amd64.pyd",
                python_dir / "hakopy.pyd",
            ]
            for path in stale:
                path.touch()
            unrelated = python_dir / "hakopy-helper.so"
            unrelated.touch()

            removed = HAKO._remove_stale_hakopy_artifacts(expected)

            self.assertEqual(set(removed), set(stale))
            self.assertEqual(
                sorted(path.name for path in python_dir.iterdir()),
                ["hakopy-helper.so", "hakopy.abi3.so"],
            )

    def test_hakopy_path_uses_windows_soabi_artifact_from_core_receipt(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            core = Path(temp_dir)
            args = HAKO.create_parser().parse_args(
                ["doctor", "--core-root", str(core)]
            )
            ctx = HAKO.Context(
                args,
                self.config(),
                HAKO.repo_root() / "hakoniwa-build.yaml",
            )
            ctx.os_name = "windows"
            expected = self.write_core_receipt(
                core,
                "share/hakoniwa/python/hakopy.cp312-win_amd64.pyd",
            )

            self.assertEqual(HAKO._hakopy_path(ctx), expected.resolve())

    def test_hakopy_path_accepts_posix_soabi_artifact_from_core_receipt(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            core = Path(temp_dir)
            args = HAKO.create_parser().parse_args(
                ["doctor", "--core-root", str(core)]
            )
            ctx = HAKO.Context(
                args,
                self.config(),
                HAKO.repo_root() / "hakoniwa-build.yaml",
            )
            ctx.os_name = "linux"
            expected = self.write_core_receipt(
                core,
                "share/hakoniwa/python/hakopy.cpython-312-x86_64-linux-gnu.so",
            )

            self.assertEqual(HAKO._hakopy_path(ctx), expected.resolve())

    def test_hakopy_path_rejects_artifact_outside_core_prefix(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            core = Path(temp_dir) / "core"
            args = HAKO.create_parser().parse_args(
                ["doctor", "--core-root", str(core)]
            )
            ctx = HAKO.Context(
                args,
                self.config(),
                HAKO.repo_root() / "hakoniwa-build.yaml",
            )
            ctx.os_name = "windows"
            self.write_core_receipt(
                core,
                "../hakopy.cp312-win_amd64.pyd",
                create_artifact=False,
            )

            with self.assertRaisesRegex(HAKO.HakoError, "escapes the Core prefix"):
                HAKO._hakopy_path(ctx)

    def test_hakopy_path_rejects_non_hakopy_extension(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            core = Path(temp_dir)
            args = HAKO.create_parser().parse_args(
                ["doctor", "--core-root", str(core)]
            )
            ctx = HAKO.Context(
                args,
                self.config(),
                HAKO.repo_root() / "hakoniwa-build.yaml",
            )
            ctx.os_name = "windows"
            self.write_core_receipt(
                core,
                "share/hakoniwa/python/hakopy-helper.cp312-win_amd64.pyd",
            )

            with self.assertRaisesRegex(HAKO.HakoError, "not a hakopy extension"):
                HAKO._hakopy_path(ctx)

    def test_hakopy_path_uses_unambiguous_legacy_artifact(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            core = Path(temp_dir)
            suffix = HAKO.EXTENSION_SUFFIXES[0]
            artifact = f"share/hakoniwa/python/hakopy{suffix}"
            expected = core / artifact
            self.write_core_receipt(
                core,
                artifact,
            )
            receipt = (
                core
                / "share"
                / "hakoniwa"
                / "receipts"
                / "hakoniwa-core-pro.yaml"
            )
            receipt.write_text(
                receipt.read_text(encoding="utf-8").replace(
                    f'  artifact: "{artifact}"\n',
                    "",
                ),
                encoding="utf-8",
            )
            args = HAKO.create_parser().parse_args(
                ["doctor", "--core-root", str(core)]
            )
            ctx = HAKO.Context(
                args,
                self.config(),
                HAKO.repo_root() / "hakoniwa-build.yaml",
            )
            ctx.os_name = "windows" if suffix.endswith(".pyd") else "macos"

            self.assertEqual(HAKO._hakopy_path(ctx), expected.resolve())

    def test_hakopy_path_rejects_ambiguous_legacy_artifacts(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            core = Path(temp_dir)
            first = "share/hakoniwa/python/hakopy.cp312-win_amd64.pyd"
            second = core / "share/hakoniwa/python/hakopy.pyd"
            self.write_core_receipt(core, first)
            second.touch()
            receipt = (
                core
                / "share"
                / "hakoniwa"
                / "receipts"
                / "hakoniwa-core-pro.yaml"
            )
            receipt.write_text(
                receipt.read_text(encoding="utf-8").replace(
                    f'  artifact: "{first}"\n',
                    "",
                ),
                encoding="utf-8",
            )
            args = HAKO.create_parser().parse_args(
                ["doctor", "--core-root", str(core)]
            )
            ctx = HAKO.Context(
                args,
                self.config(),
                HAKO.repo_root() / "hakoniwa-build.yaml",
            )
            ctx.os_name = "windows"

            with patch.object(
                HAKO,
                "EXTENSION_SUFFIXES",
                [".cp312-win_amd64.pyd", ".pyd"],
            ), self.assertRaisesRegex(HAKO.HakoError, "not unique"):
                HAKO._hakopy_path(ctx)

    def test_doctor_reports_missing_receipt_declared_artifact(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            core = Path(temp_dir)
            args = HAKO.create_parser().parse_args(
                ["doctor", "--core-root", str(core)]
            )
            ctx = HAKO.Context(
                args,
                self.config(),
                HAKO.repo_root() / "hakoniwa-build.yaml",
            )
            ctx.os_name = "windows"
            self.write_core_receipt(
                core,
                "share/hakoniwa/python/hakopy.cp312-win_amd64.pyd",
                create_artifact=False,
            )

            with patch.object(HAKO.subprocess, "run") as run:
                run.return_value = HAKO.subprocess.CompletedProcess(
                    args=[], returncode=0
                )
                errors = HAKO.doctor(ctx)

            self.assertEqual(len(errors), 1)
            self.assertIn("Receipt-declared hakopy artifact not found", errors[0])

    def test_build_uses_pep517_isolation(self):
        args = HAKO.create_parser().parse_args(["build"])
        ctx = HAKO.Context(
            args,
            self.config(),
            HAKO.repo_root() / "hakoniwa-build.yaml",
        )

        with patch.object(HAKO, "_run") as run:
            HAKO.build(ctx)

        command = run.call_args.args[0]
        self.assertNotIn("--no-build-isolation", command)
        self.assertEqual(command[:4], [sys.executable, "-m", "pip", "wheel"])

    def test_build_removes_stale_distribution_wheels(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            args = HAKO.create_parser().parse_args(
                ["build", "--build-dir", temp_dir]
            )
            ctx = HAKO.Context(
                args,
                self.config(),
                HAKO.repo_root() / "hakoniwa-build.yaml",
            )
            stale = ctx.build_dir / "hakoniwa_pdu-1.6.3-py3-none-any.whl"
            stale.parent.mkdir(parents=True, exist_ok=True)
            stale.touch()

            with patch.object(HAKO, "_run"):
                HAKO.build(ctx)

            self.assertFalse(stale.exists())

    def test_install_force_reinstalls_same_version_wheel_before_receipt(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            prefix = Path(temp_dir)
            args = HAKO.create_parser().parse_args(
                [
                    "install",
                    "--install-dir",
                    str(prefix),
                    "--core-root",
                    str(prefix),
                ]
            )
            ctx = HAKO.Context(
                args,
                self.config(),
                HAKO.repo_root() / "hakoniwa-build.yaml",
            )
            ctx.venv_dir.mkdir(parents=True)
            wheel = ctx.build_dir / "hakoniwa_pdu-1.6.3-py3-none-any.whl"
            hakopy = (
                prefix
                / "share"
                / "hakoniwa"
                / "python"
                / "hakopy.cpython-312-test.so"
            )

            with patch.object(Path, "is_file", return_value=True), patch.object(
                HAKO, "_wheel", return_value=wheel
            ), patch.object(HAKO, "_run") as run, patch.object(
                HAKO, "_site_packages", return_value=ctx.venv_dir
            ), patch.object(
                HAKO,
                "_require_hakopy",
                return_value=hakopy,
            ), patch.object(
                HAKO, "_remove_stale_hakopy_artifacts"
            ), patch.object(
                HAKO, "pip_show", return_value={
                    "Name": "hakoniwa-pdu",
                    "Version": "1.6.3",
                    "Location": str(ctx.venv_dir),
                }
            ), patch.object(
                HAKO, "_smoke_import"
            ), patch.object(
                HAKO, "write_receipt", return_value=Path("receipt.yaml")
            ):
                HAKO.install(ctx)

            commands = [call.args[0] for call in run.call_args_list]
            self.assertIn(
                [
                    str(ctx.venv_python),
                    "-m",
                    "pip",
                    "install",
                    "--force-reinstall",
                    "--no-deps",
                    str(wheel),
                ],
                commands,
            )
            self.assertEqual(
                (ctx.venv_dir / "hakoniwa_foundation_core.pth").read_text(
                    encoding="utf-8"
                ),
                str(hakopy.parent) + "\n",
            )

    def test_receipt_declares_launcher_background_lifecycle(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            args = HAKO.create_parser().parse_args(
                [
                    "install",
                    "--install-dir",
                    temp_dir,
                    "--core-root",
                    temp_dir,
                ]
            )
            ctx = HAKO.Context(
                args,
                self.config(),
                HAKO.repo_root() / "hakoniwa-build.yaml",
            )
            dependency = {
                "version": "1.0.0",
                "source_revision": "core-revision",
                "build_limits": {
                    "asset_num": 16,
                },
            }
            with patch.object(HAKO.shutil, "copyfile"), patch.object(
                HAKO, "_read_core_receipt", return_value=dependency
            ), patch.object(
                HAKO, "_command_output", return_value="pdu-python-revision"
            ):
                receipt = HAKO.write_receipt(
                    ctx,
                    {
                        "Name": "hakoniwa-pdu",
                        "Version": "1.6.4",
                        "Location": str(ctx.venv_dir),
                    },
                )

            content = receipt.read_text(encoding="utf-8")
            self.assertIn("launcher_background_lifecycle: true", content)


class StateDirectoryTests(unittest.TestCase):
    def context(self, root, state=None):
        from unittest.mock import patch
        args = HAKO.create_parser().parse_args(["install"] + (["--state-dir", str(state)] if state is not None else []))
        cfg = HAKO.resolve_config(HAKO.load_simple_yaml(Path(__file__).resolve().parents[1] / "hakoniwa-build.yaml"))
        with patch.object(HAKO, "repo_root", return_value=root):
            return HAKO.Context(args, cfg, root / "hakoniwa-build.yaml")

    def write(self, ctx):
        return HAKO.write_resolved(ctx, "install")

    def receipt(self, ctx, root):
        from unittest.mock import patch
        ctx.install_dir = root / "install"
        dependency = {"version": "1", "source_revision": "test", "build_limits": {}}
        with patch.object(HAKO, "_read_core_receipt", return_value=dependency), patch.object(HAKO, "_command_output", return_value="test-revision"):
            receipt = HAKO.write_receipt(ctx, {"Version": "1"})
        return receipt.parent / "resolved" / "hakoniwa-pdu-python.yaml"

    def test_default_state_remains_repository_local(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            ctx = self.context(root)
            self.assertEqual(self.write(ctx), root / ".hako/resolved-build.yaml")

    def test_two_states_and_receipts_do_not_use_legacy_state(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            legacy = root / ".hako/resolved-build.yaml"
            legacy.parent.mkdir()
            legacy.write_text("legacy sentinel", encoding="utf-8")
            contexts = [self.context(root, root / name) for name in ("state-a", "state-b")]
            contexts[0].build_dir = root / "build-a"
            contexts[1].build_dir = root / "build-b"
            first = self.write(contexts[0])
            before = first.read_bytes()
            second = self.write(contexts[1])
            self.assertEqual(first.read_bytes(), before)
            self.assertNotEqual(first.read_bytes(), second.read_bytes())
            for ctx in (contexts[0], contexts[1], contexts[0]):
                self.assertEqual(self.receipt(ctx, root).read_bytes(),
                                 (ctx.hako_state_dir / "resolved-build.yaml").read_bytes())
            self.assertEqual(legacy.read_text(), "legacy sentinel")

    def test_relative_state_is_resolved_from_invocation_directory(self):
        import os
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary).resolve()
            repo = root / "repo"
            repo.mkdir()
            previous = Path.cwd()
            try:
                os.chdir(root)
                ctx = self.context(repo, Path("relative-state"))
            finally:
                os.chdir(previous)
            self.assertEqual(ctx.hako_state_dir, root / "relative-state")
            self.assertEqual(self.write(ctx), root / "relative-state/resolved-build.yaml")


if __name__ == "__main__":
    unittest.main()
