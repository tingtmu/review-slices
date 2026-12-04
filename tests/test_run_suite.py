"""`run-suite`: run every check in the suite and stamp the tree only on a clean pass."""
import fcntl
import os
import shutil
import subprocess
import sys
import tempfile
import types
import unittest

from support import ENV, GUARD, RULES, SUITE, Repo, load_script, review_md


class RunSuiteTest(unittest.TestCase):
    def stamp_file(self, repo):
        return os.path.join(repo.path, ".git", "review-slices", "suite-pass")

    def test_a_pass_stamps_the_tree(self):
        repo = Repo(self)
        done = repo.run_suite()
        self.assertEqual(done.returncode, 0, done.stderr)
        tree = repo.out("rev-parse", "HEAD^{tree}")
        with open(self.stamp_file(repo), encoding="utf-8") as handle:
            self.assertIn(tree, handle.read())

    def test_each_check_reports_its_exit_code_and_time(self):
        repo = Repo(self, rules=RULES.replace("test: true", "test: true\ntest: true"))
        done = repo.run_suite()
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("[1/2] exit 0 after", done.stdout)
        self.assertIn("[2/2] exit 0 after", done.stdout)

    def test_a_stamp_waits_for_another_writer(self):  # P1: two worktrees of one clone finishing together
        repo = Repo(self)
        os.makedirs(os.path.dirname(self.stamp_file(repo)), exist_ok=True)
        with open(self.stamp_file(repo) + ".lock", "w", encoding="utf-8") as lock:
            fcntl.flock(lock, fcntl.LOCK_EX)
            run = subprocess.Popen((sys.executable, GUARD, "run-suite"), cwd=repo.path, env=ENV,
                                   stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
            with self.assertRaises(subprocess.TimeoutExpired):
                run.wait(timeout=3)
            fcntl.flock(lock, fcntl.LOCK_UN)
            _out, err = run.communicate(timeout=60)
        self.assertEqual(run.returncode, 0, err)
        with open(self.stamp_file(repo), encoding="utf-8") as handle:
            self.assertIn(repo.out("rev-parse", "HEAD^{tree}"), handle.read())

    def test_a_write_that_fails_keeps_the_earlier_stamps(self):  # P1: an interrupted write erased them
        folder = tempfile.mkdtemp(prefix="review-slices-stamp-")
        self.addCleanup(shutil.rmtree, folder, True)
        path = os.path.join(folder, "suite-pass")
        with open(path, "w", encoding="utf-8") as handle:
            handle.write("a" * 40 + " 2026-01-01T00:00:00Z 1s 1s\n")

        def broken():
            raise OSError("interrupted")
            yield

        suite = load_script("run_suite", SUITE)
        with self.assertRaises(OSError):
            suite.write_stamp(types.SimpleNamespace(stamp_path=lambda: path), "b" * 40, 1.0, broken())
        with open(path, encoding="utf-8") as handle:
            self.assertEqual(handle.read(), "a" * 40 + " 2026-01-01T00:00:00Z 1s 1s\n")
        self.assertLessEqual(set(os.listdir(folder)), {"suite-pass", "suite-pass.lock"})

    def test_a_failure_writes_no_stamp(self):
        repo = Repo(self, rules=RULES.replace("test: true", "test: false"))
        self.assertNotEqual(repo.run_suite().returncode, 0)
        self.assertFalse(os.path.exists(self.stamp_file(repo)))

    def test_files_changed_during_the_run_write_no_stamp(self):
        repo = Repo(self, rules=RULES.replace("test: true", "test: echo more >> README.md"))
        done = repo.run_suite()
        self.assertNotEqual(done.returncode, 0)
        self.assertIn("changed", done.stderr)
        self.assertFalse(os.path.exists(self.stamp_file(repo)))

    def test_the_suite_comes_from_the_working_copy_tree_it_stamps(self):
        repo = Repo(self)
        repo.write("REVIEW.md", review_md(RULES.replace("test: true", "test: false")))
        self.assertNotEqual(repo.run_suite().returncode, 0)

    def test_a_pass_on_a_tree_that_is_not_head_says_so(self):
        repo = Repo(self)
        repo.write("README.md", "someone else's uncommitted edit\n")
        done = repo.run_suite()
        self.assertEqual(done.returncode, 0)
        self.assertIn("NOT HEAD's tree", done.stderr)
        self.assertIn("README.md", done.stderr)

    def test_the_repo_copy_runs_the_suite_wrapper_beside_it(self):
        repo = Repo(self)
        guard = os.path.join(repo.path, ".githooks", "review_slices.py")
        done = subprocess.run((sys.executable, guard, "run-suite"), check=False, cwd=repo.path, capture_output=True, text=True,
                              env=ENV)
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("stamped tree", done.stdout)
        repo.remove(".githooks/run_suite.py")
        repo.commit("lose the suite wrapper")
        done = subprocess.run((sys.executable, guard, "run-suite"), check=False, cwd=repo.path, capture_output=True, text=True,
                              env=ENV)
        self.assertEqual(done.returncode, 2)
        self.assertIn("run_suite.py did not load (FileNotFoundError", done.stderr)
        self.assertNotIn("Traceback", done.stderr)

    def test_each_guard_runs_the_suite_wrapper_beside_it(self):
        repo = Repo(self)
        repo.write(".githooks/run_suite.py", "def run(guard, args):\n    return 7\n")
        repo.commit("a branch's own suite wrapper")
        self.assertEqual(repo.run_suite().returncode, 0)  # the skill's guard runs the skill's
        guard = os.path.join(repo.path, ".githooks", "review_slices.py")
        done = subprocess.run((sys.executable, guard, "run-suite"), check=False, cwd=repo.path, capture_output=True, text=True,
                              env=ENV)
        self.assertEqual(done.returncode, 7)

    def test_a_broken_suite_wrapper_is_named_not_a_traceback(self):
        repo = Repo(self)
        repo.write(".githooks/run_suite.py", 'VERSION = "0.7.0"\n')
        repo.commit("a suite wrapper with no run()")
        done = subprocess.run((sys.executable, os.path.join(repo.path, ".githooks", "review_slices.py"), "run-suite"), check=False,
                              cwd=repo.path, capture_output=True, text=True, env=ENV)
        self.assertEqual(done.returncode, 2)
        self.assertIn("run_suite.py did not load (AttributeError", done.stderr)
        self.assertNotIn("Traceback", done.stderr)

    def test_every_test_line_is_required(self):  # H13
        repo = Repo(self, rules=RULES.replace("test: true", "test: false\ntest: true"))
        self.assertNotEqual(repo.run_suite().returncode, 0)

    def test_an_inherited_pytest_option_does_not_reach_the_suite(self):  # seqslab parallel-run-suite 3.1
        repo = Repo(self, rules=RULES.replace("test: true", 'test: test -z "$PYTEST_ADDOPTS$PYTEST_PLUGINS"'))
        done = repo.run_suite(env={"PYTEST_ADDOPTS": "-k nothing", "PYTEST_PLUGINS": "narrowing"})
        self.assertEqual(done.returncode, 0, done.stderr)
        self.assertIn("cleared PYTEST_ADDOPTS, PYTEST_PLUGINS from the environment", done.stderr)
        self.assertNotIn("-k nothing", done.stderr)
        with open(self.stamp_file(repo), encoding="utf-8") as handle:
            self.assertIn(repo.out("rev-parse", "HEAD^{tree}"), handle.read())

    def test_a_rules_edit_after_the_hash_writes_no_stamp(self):  # seqslab parallel-run-suite 3.1
        repo = Repo(self)
        # In its own process: the guard's git calls use the cwd and environment, which must be the throwaway repo's.
        script = (
            "import sys, types, importlib.util\n"
            "def load(name, path):\n"
            "    spec = importlib.util.spec_from_file_location(name, path)\n"
            "    module = importlib.util.module_from_spec(spec)\n"
            "    spec.loader.exec_module(module)\n"
            "    return module\n"
            "guard = types.SimpleNamespace(**vars(load('review_slices', sys.argv[1])))\n"
            "read_config = guard.read_config\n"
            "def edited_meanwhile(root):\n"
            "    with open('REVIEW.md', 'a', encoding='utf-8') as handle:\n"
            "        handle.write('A line someone added while the suite was being read.\\n')\n"
            "    return read_config(root)\n"
            "guard.read_config = edited_meanwhile\n"
            "sys.exit(load('run_suite', sys.argv[2]).run(guard, None))\n")
        done = subprocess.run((sys.executable, "-I", "-c", script, GUARD, SUITE), check=False, cwd=repo.path,
                              capture_output=True, text=True, env=ENV)
        self.assertEqual(done.returncode, 1, done.stdout + done.stderr)
        self.assertIn("changed during the run", done.stderr)
        self.assertIn("REVIEW.md", done.stderr)
        self.assertFalse(os.path.exists(self.stamp_file(repo)))


if __name__ == "__main__":
    unittest.main()
