import os
from pathlib import Path
import signal
import shutil
import subprocess
import tempfile
import time
import unittest


LAUNCHER = Path(__file__).resolve().parents[1] / "run_python_ec2.sh"
TOPIC = "arn:aws:sns:us-west-2:123456789012:topic"


class LauncherTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.log = self.root / "log"
        self.env = os.environ.copy()
        self.env.update(PATH=f"{self.root}:{os.environ['PATH']}", LOG=str(self.log))
        self.env.pop("AWS_REGION", None)
        self.env.pop("AWS_DEFAULT_REGION", None)
        self.script("curl", '''#!/bin/bash
case "$*" in
  *api/token*) [[ ${FAIL_TOKEN:-0} == 1 ]] && exit 1; printf token ;;
  *instance-id*) printf '%s' "${INSTANCE_ID-i-123}" ;;
  *placement/region*) [[ ${FAIL_REGION:-0} == 1 ]] && exit 1; printf us-east-1 ;;
esac
''')
        self.script("aws", '''#!/bin/bash
printf '%s\\n' "$*" >> "$LOG"
if [[ $1 == sns && ${FAIL_SNS:-0} == 1 ]] || [[ $1 == ec2 && ${FAIL_STOP:-0} == 1 ]]; then exit 1; fi
''')

    def script(self, name, content):
        path = self.root / name
        path.write_text(content)
        path.chmod(0o755)
        return str(path)

    def run_launcher(self, *args):
        return subprocess.run(["bash", str(LAUNCHER), *args], env=self.env,
                              text=True, capture_output=True, timeout=10)

    def calls(self):
        return self.log.read_text().splitlines() if self.log.exists() else []

    def test_notification_before_stop_without_arguments(self):
        result = self.run_launcher("--sns-topic-arn", TOPIC, "--", "printf", "%s", "private secret")
        self.assertEqual(result.returncode, 0, result.stderr)
        calls = self.calls()
        self.assertEqual(len(calls), 2)
        self.assertTrue(calls[0].startswith("sns publish --region us-west-2"))
        self.assertTrue(calls[1].startswith("ec2 stop-instances --region us-east-1"))
        self.assertNotIn("private secret", "\n".join(calls))
        self.assertEqual(result.stdout.splitlines()[0], "private secretStop requested for instance i-123 in us-east-1.")

    def test_failures_stop_by_default_and_preserve_status(self):
        self.env["FAIL_STOP"] = "1"
        result = self.run_launcher("--", "bash", "-c", "exit 42")
        self.assertEqual(result.returncode, 42)
        self.assertIn("stop request failed", result.stderr)
        self.assertEqual(len(self.calls()), 1)

    def test_opt_out_and_validation(self):
        hook = self.script("hook", '#!/bin/bash\nprintf "%s\\n" "$@" > "$LOG"\nexit 9\n')
        result = self.run_launcher("--no-stop-on-failure", "--validate", hook, "--", "printf", "hello world")
        self.assertEqual(result.returncode, 9)
        self.assertEqual(self.calls(), ["printf", "hello world"])

    def test_opt_out_notifies_failure_without_stopping(self):
        result = self.run_launcher("--no-stop-on-failure", "--sns-topic-arn", TOPIC,
                                   "--", "bash", "-c", "exit 7")
        self.assertEqual(result.returncode, 7)
        self.assertEqual(len(self.calls()), 1)
        self.assertIn("exit status 7", self.calls()[0])
        self.assertIn("left running", self.calls()[0])

    def test_validation_success_and_opt_out_still_stops_on_success(self):
        hook = self.script("hook", '#!/bin/bash\n[[ $1 == printf && $2 == "a b" ]]\n')
        result = self.run_launcher("--no-stop-on-failure", "--validate", hook, "--", "printf", "a b")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(result.stdout.startswith("a b"))
        self.assertEqual(len(self.calls()), 1)

    def test_setup_failure_stops_and_invalid_metadata_does_not(self):
        result = self.run_launcher("--conda-env", "missing", "--conda-sh", "/missing", "--", "true")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(len(self.calls()), 1)
        self.log.unlink()
        self.env["INSTANCE_ID"] = ""
        result = self.run_launcher("--", "true")
        self.assertEqual(result.returncode, 1)
        self.assertIn("instance ID", result.stderr)
        self.assertEqual(self.calls(), [])

    def test_bad_sns_region_still_attempts_stop(self):
        result = self.run_launcher("--sns-topic-arn", "bad-arn", "--", "true")
        self.assertEqual(result.returncode, 1)
        self.assertIn("SNS region", result.stderr)
        self.assertEqual(len(self.calls()), 1)
        self.assertTrue(self.calls()[0].startswith("ec2 stop-instances"))

    def test_sns_and_stop_failures_are_reported(self):
        self.env["FAIL_SNS"] = "1"
        result = self.run_launcher("--sns-topic-arn", TOPIC, "--", "true")
        self.assertEqual(result.returncode, 1)
        self.assertIn("SNS notification failed", result.stderr)
        self.assertEqual(len(self.calls()), 2)
        self.env.pop("FAIL_SNS")
        self.env["FAIL_STOP"] = "1"
        result = self.run_launcher("--", "true")
        self.assertEqual(result.returncode, 1)
        self.assertNotIn("Stop requested", result.stdout)

    def test_metadata_failure_and_region_fallback(self):
        self.env["FAIL_TOKEN"] = "1"
        result = self.run_launcher("--", "true")
        self.assertEqual(result.returncode, 1)
        self.assertEqual(self.calls(), [])
        self.env.pop("FAIL_TOKEN")
        self.env["FAIL_REGION"] = "1"
        self.env["AWS_REGION"] = "eu-west-1"
        result = self.run_launcher("--", "true")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("--region eu-west-1", self.calls()[0])

    def test_dry_run_and_bad_arguments_do_not_execute(self):
        result = self.run_launcher("--dry-run", "--validate", "/missing", "--", "missing", "secret")
        self.assertEqual(result.returncode, 0)
        self.assertNotIn("secret", result.stdout + result.stderr)
        self.assertEqual(self.calls(), [])
        self.assertEqual(self.run_launcher("--conda-env", "test", "--", "true").returncode, 2)
        self.assertEqual(self.run_launcher("--unknown").returncode, 2)
        self.assertEqual(self.calls(), [])

    def test_conda_activation_and_argument_boundaries(self):
        conda = self.script("conda.sh", 'conda() { export ACTIVATED="$2"; }\n')
        result = self.run_launcher("--conda-env", "example", "--conda-sh", conda,
                                   "--", "bash", "-c", 'printf "%s:%s" "$ACTIVATED" "$1"', "_", "a b")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertTrue(result.stdout.startswith("example:a b"))

    def test_adjacent_configuration_and_cli_overrides(self):
        launcher = self.root / "run_python_ec2.sh"
        shutil.copyfile(LAUNCHER, launcher)
        self.script("conda.sh", 'conda() { export ACTIVATED="$2"; }\n')
        (self.root / "run_python_ec2.conf").write_text(
            f"conda_env=configured\nconda_sh=conda.sh\nsns_topic_arn={TOPIC}\nstop_on_failure=false\n")
        result = subprocess.run(["bash", str(launcher), "--conda-env", "override", "--stop-on-failure",
                                 "--", "bash", "-c", 'printf "%s" "$ACTIVATED"; exit 7'],
                                env=self.env, text=True, capture_output=True, timeout=10)
        self.assertEqual(result.returncode, 7, result.stderr)
        self.assertTrue(result.stdout.startswith("override"))
        self.assertEqual(len(self.calls()), 2)

    def test_explicit_config_literal_values_and_failure_policy(self):
        config = self.root / "job.conf"
        config.write_text(f"sns_topic_arn={TOPIC}\nstop_on_failure=false\n")
        result = self.run_launcher("--config", str(config), "--", "bash", "-c", "exit 7")
        self.assertEqual(result.returncode, 7)
        self.assertEqual(len(self.calls()), 1)
        self.assertIn("left running", self.calls()[0])
        self.log.unlink()
        config.write_text(f"sns_topic_arn=$(touch {self.root}/injected)\n")
        result = self.run_launcher("--config", str(config), "--dry-run", "--", "true")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertFalse((self.root / "injected").exists())
        self.assertEqual(self.calls(), [])

    def test_invalid_configuration_prevents_execution(self):
        config = self.root / "job.conf"
        for content in ("unknown=value\n", "stop_on_failure=yes\n", "sns_region=x\nsns_region=y\n", "bad line\n"):
            with self.subTest(content=content):
                config.write_text(content)
                result = self.run_launcher("--config", str(config), "--", "true")
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertEqual(self.calls(), [])
        self.assertEqual(self.run_launcher("--config", str(self.root / "absent"), "--", "true").returncode, 2)
        self.assertEqual(self.run_launcher("--config", str(config), "--no-config", "--dry-run", "--", "true").returncode, 0)

    def test_term_forwards_to_child_and_stops_once(self):
        child = self.script("child", '#!/bin/bash\ntrap "exit 0" TERM\nprintf ready > "$LOG.ready"\nwhile :; do sleep 0.1; done\n')
        proc = subprocess.Popen(["bash", str(LAUNCHER), "--", child], env=self.env,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        self.addCleanup(lambda: proc.poll() is None and proc.kill())
        for _ in range(100):
            if Path(str(self.log) + ".ready").exists():
                break
            time.sleep(0.02)
        else:
            self.fail("child did not start")
        proc.send_signal(signal.SIGTERM)
        _, stderr = proc.communicate(timeout=10)
        self.assertEqual(proc.returncode, 143, stderr)
        self.assertEqual(len(self.calls()), 1)


if __name__ == "__main__":
    unittest.main()