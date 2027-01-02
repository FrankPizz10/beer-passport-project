"""Focused tests for the bp command adapter."""
import contextlib
import io
import json
import os
import subprocess
import sys
import time
from pathlib import Path
import tempfile
import threading
import unittest
from unittest.mock import Mock, patch

import bp_cli


class BpCliTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        owners = patch.object(bp_cli, "IOS_OWNERS", Path(self.temp.name) / "ios-owners")
        owners.start()
        self.addCleanup(owners.stop)
        for name in ("RUNS", "LOCKS"):
            isolated = patch.object(bp_cli, name, Path(self.temp.name) / name.lower())
            isolated.start()
            self.addCleanup(isolated.stop)
        provenance = patch.object(bp_cli.bp_provenance, "build_environment", return_value=dict(os.environ))
        provenance.start()
        self.addCleanup(provenance.stop)
        self.roots = {name: Path(self.temp.name) / name for name in bp_cli.DEFAULTS}
        for path in self.roots.values():
            path.mkdir()

    def test_paired_sessions_block_owned_shutdown(self):
        owners = Path(self.temp.name) / "ios-owners"
        owners.mkdir(mode=0o700)
        device = owners / "device"
        device.mkdir()
        (device / "owner.json").write_text('{"owner":"codex"}')
        with patch.object(bp_cli, "IOS_OWNERS", owners), \
                patch.object(bp_cli, "_service_down_owned_locked") as down, \
                contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(bp_cli._service_down_owned("shared", self.roots), 3)
            self.assertEqual(bp_cli._service_down_owned("mobile", self.roots), 0)
            down.assert_not_called()

    def test_peer_reservation_blocks_shutdown_until_session_releases(self):
        # Separate callers share IOS_OWNERS, even when their lease directories differ.
        with patch.object(bp_cli, "_service_down_owned_locked", return_value=0) as down, \
                contextlib.redirect_stderr(io.StringIO()):
            with bp_cli._shared_borrow_reservation():
                # Startup, before any device lease exists.
                self.assertEqual(bp_cli._service_down_owned("shared", self.roots), 3)
                down.assert_not_called()
                # Protection continues after the device lease is acquired.
                device = bp_cli.IOS_OWNERS / "device"
                device.mkdir()
                (device / "owner.json").write_text('{"owner":"frank"}')
                self.assertEqual(bp_cli._service_down_owned("shared", self.roots), 3)
                (device / "owner.json").unlink()
                device.rmdir()
            self.assertEqual(bp_cli._service_down_owned("shared", self.roots), 0)
            down.assert_called_once_with("shared", self.roots)

    def test_failed_startup_releases_only_its_reservation(self):
        with bp_cli._shared_borrow_reservation():
            with self.assertRaisesRegex(ValueError, "startup failed"):
                with bp_cli._shared_borrow_reservation():
                    self.assertEqual(len(list(bp_cli.IOS_OWNERS.glob("shared-borrow-*.json"))), 2)
                    raise ValueError("startup failed")
            self.assertEqual(len(list(bp_cli.IOS_OWNERS.glob("shared-borrow-*.json"))), 1)
        self.assertEqual(list(bp_cli.IOS_OWNERS.glob("shared-borrow-*.json")), [])

    def test_reservation_waits_for_shutdown_admission_lock(self):
        entered, acquired = threading.Event(), threading.Event()
        def reserve():
            entered.set()
            with bp_cli._shared_borrow_reservation():
                acquired.set()
        with bp_cli._paired_ios_guard(include_legacy=True):
            thread = threading.Thread(target=reserve)
            thread.start()
            self.assertTrue(entered.wait(2))
            self.assertFalse(acquired.wait(.05))
        thread.join(2)
        self.assertTrue(acquired.is_set())

    def test_unverifiable_reservation_and_owner_cannot_authorize_shutdown(self):
        bp_cli.IOS_OWNERS.mkdir(mode=0o700)
        (bp_cli.IOS_OWNERS / "shared-borrow-stale.json").write_text("invalid")
        with patch.object(bp_cli, "_service_down_owned_locked") as down, \
                contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(bp_cli._service_down_owned("shared", self.roots), 3)
            down.assert_not_called()
        (bp_cli.IOS_OWNERS / "shared-borrow-stale.json").unlink()
        with patch.object(bp_cli, "_read_lease", return_value={"_invalid": True}), \
                contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(bp_cli._service_down_owned("shared", self.roots), 3)

    def test_mobile_identity_includes_account_and_device(self):
        with patch.dict(os.environ, {"IOS_SIMULATOR_OWNER": "codex",
                                    "IOS_SIMULATOR_UDID": "device",
                                    "IOS_SIMULATOR_TEST_ACCOUNT": "jamie"}), \
                patch.object(bp_cli.subprocess, "run",
                             return_value=subprocess.CompletedProcess([], 0, "revision\n")):
            identity = bp_cli._identity(self.roots["mobile"], "mobile", "synthetic")
        self.assertEqual(identity["account"], "jamie")
        self.assertEqual(identity["simulator_udid"], "device")
        self.assertEqual(identity["metro_port"], "8082")

    def invoke(self, args, code=0):
        calls = []

        def run(command, cwd):
            calls.append((command, cwd))
            return code

        with patch.object(bp_cli, "run_repo", side_effect=lambda _roots, repo, cmd: run(cmd, self.roots[repo])):
            result = bp_cli.main(args)
        return result, calls

    def test_status_explains_unverified_services_without_claiming_readiness(self):
        output = io.StringIO()
        with patch.object(bp_cli, "_compose_snapshot", return_value=None), \
                patch.object(bp_cli, "auth_ready", return_value=False), \
                patch.object(bp_cli, "_peer_shared_snapshot", return_value=None), \
                contextlib.redirect_stderr(output):
            bp_cli._status_explanation(self.roots)
        self.assertIn("could not verify containers", output.getvalue())
        self.assertIn("Auth Emulator: not verified", output.getvalue())
        self.assertIn("not a fresh-launch recommendation", output.getvalue())

    def test_status_distinguishes_stopped_and_healthy_projects(self):
        healthy = [{"service": "postgres", "running": True, "health": "healthy"},
                   {"service": "api", "running": True, "health": "none"}]
        stopped = [{"service": "postgres", "running": False},
                   {"service": "api", "running": False}]
        output = io.StringIO()
        with patch.object(bp_cli, "_compose_snapshot", side_effect=[stopped, healthy]), \
                patch.object(bp_cli, "auth_ready", return_value=True), \
                patch.object(bp_cli, "_peer_shared_snapshot", return_value=None), \
                patch.object(bp_cli.franksim, "account_ready", return_value=False), \
                contextlib.redirect_stderr(output):
            bp_cli._status_explanation(self.roots)
        self.assertIn("not running", output.getvalue())
        self.assertIn("containers and PostgreSQL health verified", output.getvalue())
        self.assertIn("API health endpoint not checked", output.getvalue())

    def test_peer_stack_requires_recorded_container_identity_and_health(self):
        common = Path(self.temp.name) / "common"
        peer = common / "worktrees" / "peer" / "bp-runs"
        peer.mkdir(parents=True)
        root = self.roots["server"]
        identity = {"root": str(root), "device": 1, "inode": 2,
                    "revision": "old", "compose_project": f"beerpassport-frank-{os.getuid()}",
                    "postgres_port": 54329, "api_port": 3000, "containers": ["api", "pg"]}
        (peer / "shared.json").write_text(json.dumps({"created": True, "identity": identity}))
        healthy = [{"service": "postgres", "running": True, "health": "healthy"},
                   {"service": "api", "running": True, "health": "none"}]
        with patch.object(bp_cli, "COMMON_GIT_DIR", common), \
                patch.object(bp_cli, "_identity", return_value={**identity, "revision": "new"}), \
                patch.object(bp_cli, "_api_healthy", return_value=True), \
                patch.object(bp_cli, "_owned_compose_snapshot", return_value=healthy) as inspect:
            result = bp_cli._peer_shared_snapshot(root)
            self.assertEqual(result[0]["identity"]["revision"], "old")
            inspect.assert_called_once_with(root, identity)
            with patch.object(bp_cli, "_identity", return_value={**identity, "device": 9}), \
                    patch.object(bp_cli.bp_resources, "checkout_continuity", return_value=False) as continuity:
                self.assertIsNone(bp_cli._peer_shared_snapshot(root))
                continuity.return_value = True
                self.assertEqual(bp_cli._peer_shared_snapshot(root)[1], healthy)
                inspect.return_value = None
                self.assertIsNone(bp_cli._peer_shared_snapshot(root))

        with patch.object(bp_cli, "COMMON_GIT_DIR", common), \
                patch.object(bp_cli, "_identity", return_value=identity), \
                patch.object(bp_cli, "_owned_compose_snapshot", return_value=None):
            self.assertIsNone(bp_cli._peer_shared_snapshot(root))
        with patch.object(bp_cli, "COMMON_GIT_DIR", common), \
                patch.object(bp_cli, "_identity", return_value=identity), \
                patch.object(bp_cli, "_owned_compose_snapshot", return_value=healthy), \
                patch.object(bp_cli, "_api_healthy", return_value=False):
            self.assertIsNone(bp_cli._peer_shared_snapshot(root))

    def test_peer_stack_rejects_other_checkout_or_stopping_lease(self):
        common = Path(self.temp.name) / "common"
        peer = common / "worktrees" / "peer" / "bp-runs"
        peer.mkdir(parents=True)
        record = {"created": True, "state": "stopping", "identity": {"root": "other"}}
        (peer / "shared.json").write_text(json.dumps(record))
        with patch.object(bp_cli, "COMMON_GIT_DIR", common), \
                patch.object(bp_cli, "_identity", return_value={"root": "current"}), \
                patch.object(bp_cli, "_owned_compose_snapshot") as inspect:
            self.assertIsNone(bp_cli._peer_shared_snapshot(self.roots["server"]))
            record["state"] = "running"
            (peer / "shared.json").write_text(json.dumps(record))
            self.assertIsNone(bp_cli._peer_shared_snapshot(self.roots["server"]))
            inspect.assert_not_called()

    def test_standard_text_size_requires_live_matching_device_owner(self):
        device = "00000000-0000-0000-0000-000000000001"
        base = bp_cli.IOS_OWNERS
        base.mkdir(mode=0o700)
        (base / device).mkdir()
        record = {"owner": "frank", "pid": 123, "root": "/frank", "identity": "start"}
        (base / device / "owner.json").write_text(json.dumps(record))
        proc = Mock(pid=123)
        proc.poll.return_value = None
        identity = {"simulator_udid": device, "root": "/frank"}
        def run(args, **_kwargs):
            return subprocess.CompletedProcess(args, 0, "start\n" if args[0] == "ps" else "")
        with patch.object(bp_cli.subprocess, "run", side_effect=run) as command:
            bp_cli._apply_frank_text_size(proc, identity)
            self.assertEqual(command.call_args.args[0],
                             ["xcrun", "simctl", "ui", device, "content_size", "large"])
        record["pid"] = 456
        (base / device / "owner.json").write_text(json.dumps(record))
        with patch.object(bp_cli.subprocess, "run") as command:
            bp_cli._apply_frank_text_size(proc, identity)
            command.assert_not_called()

    def test_runtime_selects_matching_pin_and_npm(self):
        root = self.roots["mobile"]
        (root / ".nvmrc").write_text("24.22.1\n")
        (root / "package.json").write_text('{"packageManager":"npm@10.9.4"}')
        candidate = Path(self.temp.name) / "versions/node/v24.22.1/bin"
        candidate.mkdir(parents=True)
        def run(args, **kwargs):
            return subprocess.CompletedProcess(args, 0, "10.9.4\n" if args[0].endswith("npm") else "v24.22.1\n")
        with patch.dict(os.environ, {"NVM_DIR": self.temp.name}), patch.object(bp_cli.shutil, "which", return_value=None), patch.object(bp_cli.subprocess, "run", side_effect=run):
            self.assertEqual(bp_cli.runtime_bin(root), (candidate, "24.22.1", "10.9.4", candidate / "node", str(candidate / "npm")))

    def test_runtime_skips_wrong_versions(self):
        root = self.roots["mobile"]
        (root / ".nvmrc").write_text("24")
        versions = Path(self.temp.name) / "versions/node"
        for version in ("v26.0.0", "v24.2.0"):
            (versions / version / "bin").mkdir(parents=True)
        def run(args, **kwargs):
            return subprocess.CompletedProcess(args, 0, "v26.0.0" if "v26" in args[0] else "v24.2.0")
        with patch.dict(os.environ, {"NVM_DIR": self.temp.name}), patch.object(bp_cli.shutil, "which", return_value=None), patch.object(bp_cli.subprocess, "run", side_effect=run):
            self.assertEqual(bp_cli.runtime_bin(root)[1], "24.2.0")

    def test_runtime_uses_node_local_npm_not_mixed_path_shim(self):
        root = self.roots["mobile"]
        (root / ".nvmrc").write_text("24.22.1")
        (root / "package.json").write_text('{"packageManager":"npm@10.9.4"}')
        install = Path(self.temp.name) / "versions/node/v24.22.1/bin"
        install.mkdir(parents=True)
        (install / "node").touch()
        (install / "npm").touch()
        system_npm = str((Path(self.temp.name) / "shims/npm").resolve())
        def run(args, **kwargs):
            return subprocess.CompletedProcess(args, 0, "v24.22.1\n" if args[-1] == "--version" and str(args[0]).endswith("node") else "10.9.4\n")
        with patch.dict(os.environ, {"NVM_DIR": self.temp.name}), patch.object(bp_cli.shutil, "which", side_effect=["/usr/bin/node", system_npm]), patch.object(bp_cli.subprocess, "run", side_effect=run):
            result = bp_cli.runtime_bin(root)
        self.assertEqual(result[0], Path("/usr/bin"))
        self.assertEqual(result[4], str((Path(self.temp.name) / "shims/npm").resolve()))

    def test_runtime_rejects_missing_node_local_npm(self):
        root = self.roots["mobile"]
        (root / ".nvmrc").write_text("24.22.1")
        (root / "package.json").write_text('{"packageManager":"npm@10.9.4"}')
        install = Path(self.temp.name) / "versions/node/v24.22.1/bin"
        install.mkdir(parents=True)
        def run(args, **kwargs):
            return subprocess.CompletedProcess(args, 0, "v24.22.1\n")
        with patch.dict(os.environ, {"NVM_DIR": self.temp.name}), patch.object(bp_cli.shutil, "which", return_value=None), patch.object(bp_cli.subprocess, "run", side_effect=run):
            with self.assertRaisesRegex(ValueError, "no available Node"):
                bp_cli.runtime_bin(root)

    def test_runtime_unavailable_and_unpinned_are_diagnostic(self):
        root = self.roots["server"]
        with self.assertRaisesRegex(ValueError, "no .nvmrc runtime pin"):
            bp_cli.runtime_bin(root)
        (root / ".nvmrc").write_text("24.22.1")
        with patch.dict(os.environ, {"NVM_DIR": self.temp.name}), patch.object(bp_cli.shutil, "which", return_value=None):
            with self.assertRaisesRegex(ValueError, "no available Node 24.22.1"):
                bp_cli.runtime_bin(root)

    def test_exec_forwards_arguments_and_propagates_exit_code(self):
        with patch.object(bp_cli, "roots_from_env", return_value=self.roots), patch.object(bp_cli, "validate_repo", return_value=0), patch.object(bp_cli, "runtime_bin", return_value=(Path("/node/bin"), "24.22.1", "10.9.4", Path("/node/bin/node"), "/node/bin/npm")), patch.object(bp_cli.subprocess, "run", return_value=subprocess.CompletedProcess([], 37)) as run:
            self.assertEqual(bp_cli.main(["exec", "mobile", "--", "npm", "run", "test", "--", "a b"]), 37)
            self.assertEqual(run.call_args.args[0], ["npm", "run", "test", "--", "a b"])
            self.assertEqual(run.call_args.kwargs["cwd"], self.roots["mobile"])
            self.assertTrue(run.call_args.kwargs["env"]["PATH"].startswith("/node/bin" + os.pathsep))

    def test_doctor_mobile_reuses_existing_doctor_json(self):
        result, calls = self.invoke(["doctor", "mobile", "--json"])
        self.assertEqual(result, 0)
        self.assertEqual(calls[0][0], ["npm", "run", "--silent", "ios:doctor", "--", "--json"])

    def test_doctor_preserves_all_repository_diagnostics(self):
        calls = []
        with patch.object(bp_cli, "roots_from_env", return_value=self.roots), \
                patch.object(bp_cli.startup, "inspect", side_effect=lambda repo, *args:
                             calls.append(repo) or {"project": repo, "checkout": "ok"}), \
                contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(bp_cli.main(["doctor"]), 0)
        self.assertEqual(calls, ["hub", "mobile", "server", "admin"])

    def test_services_is_separate_additive_port_diagnostic(self):
        with patch.object(bp_cli, "_port_state", return_value="free") as port, \
                contextlib.redirect_stdout(io.StringIO()) as output:
            self.assertEqual(bp_cli.main(["services"]), 0)
        self.assertEqual(port.call_count, 4)
        self.assertIn("auth-emulator", output.getvalue())

    def test_shared_runtime_defaults_preserve_existing_cli_settings(self):
        self.assertEqual(bp_cli._shared_runtime(self.roots["server"]), {
            "compose": self.roots["server"] / "docker-compose.local.yml",
            "project": "beerpassport-local", "postgres_port": 54329, "api_port": 3000,
        })

    def test_wrapper_group_signal_requires_live_matching_group(self):
        proc = Mock(pid=765, poll=Mock(return_value=None))
        with patch.object(bp_cli.os, "getpgid", return_value=765), patch.object(bp_cli.os, "killpg") as killpg:
            self.assertTrue(bp_cli._stop_wrapper_owned_group(proc))
            killpg.assert_called_once_with(765, bp_cli.signal.SIGTERM)
        with patch.object(bp_cli.os, "getpgid", return_value=999), patch.object(bp_cli.os, "killpg") as killpg:
            self.assertFalse(bp_cli._stop_wrapper_owned_group(proc))
            killpg.assert_not_called()
        proc.poll.return_value = 0
        with patch.object(bp_cli.os, "getpgid") as getpgid:
            self.assertFalse(bp_cli._stop_wrapper_owned_group(proc))
            getpgid.assert_not_called()

    def test_verify_resume_is_forwarded_to_existing_verifier(self):
        result, calls = self.invoke(["verify", "mobile", "--resume"])
        self.assertEqual(result, 0)
        self.assertEqual(calls[0][0], ["npm", "run", "--silent", "ios:verify", "--", "--resume"])

    def test_verify_rejects_unsupported_flags(self):
        output = io.StringIO()
        with contextlib.redirect_stderr(output):
            result = bp_cli.main(["verify", "mobile", "--force"])
        self.assertEqual(result, 2)
        self.assertIn("Usage:", output.getvalue())

    def test_mobile_start_keeps_normal_and_synthetic_modes_distinct(self):
        calls = []
        process = Mock(pid=3344, poll=Mock(return_value=0), returncode=0)
        with patch.object(bp_cli, "RUNS", Path(self.temp.name) / "leases"), \
                patch.object(bp_cli, "LOCKS", Path(self.temp.name) / "locks"), \
                patch.object(bp_cli, "probe", return_value=("ok", "origin")), \
                patch.object(bp_cli, "is_expected_origin", return_value=True), \
                patch.object(bp_cli, "_identity", return_value={"root": str(self.roots["mobile"])}), \
                patch.object(bp_cli, "_write_lease"), \
                patch.object(bp_cli.subprocess, "Popen", side_effect=lambda command, **_kwargs: calls.append(command) or process):
            self.assertEqual(bp_cli._service_up("mobile", self.roots), 0)
            self.assertEqual(bp_cli._service_up("mobile", self.roots, "synthetic"), 0)
        self.assertEqual(calls, [["npm", "run", "--silent", "ios:simulator"],
                                 ["npm", "run", "--silent", "ios:simulator:test"]])

    def test_check_stops_and_propagates_first_failure(self):
        result, calls = self.invoke(["check", "server"], code=17)
        self.assertEqual(result, 17)
        self.assertEqual(len(calls), 1)
        self.assertEqual(calls[0][0], ["npm", "run", "lint"])

    def test_missing_checkout_is_clear_and_nonzero(self):
        roots = dict(self.roots, mobile=Path(self.temp.name) / "missing")
        output = io.StringIO()
        with contextlib.redirect_stderr(output):
            result = bp_cli.run_repo(roots, "mobile", ["npm", "test"])
        self.assertEqual(result, 2)
        self.assertIn("mobile checkout not found", output.getvalue())
        self.assertIn("BP_MOBILE_ROOT", output.getvalue())

    def test_unavailable_underlying_command_is_clear_and_127(self):
        with patch.object(bp_cli.subprocess, "run", side_effect=FileNotFoundError):
            output = io.StringIO()
            with contextlib.redirect_stderr(output):
                result = bp_cli.execute(["not-installed"], self.roots["hub"])
        self.assertEqual(result, 127)
        self.assertIn("required command unavailable: not-installed", output.getvalue())

    def test_origin_validator_accepts_https_and_ssh_formats(self):
        expected = "FrankPizz10/beer-passport"
        for origin in (
            "https://github.com/FrankPizz10/beer-passport.git",
            "https://github.com:443/FrankPizz10/beer-passport.git",
            "git@github.com:FrankPizz10/beer-passport.git",
            "ssh://git@github.com/FrankPizz10/beer-passport.git",
        ):
            with self.subTest(origin=origin):
                self.assertTrue(bp_cli.is_expected_origin(origin, expected))

    def test_origin_validator_rejects_other_repositories_and_hosts(self):
        expected = "FrankPizz10/beer-passport"
        for origin in (
            "https://github.com/other/beer-passport.git",
            "https://example.com/FrankPizz10/beer-passport.git",
            "git@github.com:FrankPizz10/beer-passport-admin.git",
        ):
            with self.subTest(origin=origin):
                self.assertFalse(bp_cli.is_expected_origin(origin, expected))

    def test_valid_worktree_path_runs_command_after_origin_verification(self):
        calls = []
        with patch.object(bp_cli, "probe", return_value=("ok", "git@github.com:FrankPizz10/beer-passport.git")) as probe, \
                patch.object(bp_cli, "execute", side_effect=lambda argv, cwd: calls.append((argv, cwd)) or 0):
            result = bp_cli.run_repo(self.roots, "mobile", ["npm", "test"])
        self.assertEqual(result, 0)
        probe.assert_called_once()
        self.assertEqual(calls, [(["npm", "test"], self.roots["mobile"])])

    def test_wrong_repository_override_is_rejected_before_command(self):
        with patch.object(bp_cli, "probe", return_value=("ok", "https://github.com/FrankPizz10/beer-passport-admin.git")), \
                patch.object(bp_cli, "execute") as execute, contextlib.redirect_stderr(io.StringIO()) as output:
            result = bp_cli.run_repo(self.roots, "mobile", ["npm", "test"])
        self.assertEqual(result, 2)
        self.assertIn("wrong repository", output.getvalue())
        execute.assert_not_called()

    def test_missing_git_metadata_is_rejected_before_command(self):
        with patch.object(bp_cli, "probe", return_value=("unknown", "")), \
                patch.object(bp_cli, "execute") as execute, contextlib.redirect_stderr(io.StringIO()) as output:
            result = bp_cli.run_repo(self.roots, "server", ["npm", "test"])
        self.assertEqual(result, 2)
        self.assertIn("local Git origin is unavailable", output.getvalue())
        self.assertIn("BP_SERVER_ROOT", output.getvalue())
        execute.assert_not_called()

    def test_context_a4_points_to_approved_brief(self):
        with tempfile.TemporaryDirectory() as directory:
            hub = Path(directory)
            (hub / "issues").mkdir()
            (hub / "issues/015-api-contracts.md").touch()
            roots = dict(self.roots, hub=hub)
            with patch.object(bp_cli, "roots_from_env", return_value=roots), contextlib.redirect_stdout(io.StringIO()) as output:
                result = bp_cli.main(["context", "A4"])
        self.assertEqual(result, 0)
        self.assertIn("015-api-contracts.md", output.getvalue())

    def test_shared_cold_start_records_owned_lease_after_compose(self):
        compose = self.roots["server"] / "docker-compose.local.yml"
        compose.touch()
        with patch.object(bp_cli, "RUNS", Path(self.temp.name) / "leases"), \
                patch.object(bp_cli, "LOCKS", Path(self.temp.name) / "locks"), \
                patch.object(bp_cli, "_port_state", return_value="free"), \
                patch.object(bp_cli, "probe", return_value=("ok", "origin")), \
                patch.object(bp_cli, "is_expected_origin", return_value=True), \
                patch.object(bp_cli, "_identity", return_value={"root": str(self.roots["server"])}), \
                patch.object(bp_cli, "_compose_snapshot", return_value=[]), \
                patch.object(bp_cli, "_wait_compose_ready", return_value=[{"id": "p1", "service": "postgres", "running": True, "health": "healthy"},
                                                                             {"id": "a1", "service": "api", "running": True, "health": "none"}]), \
                patch.object(bp_cli, "execute", return_value=0) as execute:
            self.assertEqual(bp_cli._service_up("shared", self.roots), 0)
            execute.assert_called_once()
            self.assertEqual(execute.call_args.args[0][3], "beerpassport-local")
            lease = json.loads((Path(self.temp.name) / "leases/shared.json").read_text())
            self.assertTrue(lease["created"])
            self.assertEqual(lease["identity"]["compose_project"], "beerpassport-local")

    def test_warm_compatible_service_is_reused_as_borrowed(self):
        compose = self.roots["server"] / "docker-compose.local.yml"
        compose.touch()
        with patch.object(bp_cli, "RUNS", Path(self.temp.name) / "leases"), \
                patch.object(bp_cli, "LOCKS", Path(self.temp.name) / "locks"), \
                patch.object(bp_cli, "_port_state", return_value="busy"), \
                patch.object(bp_cli, "probe", return_value=("ok", "origin")), \
                patch.object(bp_cli, "is_expected_origin", return_value=True), \
                patch.object(bp_cli, "_identity", return_value={"root": str(self.roots["server"])}), \
                patch.object(bp_cli, "_compose_snapshot", return_value=[{"id": "p1", "service": "postgres", "running": True, "health": "healthy"},
                                                                               {"id": "a1", "service": "api", "running": True, "health": "none"}]), \
                patch.object(bp_cli, "_api_healthy", return_value=True), \
                    patch.object(bp_cli, "execute") as execute, contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(bp_cli._service_up("shared", self.roots), 0)
            execute.assert_not_called()
            self.assertFalse((Path(self.temp.name) / "leases/shared.json").exists())

    def test_owned_shared_shutdown_then_restart_reuses_exact_stopped_containers(self):
        root = self.roots["server"]
        (root / "docker-compose.local.yml").touch()
        run_dir = Path(self.temp.name) / "leases"
        run_dir.mkdir()
        identity = {"root": str(root), "revision": "r1", "device": 1, "inode": 2,
                    "mode": "normal", "compose_project": "beerpassport-local",
                    "containers": ["p1", "a1"]}
        lease = {"run_id": "owned-run", "created": True, "identity": identity}
        (run_dir / "shared.json").write_text(json.dumps(lease))
        running = [{"id": "a1", "service": "api", "running": True, "health": "none"},
                   {"id": "p1", "service": "postgres", "running": True, "health": "healthy"}]
        stopped = [{"id": "a1", "service": "api", "running": False, "health": "none"},
                   {"id": "p1", "service": "postgres", "running": False, "health": "healthy"}]
        ready = [{"id": "a1", "service": "api", "running": True, "health": "none"},
                 {"id": "p1", "service": "postgres", "running": True, "health": "healthy"}]
        with patch.object(bp_cli, "RUNS", run_dir), patch.object(bp_cli, "LOCKS", Path(self.temp.name) / "locks"), \
                patch.object(bp_cli, "_identity", return_value=identity), \
                patch.object(bp_cli, "_owned_compose_snapshot", side_effect=[running, stopped]), \
                patch.object(bp_cli, "_stop_compose_ids", return_value=0) as stop:
            self.assertEqual(bp_cli._service_down_owned("shared", self.roots), 0)
            stop.assert_called_once_with(root, ["a1", "p1"])
            persisted = json.loads((run_dir / "shared.json").read_text())
            self.assertEqual(persisted["state"], "stopped")
            self.assertEqual(persisted["identity"]["containers"], ["p1", "a1"])
        with patch.object(bp_cli, "RUNS", run_dir), patch.object(bp_cli, "LOCKS", Path(self.temp.name) / "locks"), \
                patch.object(bp_cli, "_port_state", return_value="free"), \
                patch.object(bp_cli, "probe", return_value=("ok", "origin")), \
                patch.object(bp_cli, "is_expected_origin", return_value=True), \
                patch.object(bp_cli, "_identity", return_value=identity), \
                patch.object(bp_cli, "_compose_snapshot", return_value=stopped), \
                patch.object(bp_cli, "_owned_compose_snapshot", return_value=stopped), \
                patch.object(bp_cli, "_wait_compose_ready", return_value=ready), \
                patch.object(bp_cli, "execute", return_value=0) as execute:
            self.assertEqual(bp_cli._service_up("shared", self.roots), 0)
            execute.assert_called_once()
            self.assertEqual(execute.call_args.args[0][-5:], ["up", "--no-recreate", "-d", "postgres", "api"])
            persisted = json.loads((run_dir / "shared.json").read_text())
            self.assertEqual(persisted["state"], "running")
            self.assertEqual(persisted["identity"]["containers"], ["a1", "p1"])

    def test_foreign_compose_project_on_busy_port_is_rejected(self):
        compose = self.roots["server"] / "docker-compose.local.yml"
        compose.touch()
        with patch.object(bp_cli, "RUNS", Path(self.temp.name) / "leases"), \
                patch.object(bp_cli, "LOCKS", Path(self.temp.name) / "locks"), \
                patch.object(bp_cli, "_port_state", return_value="busy"), \
                patch.object(bp_cli, "probe", return_value=("ok", "origin")), \
                patch.object(bp_cli, "is_expected_origin", return_value=True), \
                patch.object(bp_cli, "_identity", return_value={"root": str(self.roots["server"])}), \
                patch.object(bp_cli, "_compose_snapshot", return_value=None), \
                patch.object(bp_cli, "execute") as execute, contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(bp_cli._service_up("shared", self.roots), 3)
            execute.assert_not_called()

    def test_unavailable_compose_inspection_with_free_ports_fails_closed(self):
        compose = self.roots["server"] / "docker-compose.local.yml"
        compose.touch()
        with patch.object(bp_cli, "RUNS", Path(self.temp.name) / "leases"), \
                patch.object(bp_cli, "LOCKS", Path(self.temp.name) / "locks"), \
                patch.object(bp_cli, "_port_state", return_value="free"), \
                patch.object(bp_cli, "probe", return_value=("ok", "origin")), \
                patch.object(bp_cli, "is_expected_origin", return_value=True), \
                patch.object(bp_cli, "_identity", return_value={"root": str(self.roots["server"])}), \
                patch.object(bp_cli, "_compose_snapshot", return_value=None), \
                patch.object(bp_cli, "execute") as execute, contextlib.redirect_stderr(io.StringIO()) as error:
            self.assertEqual(bp_cli._service_up("shared", self.roots), 3)
            execute.assert_not_called()
            self.assertFalse((Path(self.temp.name) / "leases/shared.json").exists())
            self.assertIn("ownership inspection failed", error.getvalue())

    def test_compose_snapshot_accepts_established_project_with_matching_source_identity(self):
        snapshot, _ = self._mixed_compose_snapshot()
        self.assertEqual([row["service"] for row in snapshot], ["api", "postgres"])
        postgres = next(row for row in snapshot if row["service"] == "postgres")
        self.assertEqual(postgres["config_identity"], "recognized-legacy-postgres")

    def _mixed_compose_snapshot(self, *, wrong_workdir=None, wrong_volume=False,
                                wrong_port=False, unknown_config=False, allow_legacy=True,
                                api_health=None, postgres_health="healthy",
                                wrong_project=False, matching_hash=True):
        root = self.roots["server"]
        compose = root / "docker-compose.local.yml"
        compose.write_text("services:\n  postgres:\n    image: postgres:16\n")
        legacy = root / "docker-compose.yml"
        legacy.write_text("services:\n  postgres:\n    image: postgres:16\n")
        rows = [{"ID": "api-container", "Service": "api"},
                {"ID": "postgres-container", "Service": "postgres"}]
        replies = [Mock(returncode=0, stdout=json.dumps(rows))]
        for service, cid, config in (("api", "api-container-full", compose),
                                     ("postgres", "postgres-container-full", legacy)):
            source = str(config if not unknown_config or service != "postgres" else root / "mystery.yml")
            workdir = wrong_workdir or str(root)
            port = "54330" if wrong_port and service == "postgres" else ("54329" if service == "postgres" else "3000")
            container_port = "5432/tcp" if service == "postgres" else "3000/tcp"
            mounts = ([{"Type": "volume", "Name": "wrong-volume" if wrong_volume else
                        "beerpassport-local_beerpassport-postgres-data",
                        "Destination": "/var/lib/postgresql/data"}] if service == "postgres" else [])
            host = {container_port: [{"HostIp": "127.0.0.1", "HostPort": port}]}
            labels = {"com.docker.compose.project": "foreign-project" if wrong_project else "beerpassport-local",
                      "com.docker.compose.service": service,
                      "com.docker.compose.config-hash": "a" * 64,
                      "com.docker.compose.project.working_dir": workdir,
                      "com.docker.compose.project.config_files": source}
            # Shape follows docker inspect's .State object. The API fixture
            # intentionally has no Health key, matching the observed container.
            state = {"Status": "running", "Running": True, "Paused": False,
                     "Restarting": False, "OOMKilled": False, "Dead": False,
                     "Pid": 1234, "ExitCode": 0, "Error": "",
                     "StartedAt": "2026-01-01T00:00:00Z",
                     "FinishedAt": "0001-01-01T00:00:00Z"}
            health = postgres_health if service == "postgres" else api_health
            if health is not None:
                state["Health"] = {"Status": health}
            fields = [cid, json.dumps(labels), json.dumps(host), json.dumps(mounts),
                      json.dumps(host), json.dumps(state)]
            replies.append(Mock(returncode=0, stdout="\n".join(fields)))
            if service == "postgres":
                replies.append(Mock(returncode=0, stdout="postgres " + ("a" if matching_hash else "b") * 64))
        with patch.object(bp_cli.subprocess, "run", side_effect=replies):
            diagnostics = []
            result = bp_cli._compose_snapshot(root, compose, "beerpassport-local",
                                              allow_legacy_postgres=allow_legacy,
                                              diagnostics=diagnostics)
        return result, diagnostics

    def test_mixed_legacy_postgres_and_current_api_are_borrowed_compatible(self):
        snapshot, diagnostics = self._mixed_compose_snapshot()
        self.assertTrue(bp_cli._compose_healthy(snapshot))
        self.assertEqual(diagnostics, [])
        self.assertEqual(next(row for row in snapshot if row["service"] == "api")["health"], "none")

    def test_compose_health_states_are_handled_without_optional_template_access(self):
        for api_health in ("healthy", "unhealthy", "starting", None):
            with self.subTest(api_health=api_health):
                snapshot, diagnostics = self._mixed_compose_snapshot(api_health=api_health)
                self.assertEqual(diagnostics, [])
                self.assertEqual(bp_cli._compose_healthy(snapshot), api_health in ("healthy", None))
        for postgres_health in ("healthy", "unhealthy", "starting", None):
            with self.subTest(postgres_health=postgres_health):
                snapshot, diagnostics = self._mixed_compose_snapshot(postgres_health=postgres_health)
                self.assertEqual(diagnostics, [])
                self.assertEqual(bp_cli._compose_healthy(snapshot), postgres_health == "healthy")

    def test_mixed_legacy_stack_is_reused_without_claiming_ownership(self):
        snapshot, _ = self._mixed_compose_snapshot()
        with patch.object(bp_cli, "RUNS", Path(self.temp.name) / "leases"), \
                patch.object(bp_cli, "LOCKS", Path(self.temp.name) / "locks"), \
                patch.object(bp_cli, "_port_state", return_value="busy"), \
                patch.object(bp_cli, "probe", return_value=("ok", "origin")), \
                patch.object(bp_cli, "is_expected_origin", return_value=True), \
                patch.object(bp_cli, "_identity", return_value={"root": str(self.roots["server"])}), \
                patch.object(bp_cli, "_compose_snapshot", return_value=snapshot), \
                patch.object(bp_cli, "_api_healthy", return_value=True), \
                patch.object(bp_cli, "execute") as execute, contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(bp_cli._service_up("shared", self.roots), 0)
            execute.assert_not_called()
            self.assertFalse((Path(self.temp.name) / "leases/shared.json").exists())

    def test_legacy_postgres_is_not_accepted_for_owned_shutdown_identity(self):
        snapshot, diagnostics = self._mixed_compose_snapshot(allow_legacy=False)
        self.assertIsNone(snapshot)
        self.assertIn("legacy PostgreSQL Compose file", diagnostics[0])

    def test_legacy_postgres_rejects_different_effective_configuration(self):
        snapshot, diagnostics = self._mixed_compose_snapshot(matching_hash=False)
        self.assertIsNone(snapshot)
        self.assertIn("configuration hash", diagnostics[0])

    def test_legacy_service_requires_matching_checkout(self):
        snapshot, diagnostics = self._mixed_compose_snapshot(wrong_workdir="/other/checkout")
        self.assertIsNone(snapshot)
        self.assertIn("working directory", diagnostics[0])

    def test_legacy_service_requires_expected_volume(self):
        snapshot, diagnostics = self._mixed_compose_snapshot(wrong_volume=True)
        self.assertIsNone(snapshot)
        self.assertIn("persistent volume", diagnostics[0])

    def test_legacy_service_requires_expected_port(self):
        snapshot, diagnostics = self._mixed_compose_snapshot(wrong_port=True)
        self.assertIsNone(snapshot)
        self.assertIn("published port", diagnostics[0])

    def test_legacy_service_rejects_unknown_compose_identity(self):
        snapshot, diagnostics = self._mixed_compose_snapshot(unknown_config=True)
        self.assertIsNone(snapshot)
        self.assertIn("config-file identity", diagnostics[0])

    def test_structured_inspection_rejects_wrong_compose_project(self):
        snapshot, diagnostics = self._mixed_compose_snapshot(wrong_project=True)
        self.assertIsNone(snapshot)
        self.assertIn("project label", diagnostics[0])

    def test_compose_snapshot_rejects_expected_project_from_other_checkout(self):
        compose = self.roots["server"] / "docker-compose.local.yml"
        compose.touch()
        labels = f"full-id|beerpassport-local|postgres|/other/checkout|{compose}|true"
        with patch.object(bp_cli.subprocess, "run", side_effect=[
                Mock(returncode=0, stdout='{"ID":"short-id","Service":"postgres"}'),
                Mock(returncode=0, stdout=labels)]) as run:
            self.assertIsNone(bp_cli._compose_snapshot(self.roots["server"], compose, "beerpassport-local"))
        self.assertEqual(run.call_count, 2)

    def test_compose_snapshot_rejects_foreign_project_label(self):
        compose = self.roots["server"] / "docker-compose.local.yml"
        compose.touch()
        labels = f"full-id|someone-elses-project|postgres|{self.roots['server']}|{compose}|true"
        with patch.object(bp_cli.subprocess, "run", side_effect=[
                Mock(returncode=0, stdout='{"ID":"short-id","Service":"postgres"}'),
                Mock(returncode=0, stdout=labels)]):
            self.assertIsNone(bp_cli._compose_snapshot(self.roots["server"], compose, "beerpassport-local"))

    def test_compose_snapshot_rejects_expected_project_with_wrong_config_file(self):
        compose = self.roots["server"] / "docker-compose.local.yml"
        compose.touch()
        labels = f"full-id|beerpassport-local|postgres|{self.roots['server']}|/other/compose.yml|true"
        with patch.object(bp_cli.subprocess, "run", side_effect=[
                Mock(returncode=0, stdout='{"ID":"short-id","Service":"postgres"}'),
                Mock(returncode=0, stdout=labels)]):
            self.assertIsNone(bp_cli._compose_snapshot(self.roots["server"], compose, "beerpassport-local"))

    def test_compose_snapshot_fails_closed_when_inspect_is_unavailable(self):
        compose = self.roots["server"] / "docker-compose.local.yml"
        with patch.object(bp_cli.subprocess, "run", side_effect=[
                Mock(returncode=0, stdout='{"ID":"short-id","Service":"postgres"}'),
                Mock(returncode=1, stdout="")]):
            self.assertIsNone(bp_cli._compose_snapshot(self.roots["server"], compose, "beerpassport-local"))

    def test_wrong_checkout_is_rejected_before_startup(self):
        compose = self.roots["server"] / "docker-compose.local.yml"
        compose.touch()
        with patch.object(bp_cli, "probe", return_value=("ok", "wrong-origin")), \
                patch.object(bp_cli, "is_expected_origin", return_value=False), \
                patch.object(bp_cli, "execute") as execute, contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(bp_cli._service_up("shared", self.roots), 2)
            execute.assert_not_called()

    def test_competing_startup_lock_is_rejected(self):
        locks = Path(self.temp.name) / "locks"
        with patch.object(bp_cli, "LOCKS", locks):
            with bp_cli._component_lock("mobile"):
                with self.assertRaisesRegex(RuntimeError, "another bp command"):
                    with bp_cli._component_lock("mobile"):
                        pass

    def test_interrupted_shared_startup_does_not_claim_unknown_containers(self):
        compose = self.roots["server"] / "docker-compose.local.yml"
        compose.touch()
        with patch.object(bp_cli, "RUNS", Path(self.temp.name) / "leases"), \
                patch.object(bp_cli, "LOCKS", Path(self.temp.name) / "locks"), \
                patch.object(bp_cli, "_port_state", return_value="free"), \
                patch.object(bp_cli, "probe", return_value=("ok", "origin")), \
                patch.object(bp_cli, "is_expected_origin", return_value=True), \
                patch.object(bp_cli, "_identity", return_value={"root": str(self.roots["server"])}), \
                patch.object(bp_cli, "_compose_snapshot", return_value=[]), \
                patch.object(bp_cli, "_wait_compose_ready", return_value=None), \
                patch.object(bp_cli, "execute", return_value=0), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(bp_cli._service_up("shared", self.roots), 3)
            self.assertFalse((Path(self.temp.name) / "leases/shared.json").exists())

    def test_stale_shared_lease_with_no_containers_recovers(self):
        compose = self.roots["server"] / "docker-compose.local.yml"
        compose.touch()
        run_dir = Path(self.temp.name) / "leases"
        run_dir.mkdir()
        identity = {"root": str(self.roots["server"]), "revision": "r", "device": 1, "inode": 2}
        (run_dir / "shared.json").write_text(json.dumps({"created": True, "identity": {
            **identity, "containers": ["gone"]}}))
        ready = [{"id": "p1", "service": "postgres", "running": True, "health": "healthy"},
                 {"id": "a1", "service": "api", "running": True, "health": "none"}]
        with patch.object(bp_cli, "RUNS", run_dir), patch.object(bp_cli, "LOCKS", Path(self.temp.name) / "locks"), \
                patch.object(bp_cli, "_port_state", return_value="free"), \
                patch.object(bp_cli, "probe", return_value=("ok", "origin")), \
                patch.object(bp_cli, "is_expected_origin", return_value=True), \
                patch.object(bp_cli, "_identity", return_value=identity), \
                patch.object(bp_cli, "_compose_snapshot", return_value=[]), \
                patch.object(bp_cli, "_wait_compose_ready", return_value=ready), \
                patch.object(bp_cli, "execute", return_value=0) as execute:
            self.assertEqual(bp_cli._service_up("shared", self.roots), 0)
            execute.assert_called_once()
            lease = json.loads((run_dir / "shared.json").read_text())
            self.assertEqual(lease["identity"]["containers"], ["p1", "a1"])

    def test_active_mobile_manager_lock_prevents_duplicate_session(self):
        run_dir = Path(self.temp.name) / "leases"
        run_dir.mkdir()
        identity = {"root": str(self.roots["mobile"]), "revision": "r1", "device": 1,
                    "inode": 2, "mode": "normal"}
        (run_dir / "mobile.json").write_text(json.dumps({"run_id": "interrupted", "created": True,
                                                          "identity": identity,
                                                          "manager_pid": os.getpid()}))
        with patch.object(bp_cli, "RUNS", run_dir), \
                patch.object(bp_cli, "LOCKS", Path(self.temp.name) / "locks"), \
                patch.object(bp_cli, "probe", return_value=("ok", "origin")), \
                patch.object(bp_cli, "is_expected_origin", return_value=True), \
                patch.object(bp_cli, "_identity", return_value=identity), \
                patch.object(bp_cli, "_open_component_guard", return_value=None), \
                patch.object(bp_cli, "_guard_owner", return_value={"run_id": "interrupted", "manager_pid": os.getpid()}), \
                patch.object(bp_cli, "_pid_exists", return_value=True), \
                patch.object(bp_cli, "execute") as execute, contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(bp_cli._service_up("mobile", self.roots), 0)
            execute.assert_not_called()

    def test_active_mobile_session_with_incompatible_auth_mode_is_preserved(self):
        run_dir = Path(self.temp.name) / "leases"
        run_dir.mkdir()
        recorded = {"root": str(self.roots["mobile"]), "revision": "r1", "device": 1,
                    "inode": 2, "mode": "synthetic"}
        requested = {**recorded, "mode": "normal"}
        (run_dir / "mobile.json").write_text(json.dumps({"run_id": "synthetic-run", "created": True,
                                                          "identity": recorded,
                                                          "manager_pid": os.getpid()}))
        with patch.object(bp_cli, "RUNS", run_dir), \
                patch.object(bp_cli, "LOCKS", Path(self.temp.name) / "locks"), \
                patch.object(bp_cli, "probe", return_value=("ok", "origin")), \
                patch.object(bp_cli, "is_expected_origin", return_value=True), \
                patch.object(bp_cli, "_identity", return_value=requested), \
                patch.object(bp_cli, "_open_component_guard", return_value=None), \
                patch.object(bp_cli, "_guard_owner", return_value={"run_id": "synthetic-run", "manager_pid": os.getpid()}), \
                patch.object(bp_cli, "_pid_exists", return_value=True), \
                patch.object(bp_cli, "execute") as execute, contextlib.redirect_stderr(io.StringIO()) as error:
            self.assertEqual(bp_cli._service_up("mobile", self.roots, mode="normal"), 3)
            execute.assert_not_called()
            self.assertIn("different checkout, revision or mode", error.getvalue())
            self.assertTrue((run_dir / "mobile.json").exists())

    def test_active_mobile_session_rejects_checkout_or_revision_mismatch(self):
        for changed_key in ("root", "revision"):
            with self.subTest(changed_key=changed_key):
                run_dir = Path(self.temp.name) / changed_key
                run_dir.mkdir()
                recorded = {"root": str(self.roots["mobile"]), "revision": "r1", "device": 1,
                            "inode": 2, "mode": "normal"}
                requested = {**recorded, changed_key: "/different" if changed_key == "root" else "r2"}
                (run_dir / "mobile.json").write_text(json.dumps({"run_id": "live-run", "created": True,
                                                                  "identity": recorded,
                                                                  "manager_pid": os.getpid()}))
                with patch.object(bp_cli, "RUNS", run_dir), \
                        patch.object(bp_cli, "LOCKS", Path(self.temp.name) / f"locks-{changed_key}"), \
                        patch.object(bp_cli, "probe", return_value=("ok", "origin")), \
                        patch.object(bp_cli, "is_expected_origin", return_value=True), \
                        patch.object(bp_cli, "_identity", return_value=requested), \
                        patch.object(bp_cli, "_open_component_guard", return_value=None), \
                        patch.object(bp_cli, "_guard_owner", return_value={"run_id": "live-run", "manager_pid": os.getpid()}), \
                        patch.object(bp_cli, "_pid_exists", return_value=True), \
                        patch.object(bp_cli, "execute") as execute, contextlib.redirect_stderr(io.StringIO()):
                    self.assertEqual(bp_cli._service_up("mobile", self.roots), 3)
                    execute.assert_not_called()
                    self.assertTrue((run_dir / "mobile.json").exists())

    def test_interrupted_startup_lock_without_lease_is_preserved(self):
        with patch.object(bp_cli, "LOCKS", Path(self.temp.name) / "locks"), \
                patch.object(bp_cli, "RUNS", Path(self.temp.name) / "leases"), \
                patch.object(bp_cli, "probe", return_value=("ok", "origin")), \
                patch.object(bp_cli, "is_expected_origin", return_value=True), \
                patch.object(bp_cli, "_identity", return_value={"root": str(self.roots["mobile"])}), \
                patch.object(bp_cli, "_open_component_guard", return_value=None), \
                patch.object(bp_cli.subprocess, "Popen") as popen, contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(bp_cli._service_up("mobile", self.roots), 3)
            popen.assert_not_called()

    def test_shutdown_rechecks_identity_before_stop(self):
        run_dir = Path(self.temp.name) / "leases"
        run_dir.mkdir()
        with patch.object(bp_cli, "RUNS", run_dir):
            bp_cli._write_lease("shared", {"run_id": "x", "created": True,
                "identity": {"root": str(self.roots["server"]), "revision": "old",
                              "device": 1, "inode": 1, "compose_project": "beerpassport-local"}})
            with patch.object(bp_cli, "_identity", return_value={"root": str(self.roots["server"]),
                    "revision": "new", "device": 1, "inode": 1}), \
                    patch.object(bp_cli, "LOCKS", Path(self.temp.name) / "locks"), \
                    patch.object(bp_cli, "execute") as execute, contextlib.redirect_stderr(io.StringIO()):
                self.assertEqual(bp_cli._service_down_owned("shared", self.roots), 3)
                execute.assert_not_called()
            self.assertTrue((run_dir / "shared.json").exists())

    def test_stale_manager_record_is_preserved_for_manual_reconciliation(self):
        run_dir = Path(self.temp.name) / "leases"
        run_dir.mkdir()
        identity = {"root": str(self.roots["mobile"]), "revision": "r", "device": 1, "inode": 2}
        (run_dir / "mobile.json").write_text(json.dumps({"created": True, "identity": identity,
            "pid": 12345, "manager_pid": 12345}))
        with patch.object(bp_cli, "RUNS", run_dir), patch.object(bp_cli, "LOCKS", Path(self.temp.name) / "locks"), \
                patch.object(bp_cli, "_identity", return_value=identity), \
                patch.object(bp_cli, "_open_component_guard", return_value=91), \
                patch.object(bp_cli.os, "close"), patch.object(bp_cli.os, "kill") as kill:
            self.assertEqual(bp_cli._service_down_owned("mobile", self.roots), 3)
            kill.assert_not_called()
            self.assertTrue((run_dir / "mobile.json").exists())

    def test_reused_pid_is_preserved_without_signal(self):
        run_dir = Path(self.temp.name) / "leases"
        run_dir.mkdir()
        identity = {"root": str(self.roots["mobile"]), "revision": "r", "device": 1, "inode": 2}
        (run_dir / "mobile.json").write_text(json.dumps({"created": True, "identity": identity,
            "pid": 12345, "manager_pid": 12345}))
        with patch.object(bp_cli, "RUNS", run_dir), patch.object(bp_cli, "LOCKS", Path(self.temp.name) / "locks"), \
                patch.object(bp_cli, "_identity", return_value=identity), \
                patch.object(bp_cli, "_open_component_guard", return_value=91), \
                patch.object(bp_cli.os, "close"), patch.object(bp_cli.os, "kill") as kill:
            self.assertEqual(bp_cli._service_down_owned("mobile", self.roots), 3)
            kill.assert_not_called()
            self.assertTrue((run_dir / "mobile.json").exists())

    def test_missing_socket_fails_closed_without_pid_signal(self):
        run_dir = Path(self.temp.name) / "leases"
        run_dir.mkdir()
        identity = {"root": str(self.roots["admin"]), "revision": "r", "device": 1, "inode": 2}
        (run_dir / "admin.json").write_text(json.dumps({"created": True, "run_id": "admin-run", "identity": identity,
            "manager_pid": 999, "session": "secret", "socket": str(run_dir / "missing")}))
        with patch.object(bp_cli, "RUNS", run_dir), patch.object(bp_cli, "LOCKS", Path(self.temp.name) / "locks"), \
                patch.object(bp_cli, "_identity", return_value=identity), \
                patch.object(bp_cli, "_open_component_guard", return_value=None), \
                patch.object(bp_cli, "_guard_owner", return_value={"manager_pid": 999, "run_id": "admin-run"}), \
                patch.object(bp_cli.os, "kill") as kill, contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(bp_cli._service_down_owned("admin", self.roots), 3)
            kill.assert_not_called()
            self.assertTrue((run_dir / "admin.json").exists())

    def test_unresponsive_socket_does_not_hold_lifecycle_lock(self):
        run_dir = Path(self.temp.name) / "leases"
        run_dir.mkdir()
        lock_dir = Path(self.temp.name) / "locks"
        identity = {"root": str(self.roots["admin"]), "revision": "r", "device": 1, "inode": 2}
        lease = {"created": True, "run_id": "run", "identity": identity,
                 "manager_pid": 999, "session": "secret", "socket": "/tmp/nonresponsive"}
        (run_dir / "admin.json").write_text(json.dumps(lease))
        client = Mock()
        client.__enter__ = Mock(return_value=client)
        client.__exit__ = Mock(return_value=False)
        def connect(_path):
            with bp_cli._component_lock("admin"):
                raise bp_cli.socket.timeout("unresponsive")
        client.connect.side_effect = connect
        with patch.object(bp_cli, "RUNS", run_dir), patch.object(bp_cli, "LOCKS", lock_dir), \
                patch.object(bp_cli, "_identity", return_value=identity), \
                patch.object(bp_cli, "_open_component_guard", return_value=None), \
                patch.object(bp_cli, "_guard_owner", return_value={"manager_pid": 999, "run_id": "run"}), \
                patch.object(bp_cli.socket, "socket", return_value=client), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(bp_cli._service_down_owned("admin", self.roots), 3)
        self.assertTrue((run_dir / "admin.json").exists())

    def test_invalid_lease_fails_closed(self):
        with patch.object(bp_cli, "RUNS", Path(self.temp.name) / "leases"), \
                patch.object(bp_cli, "LOCKS", Path(self.temp.name) / "locks"), \
                patch.object(bp_cli, "_read_lease", return_value={"_invalid": True}), \
                contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(bp_cli._service_down_owned("mobile", self.roots), 3)

    def test_real_socket_authentication_revision_change_and_sentinel(self):
        run_dir = Path(self.temp.name) / "leases"
        lock_dir = Path(self.temp.name) / "locks"
        script = """
import sys, time
from pathlib import Path
sys.path.insert(0, sys.argv[1])
import bp_cli as b
b.RUNS, b.LOCKS = Path(sys.argv[2]), Path(sys.argv[3])
root = Path(sys.argv[4])
b.probe = lambda *a: ('ok', 'origin')
b.is_expected_origin = lambda *a: True
b._identity = lambda *a: {'root': str(root), 'revision': 'old', 'device': 1, 'inode': 2}
b.subprocess.Popen = lambda *a, **kw: original([sys.executable, '-c', 'import time; time.sleep(60)'], **kw)
original = __import__('subprocess').Popen
sys.exit(b._service_up('mobile', {'mobile': root, 'server': root}))
"""
        # Save Popen before patching the shared subprocess module in the child.
        script = script.replace("b.subprocess.Popen = lambda", "original = b.subprocess.Popen\nb.subprocess.Popen = lambda").replace("original = __import__('subprocess').Popen\n", "")
        manager = subprocess.Popen([sys.executable, "-c", script, str(Path(bp_cli.__file__).parent),
                                    str(run_dir), str(lock_dir), str(self.roots["mobile"])],
                                   stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        sentinel = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(60)"])
        self.addCleanup(lambda: sentinel.poll() is None and sentinel.kill())
        self.addCleanup(lambda: manager.poll() is None and manager.kill())
        try:
            deadline = time.monotonic() + 5
            lease = None
            while time.monotonic() < deadline:
                try:
                    lease = json.loads((run_dir / "mobile.json").read_text())
                    if lease.get("socket"):
                        break
                except (OSError, ValueError):
                    pass
                if manager.poll() is not None:
                    self.fail(manager.stderr.read().decode())
                time.sleep(.02)
            self.assertTrue(lease and lease.get("socket"))
            with bp_cli.socket.socket(bp_cli.socket.AF_UNIX, bp_cli.socket.SOCK_STREAM) as client:
                client.settimeout(2)
                client.connect(lease["socket"])
                client.sendall(json.dumps({"run_id": lease["run_id"], "session": "wrong"}).encode())
                self.assertEqual(client.recv(32), b"denied\n")
            self.assertIsNone(manager.poll())
            changed = {**lease["identity"], "revision": "new"}
            with patch.object(bp_cli, "RUNS", run_dir), patch.object(bp_cli, "LOCKS", lock_dir), \
                    patch.object(bp_cli, "_identity", return_value=changed):
                self.assertEqual(bp_cli._service_down_owned("mobile", self.roots), 0)
            manager.wait(timeout=5)
            self.assertIsNone(sentinel.poll())
            self.assertFalse((run_dir / "mobile.json").exists())
        finally:
            if manager.poll() is None:
                manager.kill()
            manager.wait(timeout=5)
            if sentinel.poll() is None:
                sentinel.kill()
            sentinel.wait(timeout=5)
            manager.stderr.close()

    def test_foreign_compose_ids_are_never_stopped(self):
        run_dir = Path(self.temp.name) / "leases"
        run_dir.mkdir()
        identity = {"root": str(self.roots["server"]), "revision": "r", "device": 1, "inode": 2,
                    "compose_project": "bp-one", "containers": ["expected-postgres", "expected-api"]}
        (run_dir / "shared.json").write_text(json.dumps({"created": True, "identity": identity}))
        with patch.object(bp_cli, "RUNS", run_dir), patch.object(bp_cli, "LOCKS", Path(self.temp.name) / "locks"), \
                patch.object(bp_cli, "_identity", return_value=identity), \
                patch.object(bp_cli, "_compose_snapshot", return_value=[{"id": "foreign", "service": "postgres", "running": True}]), \
                patch.object(bp_cli, "_read_lease", side_effect=lambda c: json.loads((run_dir / "shared.json").read_text()) if c == "shared" else None), \
                patch.object(bp_cli, "execute") as execute, contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(bp_cli._service_down_owned("shared", self.roots), 3)
            execute.assert_not_called()

    def test_owned_compose_stops_only_recorded_container_ids(self):
        run_dir = Path(self.temp.name) / "leases"
        run_dir.mkdir()
        identity = {"root": str(self.roots["server"]), "revision": "r", "device": 1, "inode": 2,
                    "compose_project": "bp-one", "containers": ["full-postgres-id", "full-api-id"]}
        (run_dir / "shared.json").write_text(json.dumps({"created": True, "identity": identity}))
        snapshot = [{"id": "full-api-id", "service": "api", "running": True},
                    {"id": "full-postgres-id", "service": "postgres", "running": True}]
        stopped = [{"id": "full-api-id", "service": "api", "running": False},
                   {"id": "full-postgres-id", "service": "postgres", "running": False}]
        with patch.object(bp_cli, "RUNS", run_dir), patch.object(bp_cli, "LOCKS", Path(self.temp.name) / "locks"), \
                patch.object(bp_cli, "_identity", return_value=identity), \
                patch.object(bp_cli, "_compose_snapshot", side_effect=[snapshot, stopped]), \
                patch.object(bp_cli, "_read_lease", side_effect=lambda c: json.loads((run_dir / "shared.json").read_text()) if c == "shared" else None), \
                patch.object(bp_cli, "_stop_compose_ids", return_value=0) as execute:
            self.assertEqual(bp_cli._service_down_owned("shared", self.roots), 0)
            self.assertEqual(execute.call_args.args[1], ["full-api-id", "full-postgres-id"])
            self.assertEqual(json.loads((run_dir / "shared.json").read_text())["state"], "stopped")

    def test_stale_service_guard_is_reacquirable(self):
        locks = Path(self.temp.name) / "locks"
        with patch.object(bp_cli, "LOCKS", locks):
            fd = bp_cli._open_component_guard("admin")
            self.assertIsNotNone(fd)
            os.close(fd)
            with bp_cli._component_lock("admin"):
                self.assertTrue((locks / "lifecycle.lock").exists())

    def test_shared_stopping_reservation_blocks_borrower_admission(self):
        run_dir = Path(self.temp.name) / "leases"
        run_dir.mkdir()
        lease = {"created": True, "run_id": "shared-run", "state": "stopping",
                 "identity": {"root": str(self.roots["server"]), "revision": "r",
                              "device": 1, "inode": 2, "compose_project": "bp-it"}}
        (run_dir / "shared.json").write_text(json.dumps(lease))
        with patch.object(bp_cli, "RUNS", run_dir), patch.object(bp_cli, "LOCKS", Path(self.temp.name) / "locks"), \
                patch.object(bp_cli, "probe", return_value=("ok", "origin")), \
                patch.object(bp_cli, "is_expected_origin", return_value=True), \
                patch.object(bp_cli, "_identity", return_value={"root": str(self.roots["mobile"]), "revision": "r", "device": 1, "inode": 2}), \
                patch.object(bp_cli, "_open_component_guard") as guard, contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(bp_cli._service_up("mobile", self.roots), 3)
            guard.assert_not_called()

    def test_sigkill_manager_preserves_orphan_lease_and_launcher(self):
        run_dir = Path(self.temp.name) / "leases"
        lock_dir = Path(self.temp.name) / "locks"
        script = """import sys,time,subprocess
from pathlib import Path
sys.path.insert(0,sys.argv[1]); import bp_cli as b
b.RUNS,b.LOCKS=Path(sys.argv[2]),Path(sys.argv[3]); root=Path(sys.argv[4])
b.probe=lambda *a:('ok','origin'); b.is_expected_origin=lambda *a:True
b._identity=lambda *a:{'root':str(root),'revision':'r','device':1,'inode':2}
real=subprocess.Popen
b.subprocess.Popen=lambda *a,**k:real([sys.executable,'-c',"from pathlib import Path; import os,sys,time; Path(sys.argv[1]).write_text(str(os.getpid())); time.sleep(60)", str(Path(sys.argv[2])/'launcher.pid')],**k)
sys.exit(b._service_up('mobile',{'mobile':root,'server':root}))
"""
        manager = subprocess.Popen([sys.executable, "-c", script, str(Path(bp_cli.__file__).parent),
                                    str(run_dir), str(lock_dir), str(self.roots["mobile"])],
                                   stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        self.addCleanup(lambda: manager.poll() is None and manager.kill())
        deadline = time.monotonic() + 5
        lease = None
        while time.monotonic() < deadline:
            try: lease = json.loads((run_dir / "mobile.json").read_text())
            except (OSError, ValueError): pass
            if lease and lease.get("socket"): break
            time.sleep(.02)
        self.assertTrue(lease and lease.get("socket"))
        child_pid_file = run_dir / "launcher.pid"
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline and not child_pid_file.exists():
            time.sleep(.02)
        self.assertTrue(child_pid_file.exists())
        child_pid = int(child_pid_file.read_text())
        manager.kill(); manager.wait(timeout=5)
        # The child is intentionally a separate session; verify the survivor via
        # the manager's live guard owner record before testing stale ownership.
        owner = json.loads((lock_dir / "mobile.service.lock").read_text())
        self.assertEqual(owner["manager_pid"], manager.pid)
        os.kill(child_pid, 0)
        time.sleep(.1)
        self.assertTrue((run_dir / "mobile.json").exists())
        with patch.object(bp_cli, "RUNS", run_dir), patch.object(bp_cli, "LOCKS", lock_dir), \
                patch.object(bp_cli, "_identity", return_value=lease["identity"]), contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(bp_cli._service_down_owned("mobile", self.roots), 3)
        self.assertTrue((run_dir / "mobile.json").exists())
        os.kill(child_pid, bp_cli.signal.SIGTERM)
        # Recovered metadata must never be used to signal a process.

    def test_hangup_stops_owned_launcher_and_releases_lease(self):
        run_dir = Path(self.temp.name) / "leases"
        lock_dir = Path(self.temp.name) / "locks"
        script = """import sys,time,subprocess
from pathlib import Path
sys.path.insert(0,sys.argv[1]); import bp_cli as b
b.RUNS,b.LOCKS=Path(sys.argv[2]),Path(sys.argv[3]); root=Path(sys.argv[4])
b.probe=lambda *a:('ok','origin'); b.is_expected_origin=lambda *a:True
b._identity=lambda *a:{'root':str(root),'revision':'r','device':1,'inode':2}
real=subprocess.Popen
b.subprocess.Popen=lambda *a,**k:real([sys.executable,'-c',"from pathlib import Path; import os,sys,time; Path(sys.argv[1]).write_text(str(os.getpid())); time.sleep(60)", str(Path(sys.argv[2])/'launcher.pid')],**k)
sys.exit(b._service_up('mobile',{'mobile':root,'server':root}))
"""
        manager = subprocess.Popen([sys.executable, "-c", script, str(Path(bp_cli.__file__).parent),
                                    str(run_dir), str(lock_dir), str(self.roots["mobile"])],
                                   stdout=subprocess.DEVNULL, stderr=subprocess.PIPE)
        self.addCleanup(lambda: manager.poll() is None and manager.kill())
        deadline = time.monotonic() + 5
        lease = None
        while time.monotonic() < deadline:
            try: lease = json.loads((run_dir / "mobile.json").read_text())
            except (OSError, ValueError): pass
            if lease and lease.get("socket"): break
            time.sleep(.02)
        self.assertTrue(lease and lease.get("socket"))
        child_pid_file = run_dir / "launcher.pid"
        deadline = time.monotonic() + 5
        while time.monotonic() < deadline and not child_pid_file.exists():
            time.sleep(.02)
        self.assertTrue(child_pid_file.exists())
        child_pid = int(child_pid_file.read_text())
        import signal
        time.sleep(.15)
        manager.send_signal(signal.SIGHUP)
        self.assertEqual(manager.wait(timeout=8), 0)
        self.assertFalse((run_dir / "mobile.json").exists())
        with self.assertRaises(ProcessLookupError):
            os.kill(child_pid, 0)

    def test_shared_stopping_reservation_rejects_up_and_competing_down(self):
        run_dir = Path(self.temp.name) / "leases"
        run_dir.mkdir()
        root = self.roots["server"]
        (root / "docker-compose.local.yml").touch()
        identity = {"root": str(root), "revision": "r", "device": 1, "inode": 2,
                    "mode": "normal", "compose_project": "bp-it", "containers": ["p1", "a1"]}
        lease = {"run_id": "shared-run", "created": True, "state": "running", "identity": identity}
        (run_dir / "shared.json").write_text(json.dumps(lease))
        entered, release = threading.Event(), threading.Event()
        calls = []
        running = [{"id": "p1", "service": "postgres", "running": True},
                   {"id": "a1", "service": "api", "running": True}]
        stopped = [{"id": "p1", "service": "postgres", "running": False},
                   {"id": "a1", "service": "api", "running": False}]
        def stop(_root, ids):
            calls.append(("stop", list(ids)))
            entered.set()
            self.assertTrue(release.wait(5))
            return 0
        with patch.object(bp_cli, "RUNS", run_dir), patch.object(bp_cli, "LOCKS", Path(self.temp.name) / "locks"), \
                patch.object(bp_cli, "_identity", return_value=identity), \
                patch.object(bp_cli, "_owned_compose_snapshot", side_effect=[running, stopped]), \
                patch.object(bp_cli, "_stop_compose_ids", side_effect=stop), \
                patch.object(bp_cli, "_compose_snapshot", side_effect=lambda *a, **k: calls.append(("compose-snapshot",)) or running), \
                patch.object(bp_cli, "probe", return_value=("ok", "origin")), \
                patch.object(bp_cli, "is_expected_origin", return_value=True), \
                patch.object(bp_cli, "execute", side_effect=lambda *a: calls.append(("execute",)) or 0):
            first = threading.Thread(target=lambda: bp_cli._service_down_owned("shared", self.roots))
            first.start()
            self.assertTrue(entered.wait(5))
            stopping = json.loads((run_dir / "shared.json").read_text())
            self.assertEqual(stopping["state"], "stopping")
            self.assertEqual(bp_cli._service_up("shared", self.roots), 3)
            self.assertEqual(bp_cli._service_down_owned("shared", self.roots), 3)
            self.assertEqual(json.loads((run_dir / "shared.json").read_text()), stopping)
            self.assertEqual(calls, [("stop", ["p1", "a1"])])
            release.set()
            first.join(5)
            self.assertFalse(first.is_alive())
        self.assertEqual(json.loads((run_dir / "shared.json").read_text())["state"], "stopped")


if __name__ == "__main__":
    unittest.main()
