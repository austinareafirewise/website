"""Tests for scripts/progress.py (spec 0011, R6; spec 0013, R11; spec 0004, F1 and F2).

    python3 -m unittest discover -s scripts/tests

Each test builds a throwaway repository with the script copied into its
`scripts/` folder beside a stub of `pr-state.py` (which reads
`pull-requests.tsv` in the state root beside the main checkout,
`<parent>/<name>-state/` (spec 0013, R4), the way `pr-state.py prs list`
does: six tab-separated fields a line, problems on standard error, exit 2
when there is no state root or it can't read the file), and runs the script there, either as a process
(`python3 -I`) or, for the tick, in this process with its clock, wait and
output replaced.
"""

from __future__ import annotations

import importlib.util
import os
import shutil
import stat
import subprocess
import sys
import tempfile
import textwrap
import threading
import time
import unittest
from pathlib import Path
from unittest import mock

SCRIPT = Path(__file__).resolve().parent.parent / "progress.py"
SPEC = importlib.util.spec_from_file_location("progress", SCRIPT)
progress = importlib.util.module_from_spec(SPEC)
sys.modules["progress"] = progress
SPEC.loader.exec_module(progress)

HEADER = "| Clock | Work | Time so far | State | Estimate |"
RULE = "| --- | --- | --- | --- | --- |"
REAL_GIT = shutil.which("git")

# `pr-state.py prs list`, as agreed for the build (plan.md): valid lines on
# standard output, problems on standard error, exit 2 when it can't look.
PR_STATE_STUB = textwrap.dedent("""\
    import sys, subprocess
    from pathlib import Path
    top = subprocess.run(["git", "rev-parse", "--path-format=absolute", "--git-common-dir"],
                         capture_output=True, text=True).stdout.strip()
    main = Path(top).parent
    root = main.parent / (main.name + "-state")
    if not root.is_dir():
        print("can't look: no state root", file=sys.stderr)
        sys.exit(2)
    path = root / "pull-requests.tsv"
    try:
        lines = path.read_text(encoding="utf-8").split("\\n")
    except FileNotFoundError:
        sys.exit(0)
    except OSError:
        print("couldn't look: PermissionError", file=sys.stderr)
        sys.exit(2)
    for number, line in enumerate(lines[1:], start=2):
        if not line:
            continue
        fields = line.split("\\t")
        if len(fields) != 6:
            print(f"line {number}: not six fields", file=sys.stderr)
            continue
        print(line)
    """)


def git(*args: str, cwd: Path) -> str:
    return subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True, text=True).stdout


class Repo:
    """A throwaway repository with the script and the stub in its `scripts/`."""

    def __init__(self, root: Path) -> None:
        self.root = root.resolve()
        self.main = self.root / "main"
        self.main.mkdir()
        git("init", "-q", "-b", "main", cwd=self.main)
        git("config", "user.email", "t@example.invalid", cwd=self.main)
        git("config", "user.name", "T", cwd=self.main)
        (self.main / ".gitignore").write_text(".claude/\nscripts/\n")
        (self.main / "tracked.txt").write_text("one\n")
        (self.main / "other.txt").write_text("one\n")
        git("add", ".", cwd=self.main)
        git("commit", "-q", "-m", "first", cwd=self.main)
        self.state = self.main / ".claude" / "state"
        self.state.mkdir(parents=True)
        self.root_state = self.root / "main-state"  # the state root (spec 0013, R4)
        self.root_state.mkdir()
        scripts = self.main / "scripts"
        scripts.mkdir()
        shutil.copy(SCRIPT, scripts / "progress.py")
        (scripts / "pr-state.py").write_text(PR_STATE_STUB)

    def cli(self, *args: str, cwd: Path | None = None, env: dict | None = None) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, "-I", str(self.main / "scripts" / "progress.py"), *args],
                              cwd=cwd or self.main, capture_output=True, text=True,
                              env={**os.environ, **(env or {})}, timeout=60)

    def worktree(self, name: str) -> Path:
        path = self.root / name
        git("worktree", "add", "-q", "-b", name, str(path), cwd=self.main)
        return path

    def list_prs(self, *rows: tuple[str, Path, str, str, str]) -> None:
        """Write pull-requests.tsv: (branch, worktree, work, number, stage) each."""
        lines = ["branch\tworktree\tstate\tpr\tsession\tstage"]
        for branch, worktree, work, number, stage in rows:
            lines.append("\t".join([branch, str(worktree), work, number, "-", stage]))
            (self.root_state / work).mkdir(exist_ok=True)
        (self.root_state / "pull-requests.tsv").write_text("\n".join(lines) + "\n")

    def ctx(self, clock: list[float], out: list[str], timeout: float = 2.0) -> object:
        return progress.Context(main=self.main, pr_state=self.main / "scripts" / "pr-state.py",
                                clock=lambda: clock[0], sleep=lambda s: clock.__setitem__(0, clock[0] + s),
                                out=out.append, look_timeout=timeout)

    def table(self, folder: Path | None = None) -> list[str]:
        return ((folder or self.state) / "progress.md").read_text().split("\n")

    def rows(self, folder: Path | None = None) -> list[str]:
        return [line for line in self.table(folder)[4:] if line.startswith("| ")]


class Base(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = Path(tempfile.mkdtemp())
        self.repo = Repo(self.tmp)

    def tearDown(self) -> None:
        for path in self.tmp.rglob("*"):
            with __import__("contextlib").suppress(OSError):
                if path.is_dir() and not path.is_symlink():
                    path.chmod(0o755)
        shutil.rmtree(self.tmp, ignore_errors=True)

    def ok(self, result: subprocess.CompletedProcess) -> None:
        self.assertEqual(result.returncode, 0, result.stderr)

    def refused(self, result: subprocess.CompletedProcess, words: str) -> None:
        self.assertEqual(result.returncode, 1, result.stdout + result.stderr)
        self.assertIn("refused", result.stderr)
        self.assertIn(words, result.stderr)

    def start(self, title: str = "PR #1", folder: str | None = None) -> None:
        self.ok(self.repo.cli(*(["--dir", folder] if folder else []), "start", title))


class TableTests(Base):
    """start, add and retitle (R6, F5–F12, F22)."""

    def test_start_with_no_previous_file_keeps_nothing(self) -> None:  # F7
        self.start("PR #1: branch x, T1")
        self.assertEqual(self.repo.table()[:4], ["# Progress: PR #1: branch x, T1", "", HEADER, RULE])
        self.assertEqual(sorted(p.name for p in self.repo.state.glob("progress-*")), [])

    def test_start_keeps_the_previous_table(self) -> None:
        self.start("first")
        self.ok(self.repo.cli("add", "w", "0:10", "s", ""))
        before = (self.repo.state / "progress.md").read_text()
        self.ok(self.repo.cli("start", "--previous", "pr1", "second"))
        self.assertEqual((self.repo.state / "progress-pr1.md").read_text(), before)
        self.assertEqual(self.repo.table()[0], "# Progress: second")
        self.assertEqual(self.repo.rows(), [])
        self.assertFalse((self.repo.state / "progress.last").exists())

    def test_start_refuses_without_a_name_for_the_previous_table(self) -> None:  # F11
        self.start("first")
        before = (self.repo.state / "progress.md").read_text()
        self.refused(self.repo.cli("start", "second"), "--previous")
        self.assertEqual((self.repo.state / "progress.md").read_text(), before)

    def test_start_refuses_a_name_already_taken(self) -> None:  # F6
        self.start("first")
        (self.repo.state / "progress-pr1.md").write_text("kept\n")
        before = (self.repo.state / "progress.md").read_text()
        self.refused(self.repo.cli("start", "--previous", "pr1", "second"), "already taken")
        self.assertEqual((self.repo.state / "progress-pr1.md").read_text(), "kept\n")
        self.assertEqual((self.repo.state / "progress.md").read_text(), before)

    def test_start_refuses_bad_names_and_titles(self) -> None:  # F22
        self.start("first")
        before = (self.repo.state / "progress.md").read_text()
        for name in ("a/b", "..", "../x", ".hidden", "", "a..b"):
            with self.subTest(name=name):
                self.refused(self.repo.cli("start", "--previous", name, "t"), "--previous")
        self.refused(self.repo.cli("start", "--previous", "ok", "two\nlines"), "line break")
        self.assertEqual((self.repo.state / "progress.md").read_text(), before)
        self.assertEqual(list(self.repo.state.glob("progress-*")), [])

    def test_add_to_an_empty_table_and_to_one_with_rows_newest_first(self) -> None:
        self.start()
        self.ok(self.repo.cli("add", "first", "0:01", "a", ""))
        self.ok(self.repo.cli("add", "second", "0:02", "b", "5 min"))
        rows = self.repo.rows()
        self.assertEqual(len(rows), 2)
        self.assertIn("| second | 0:02 | b | 5 min |", rows[0])
        self.assertIn("| first | 0:01 | a |  |", rows[1])
        self.assertTrue((self.repo.state / "progress.last").exists())

    def test_clock_is_the_local_time(self) -> None:
        self.start()
        before = time.strftime("%H:%M")
        self.ok(self.repo.cli("add", "w", "0:01", "s", ""))
        after = time.strftime("%H:%M")
        clock = self.repo.rows()[0].split(" | ")[0][2:]
        self.assertIn(clock, {before, after})
        utc = time.strftime("%H:%M", time.gmtime())
        if utc not in (before, after):
            self.assertNotEqual(clock, utc)

    def test_a_row_needs_exactly_four_cells(self) -> None:  # F8
        self.start()
        before = (self.repo.state / "progress.md").read_text()
        self.refused(self.repo.cli("add", "a", "b", "c"), "four cells")
        self.refused(self.repo.cli("add", "a", "b", "c", "d", "e"), "four cells")
        self.assertEqual((self.repo.state / "progress.md").read_text(), before)

    def test_a_cell_with_a_line_break_is_refused(self) -> None:  # F12
        self.start()
        before = (self.repo.state / "progress.md").read_text()
        for cell in ("one\ntwo", "one\rtwo"):
            self.refused(self.repo.cli("add", "w", "0:01", cell, ""), "line break")
        self.assertEqual((self.repo.state / "progress.md").read_text(), before)

    def test_a_pipe_is_escaped_and_an_escaped_one_left(self) -> None:  # F2
        self.start()
        self.ok(self.repo.cli("add", "w", "0:01", "str | None", "a \\| b"))
        self.assertTrue(self.repo.rows()[0].endswith("| str \\| None | a \\| b |"))

    def test_a_missing_or_broken_table_is_refused(self) -> None:  # F5
        self.refused(self.repo.cli("add", "w", "0:01", "s", ""), "no .claude/state/progress.md")
        self.refused(self.repo.cli("retitle", "x"), "no .claude/state/progress.md")
        for broken in ("Progress: x\n\n" + HEADER + "\n" + RULE + "\n",
                       "# Progress: x\n\n| Clock | Work |\n" + RULE + "\n",
                       "# Progress: x\n\n" + HEADER + "\n|---|\n"):
            with self.subTest(broken=broken[:20]):
                (self.repo.state / "progress.md").write_text(broken)
                self.refused(self.repo.cli("add", "w", "0:01", "s", ""), "lines 1, 3 and 4")
                self.refused(self.repo.cli("retitle", "y"), "lines 1, 3 and 4")
                self.assertEqual((self.repo.state / "progress.md").read_text(), broken)

    def test_retitle_changes_line_one_only(self) -> None:  # F10
        self.start("branch x, T1")
        self.ok(self.repo.cli("add", "w", "0:01", "s", ""))
        before = self.repo.table()
        self.ok(self.repo.cli("retitle", "#7: branch x, T1"))
        after = self.repo.table()
        self.assertEqual(after[0], "# Progress: #7: branch x, T1")
        self.assertEqual(after[1:], before[1:])
        self.refused(self.repo.cli("retitle", "a\nb"), "line break")

    def test_a_failed_write_leaves_the_old_table_whole(self) -> None:  # F9
        self.start()
        self.ok(self.repo.cli("add", "w", "0:01", "s", ""))
        before = (self.repo.state / "progress.md").read_text()
        ctx = self.repo.ctx([time.time()], [])
        with mock.patch.object(progress.os, "replace", side_effect=OSError(28, "No space left")):
            with self.assertRaises(OSError):
                progress.add(ctx, self.repo.state, ["w", "0:02", "t", ""])
        self.assertEqual((self.repo.state / "progress.md").read_text(), before)
        self.assertEqual([p.name for p in self.repo.state.glob(".progress.md.*")], [])

    def test_writes_only_under_the_state_folder(self) -> None:
        self.start()
        self.ok(self.repo.cli("add", "w", "0:01", "s", ""))
        self.assertEqual(git("status", "--porcelain", cwd=self.repo.main), "")


class LockTests(Base):
    """Two writers (F15, F29) and a lock held too long."""

    def test_two_writers_keep_all_sixty_rows(self) -> None:
        self.start()
        script = (f"import subprocess, sys\n"
                  f"for i in range(30):\n"
                  f"    r = subprocess.run([sys.executable, '-I', {str(self.repo.main / 'scripts/progress.py')!r},"
                  f" 'add', sys.argv[1] + str(i), '0:01', 's', ''], stdout=subprocess.DEVNULL)\n"
                  f"    assert r.returncode == 0\n")
        writers = [subprocess.Popen([sys.executable, "-c", script, name], cwd=self.repo.main)
                   for name in ("a", "b")]
        self.assertEqual([w.wait(timeout=120) for w in writers], [0, 0])
        self.assertEqual(len(self.repo.rows()), 60)

    def test_two_folders_written_at_once_keep_their_rows(self) -> None:  # F29
        wt1, wt2 = self.repo.worktree("one"), self.repo.worktree("two")
        self.repo.list_prs(("one", wt1, "one", "1", "building"), ("two", wt2, "two", "2", "building"))
        self.start("one", "one")
        self.start("two", "two")
        script = (f"import subprocess, sys\n"
                  f"for i in range(20):\n"
                  f"    r = subprocess.run([sys.executable, '-I', {str(self.repo.main / 'scripts/progress.py')!r},"
                  f" '--dir', sys.argv[1], 'add', str(i), '0:01', 's', ''], stdout=subprocess.DEVNULL)\n"
                  f"    assert r.returncode == 0\n")
        writers = [subprocess.Popen([sys.executable, "-c", script, name], cwd=self.repo.main)
                   for name in ("one", "two")]
        self.assertEqual([w.wait(timeout=120) for w in writers], [0, 0])
        self.assertEqual(len(self.repo.rows(self.repo.root_state / "one")), 20)
        self.assertEqual(len(self.repo.rows(self.repo.root_state / "two")), 20)

    def test_an_operation_refuses_while_the_lock_is_held_past_five_seconds(self) -> None:
        self.start()
        before = (self.repo.state / "progress.md").read_text()
        hold = ("import fcntl, os, sys, time\n"
                "h = os.open(sys.argv[1], os.O_RDWR | os.O_CREAT)\n"
                "fcntl.flock(h, fcntl.LOCK_EX)\nprint('held', flush=True)\ntime.sleep(8)\n")
        holder = subprocess.Popen([sys.executable, "-c", hold, str(self.repo.state / "progress.lock")],
                                  stdout=subprocess.PIPE, text=True)
        try:
            self.assertEqual(holder.stdout.readline().strip(), "held")
            began = time.monotonic()
            self.refused(self.repo.cli("add", "w", "0:01", "s", ""), "held by another writer")
            self.assertGreaterEqual(time.monotonic() - began, 5)
            self.assertEqual((self.repo.state / "progress.md").read_text(), before)
        finally:
            holder.kill()
            holder.wait()
            holder.stdout.close()


class WatchTests(Base):
    """watch and unwatch (R5, R6)."""

    def test_watch_adds_each_form_and_unwatch_removes_it(self) -> None:
        for args in (["fork", ".claude/state/agent-a.md", "scripts/x.py"],
                     ["reviewer", ".claude/state/agent-r.md", "scratch-r", "abc1234"],
                     ["command", ".claude/state/logs/t.log"], ["ci", "50"]):
            self.ok(self.repo.cli("watch", *args))
        lines = (self.repo.state / "watching.txt").read_text().splitlines()
        self.assertEqual([line.split()[0] for line in lines], ["fork", "reviewer", "command", "ci"])
        self.assertTrue(all(line.split()[1].isdigit() for line in lines))
        self.ok(self.repo.cli("unwatch", "50"))
        self.ok(self.repo.cli("unwatch", ".claude/state/agent-a.md"))
        lines = (self.repo.state / "watching.txt").read_text().splitlines()
        self.assertEqual([line.split()[0] for line in lines], ["reviewer", "command"])

    def test_watch_refuses_lines_not_in_the_forms(self) -> None:
        for args in (["fork", "only-a-state-file"], ["reviewer", "s.md", "scratch"],
                     ["reviewer", "s.md", "scratch", "not-a-commit"], ["command", "a.log", "b.log"],
                     ["ci", "fifty"], ["ci", "1", "2"], ["fork", "a b.md", "x"]):
            with self.subTest(args=args):
                self.refused(self.repo.cli("watch", *args), "")
        result = self.repo.cli("watch", "job", "x")
        self.assertEqual(result.returncode, 1)
        self.assertFalse((self.repo.state / "watching.txt").exists())

    def test_unwatch_refuses_a_name_not_listed(self) -> None:
        self.ok(self.repo.cli("watch", "ci", "50"))
        before = (self.repo.state / "watching.txt").read_text()
        self.refused(self.repo.cli("unwatch", "51"), "names 51")
        self.assertEqual((self.repo.state / "watching.txt").read_text(), before)


class DirTests(Base):
    """--dir and the main checkout (spec 0011 R6's "Which files"; F27)."""

    def test_every_operation_from_a_worktree_writes_under_the_main_checkout(self) -> None:  # F27
        wt = self.repo.worktree("feat")
        self.repo.list_prs(("feat", wt, "feat", "-", "building"))
        stale = wt / ".claude" / "state" / "feat"
        stale.mkdir(parents=True)
        for args in (["--dir", "feat", "start", "branch feat"], ["--dir", "feat", "add", "w", "0:01", "s", ""],
                     ["--dir", "feat", "retitle", "#3: branch feat"], ["--dir", "feat", "watch", "ci", "3"],
                     ["--dir", "feat", "unwatch", "3"]):
            self.ok(self.repo.cli(*args, cwd=wt))
        self.assertEqual(self.repo.table(self.repo.root_state / "feat")[0], "# Progress: #3: branch feat")
        self.assertEqual(list(stale.iterdir()), [])
        self.assertFalse((self.repo.state / "feat").exists())  # spec 0013, R4: not under .claude/state

    def test_two_folders_have_their_own_rows_and_record(self) -> None:
        wt1, wt2 = self.repo.worktree("one"), self.repo.worktree("two")
        self.repo.list_prs(("one", wt1, "one", "1", "building"), ("two", wt2, "two", "2", "building"))
        self.start("one", "one")
        self.start("two", "two")
        self.ok(self.repo.cli("--dir", "one", "add", "w1", "0:01", "s", ""))
        self.assertEqual(len(self.repo.rows(self.repo.root_state / "one")), 1)
        self.assertEqual(self.repo.rows(self.repo.root_state / "two"), [])
        self.assertTrue((self.repo.root_state / "one" / "progress.last").exists())
        self.assertFalse((self.repo.root_state / "two" / "progress.last").exists())

    def test_refusals_of_dir(self) -> None:
        self.refused(self.repo.cli("--dir", "../x", "start", "t"), "folder name")
        self.refused(self.repo.cli("--dir", ".x", "start", "t"), "folder name")
        self.refused(self.repo.cli("--dir", "nothere", "start", "t"), "no folder")
        self.refused(self.repo.cli("--dir", "x", "tick"), "no --dir")
        (self.repo.root_state / "unlisted").mkdir()
        self.refused(self.repo.cli("--dir", "unlisted", "watch", "ci", "1"), "isn't listed")
        self.assertFalse((self.repo.root_state / "unlisted" / "watching.txt").exists())

    def test_outside_a_checkout_it_cannot_look(self) -> None:  # spec 0013, F10
        outside = self.tmp / "outside"
        outside.mkdir()
        result = self.repo.cli("add", "w", "0:01", "s", "", cwd=outside)
        self.assertEqual(result.returncode, 2)
        self.assertIn("couldn't look", result.stderr)
        self.assertNotIn("Traceback", result.stderr)

    def test_dir_without_a_state_root_cant_look_and_makes_nothing(self) -> None:  # spec 0013, F33
        shutil.rmtree(self.repo.root_state)
        result = self.repo.cli("--dir", "w", "start", "t")
        self.assertEqual(result.returncode, 2, result.stderr)
        self.assertIn("couldn't look", result.stderr)
        self.assertIn("no state root", result.stderr)
        self.assertNotIn("/Users/", result.stderr)
        self.assertFalse(self.repo.root_state.exists())
        self.assertFalse((self.repo.state / "w").exists())

    def test_dir_with_a_state_root_it_cant_enter_cant_look(self) -> None:  # spec 0013, F33
        (self.repo.root_state / "w").mkdir(exist_ok=True)
        self.repo.root_state.chmod(0o000)
        try:
            for args in (("add", "x"), ("watch", "command", "x")):
                result = self.repo.cli("--dir", "w", *args)
                self.assertEqual(result.returncode, 2, result.stderr)
                self.assertIn("couldn't look", result.stderr)
                self.assertIn("PermissionError", result.stderr)
                self.assertNotIn("there is no folder", result.stderr)
                self.assertNotIn("/Users/", result.stderr)
        finally:
            # Its mode back before tearDown removes the folder.
            self.repo.root_state.chmod(0o755)

    def test_the_coordinating_table_needs_no_state_root(self) -> None:  # spec 0013, R4
        shutil.rmtree(self.repo.root_state)
        self.start("coordinating")
        self.assertEqual(self.repo.table()[0], "# Progress: coordinating")
        self.assertFalse(self.repo.root_state.exists())

    def test_without_a_state_folder_it_cannot_look(self) -> None:
        shutil.rmtree(self.repo.state)
        result = self.repo.cli("start", "t")
        self.assertEqual(result.returncode, 2)
        self.assertIn("no .claude/state folder", result.stderr)

    def test_an_unexpected_error_names_only_its_type(self) -> None:
        with mock.patch.object(progress, "dispatch", side_effect=RuntimeError("/Users/someone/secret")), \
                mock.patch.object(progress, "main_checkout", return_value=self.repo.main), \
                mock.patch("sys.stderr", new_callable=__import__("io").StringIO) as err:
            self.assertEqual(progress.main(["add"]), 2)
        self.assertIn("RuntimeError", err.getvalue())
        self.assertNotIn("/Users/", err.getvalue())


class TickBase(Base):
    def setUp(self) -> None:
        super().setUp()
        self.clock = [1_000_000.0]
        self.out: list[str] = []
        self.ctx = self.repo.ctx(self.clock, self.out)
        # No look reaches GitHub: `gh` is a stub that has no checks to report.
        self.bin = self.tmp / "bin"
        self.bin.mkdir()
        stub(self.bin, "gh", "echo \"no checks reported on the 'x' branch\" >&2\nexit 1\n")
        patch = mock.patch.dict(os.environ, {"PATH": f"{self.bin}:{os.environ['PATH']}"})
        patch.start()
        self.addCleanup(patch.stop)

    def tick(self, passes: int) -> None:
        progress.tick(self.ctx, passes=passes)

    def state_cells(self, folder: Path | None = None) -> list[list[str]]:
        return [row[2:-2].split(" | ") for row in self.repo.rows(folder)]

    def watchline(self, line: str, folder: Path | None = None) -> None:
        path = (folder or self.repo.state) / "watching.txt"
        with path.open("a") as stream:
            stream.write(line + "\n")


class TickTests(TickBase):
    """The tick's rows (R6; F13, F14, F16–F20, F24, F26)."""

    def test_no_row_while_the_last_is_young_then_one_per_line(self) -> None:
        self.start()
        (self.repo.state / "progress.last").write_text(f"{self.clock[0] - 10}\n")
        self.watchline(f"command {int(self.clock[0]) - 70} test.log")
        (self.repo.main / "test.log").write_text("a\n\nb\nc\nd\n")
        self.tick(3)  # passes at -10+0, +10, +20 seconds: the last row is 10, 20, 30 s old
        self.assertEqual(self.repo.rows(), [])
        self.clock[0] += 20
        self.tick(1)  # 50 s old
        cells = self.state_cells()
        self.assertEqual(len(cells), 1)
        self.assertEqual(cells[0][1:4], ["test", "1:50", "b; c; d"])

    def test_a_row_at_once_when_the_record_is_missing_unreadable_or_ahead(self) -> None:  # F16
        self.start()
        for record in (None, "not a number\n", f"{self.clock[0] + 3600}\n"):
            with self.subTest(record=record):
                path = self.repo.state / "progress.last"
                if record is None:
                    path.unlink(missing_ok=True)
                else:
                    path.write_text(record)
                count = len(self.repo.rows())
                self.tick(1)
                self.assertEqual(len(self.repo.rows()), count + 1)
                self.clock[0] += 1

    def test_a_start_brings_a_row_at_the_next_pass(self) -> None:
        self.start()
        self.tick(1)
        self.ok(self.repo.cli("start", "--previous", "old", "new"))
        self.tick(1)
        self.assertEqual(len(self.repo.rows()), 1)

    def test_no_work_running_with_nothing_listed_or_no_list(self) -> None:  # F17
        self.start()
        self.tick(1)
        self.assertEqual(self.state_cells()[0][1:4], ["—", "—", "no work running"])
        (self.repo.state / "watching.txt").write_text("")
        self.clock[0] += 60
        self.tick(1)
        self.assertEqual(self.state_cells()[0][3], "no work running")

    def test_a_line_it_cannot_read_gets_a_row_naming_it(self) -> None:  # F17
        self.start()
        self.watchline("ci 100 50")
        self.watchline("nonsense here")
        self.tick(1)
        cells = self.state_cells()
        self.assertEqual(cells[1][1], "line 2")
        self.assertIn("can't read", cells[1][3])

    def test_starting_rows_and_a_missing_log(self) -> None:
        self.start()
        self.watchline(f"fork {int(self.clock[0]) - 5} .claude/state/agent-new.md tracked.txt")
        self.watchline(f"command {int(self.clock[0]) - 5} logs/none.log")
        self.tick(1)
        cells = self.state_cells()
        self.assertEqual(cells[0][1:4], ["new", "0:05", "starting"])
        self.assertEqual(cells[1][1:4], ["none", "0:05", "its log isn't there yet"])

    def test_a_fork_row_counts_its_own_paths_and_new_files(self) -> None:  # F24, F26
        self.start()
        (self.repo.state / "agent-one.md").write_text("plan\n- did a thing\n\n")
        (self.repo.state / "agent-two.md").write_text("- other\n")
        self.watchline(f"fork {int(self.clock[0]) - 61} .claude/state/agent-one.md tracked.txt new.txt")
        self.watchline(f"fork {int(self.clock[0]) - 61} .claude/state/agent-two.md other.txt")
        (self.repo.main / "new.txt").write_text("a\nb\nc\n")
        self.tick(1)
        one, two = self.state_cells()
        self.assertEqual(one[3], "1 file(s), +3 -0; last: - did a thing")
        self.assertEqual(two[3], "no changes; last: - other")
        (self.repo.main / "tracked.txt").write_text("two\n")
        (self.repo.main / "other.txt").write_text("x\ny\n")
        self.clock[0] += 60
        self.tick(1)
        one, two = self.state_cells()[:2]
        self.assertEqual(one[3], "2 file(s), +4 -1; last: - did a thing")
        self.assertEqual(two[3], "1 file(s), +2 -1; last: - other")

    def test_time_comes_from_the_start_not_the_state_file(self) -> None:  # F18
        self.start()
        state = self.repo.state / "agent-r.md"
        state.write_text("x\n")
        head = git("rev-parse", "HEAD", cwd=self.repo.main).strip()
        self.watchline(f"reviewer {int(self.clock[0]) - 3725} .claude/state/agent-r.md scratch {head}")
        self.tick(1)
        state.write_text("rewritten\n")
        self.clock[0] += 60
        self.tick(1)
        self.assertEqual(self.state_cells()[0][2], "1:03:05")

    def test_a_reviewer_row_says_nothing_of_its_state_file(self) -> None:
        self.start()
        (self.repo.state / "agent-r.md").write_text("SECRET FINDING\nline\n")
        scratch = self.repo.main / "scratch"
        head = git("rev-parse", "HEAD", cwd=self.repo.main).strip()
        self.watchline(f"reviewer {int(self.clock[0])} .claude/state/agent-r.md scratch {head}")
        self.tick(1)
        state = self.state_cells()[0][3]
        self.assertNotIn("SECRET", state)
        self.assertIn("2 lines", state)
        self.assertIn("no scratch folder yet", state)
        self.assertIn("checkout unchanged", state)
        self.assertIn("couldn't tell", state)  # no origin
        (scratch / "sub").mkdir(parents=True)
        (scratch / "a").write_text("1")
        (scratch / "sub" / "b").write_text("2")
        (self.repo.main / "untracked.txt").write_text("u\n")
        self.clock[0] += 60
        self.tick(1)
        state = self.state_cells()[0][3]
        self.assertIn("scratch 2 file(s)", state)
        self.assertIn("checkout changed", state)

    def test_a_reviewer_row_sees_untracked_files_whatever_the_users_config(self) -> None:
        self.start()
        (self.repo.state / "agent-r.md").write_text("x\n")
        head = git("rev-parse", "HEAD", cwd=self.repo.main).strip()
        self.watchline(f"reviewer {int(self.clock[0])} .claude/state/agent-r.md scratch {head}")
        config = self.tmp / "user.gitconfig"
        config.write_text("[status]\n\tshowUntrackedFiles = no\n")
        (self.repo.main / "untracked.txt").write_text("u\n")
        with mock.patch.dict(os.environ, {"GIT_CONFIG_GLOBAL": str(config)}):
            self.tick(1)
        state = self.state_cells()[0][3]
        self.assertIn("checkout changed", state)
        self.assertNotIn("couldn't look at the checkout", state)

    def test_a_reviewer_row_says_whether_the_branch_on_github_moved(self) -> None:
        self.start()
        origin = self.tmp / "origin.git"
        git("init", "-q", "--bare", "-b", "main", str(origin), cwd=self.tmp)
        git("remote", "add", "origin", str(origin), cwd=self.repo.main)
        git("push", "-q", "origin", "main", cwd=self.repo.main)
        head = git("rev-parse", "HEAD", cwd=self.repo.main).strip()
        (self.repo.state / "agent-r.md").write_text("x\n")
        self.watchline(f"reviewer {int(self.clock[0])} .claude/state/agent-r.md s {head}")
        self.tick(1)
        self.assertIn("branch on GitHub not moved", self.state_cells()[0][3])
        clone = self.tmp / "clone"
        git("clone", "-q", str(origin), str(clone), cwd=self.tmp)
        git("-c", "user.email=t@example.invalid", "-c", "user.name=T", "commit", "-q", "--allow-empty",
            "-m", "later", cwd=clone)
        git("push", "-q", "origin", "main", cwd=clone)
        self.clock[0] += 60
        self.tick(1)
        self.assertIn("branch on GitHub moved past it", self.state_cells()[0][3])

    def test_a_retitle_brings_no_row_forward_and_a_refusal_is_printed(self) -> None:  # F14
        self.start()
        self.tick(1)
        self.ok(self.repo.cli("retitle", "renamed"))
        self.clock[0] += 20
        self.tick(1)
        self.assertEqual(len(self.repo.rows()), 1)
        (self.repo.state / "progress.md").write_text("broken\n")
        self.clock[0] += 60
        self.tick(2)
        self.assertTrue(any("couldn't add its row" in line for line in self.out))

    def test_a_log_ending_in_carriage_returns(self) -> None:  # F20
        self.start()
        (self.repo.main / "bar.log").write_text("start\n10%\r50%\r100%\r\n")
        self.watchline(f"command {int(self.clock[0])} bar.log")
        self.tick(1)
        self.assertEqual(self.state_cells()[0][3], "10%; 50%; 100%")

    def test_a_long_cell_is_cut_at_140_characters(self) -> None:
        self.start()
        (self.repo.main / "long.log").write_text("x" * 300 + "\n")
        self.watchline(f"command {int(self.clock[0])} long.log")
        self.tick(1)
        cell = self.state_cells()[0][3]
        self.assertEqual(len(cell), 140)
        self.assertTrue(cell.endswith("…"))

    def test_a_finished_agent_still_listed_shows_its_last_write_growing(self) -> None:  # F13
        self.start()
        (self.repo.state / "agent-r.md").write_text("x\n")
        os.utime(self.repo.state / "agent-r.md", (self.clock[0] - 30, self.clock[0] - 30))
        head = git("rev-parse", "HEAD", cwd=self.repo.main).strip()
        self.watchline(f"reviewer {int(self.clock[0])} .claude/state/agent-r.md s {head}")
        self.tick(1)
        self.assertIn("last written 0:30 ago", self.state_cells()[0][3])


class TickRecordTests(TickBase):
    """One tick at a time (F19)."""

    def test_a_second_tick_is_refused_and_a_stale_record_replaced(self) -> None:
        sleeper = subprocess.Popen([sys.executable, "-c", "import time; time.sleep(30)"])
        try:
            (self.repo.state / "progress.tick").write_text(f"{sleeper.pid}\n")
            with self.assertRaises(progress.Refused):
                self.tick(1)
            result = self.repo.cli("tick")
            self.assertEqual(result.returncode, 1)
            self.assertIn("already running", result.stderr)
        finally:
            sleeper.kill()
            sleeper.wait()
        self.tick(1)  # its process has gone: stale, replaced
        self.assertFalse((self.repo.state / "progress.tick").exists())

    def test_the_tick_runs_as_a_process_until_stopped(self) -> None:
        self.start()
        tick = subprocess.Popen([sys.executable, "-I", str(self.repo.main / "scripts/progress.py"), "tick"],
                                cwd=self.repo.main, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        try:
            deadline = time.monotonic() + 20
            while not self.repo.rows() and time.monotonic() < deadline:
                time.sleep(0.2)
            self.assertEqual(len(self.repo.rows()), 1)
            self.assertTrue((self.repo.state / "progress.tick").exists())
        finally:
            tick.terminate()
            _, err = tick.communicate(timeout=20)
        self.assertEqual(tick.returncode, 0, err)
        self.assertFalse((self.repo.state / "progress.tick").exists())


def stub(folder: Path, name: str, body: str) -> None:
    path = folder / name
    path.write_text("#!/bin/sh\n" + body)
    path.chmod(0o755)


class CiTests(TickBase):
    """A CI row, from `gh pr checks` (F21, F23, F25)."""

    def setUp(self) -> None:
        super().setUp()
        self.start()
        self.watchline(f"ci {int(self.clock[0])} 50")

    def gh(self, out: str, code: int, err: str = "") -> str:
        stub(self.bin, "gh", f"printf '{out}'\nprintf '{err}' >&2\nexit {code}\n")
        self.clock[0] += 60
        self.tick(1)
        return self.state_cells()[0][3]

    def test_exits_zero_eight_and_one_with_checks_give_the_row(self) -> None:  # F23; spec 0014, R13
        self.assertEqual(self.gh("a\\tpass\\t1s\\tu\\nb\\tpending\\t0\\tu\\n", 8), "a: pass; b: pending")
        self.assertEqual(self.gh("a\\tfail\\t1s\\tu\\nb\\tpending\\t0\\tu\\n", 1), "a: fail; b: pending")
        # Every check finished: exit 0, or 1 having listed checks with none pending.
        self.assertEqual(self.gh("a\\tpass\\t1s\\tu\\nb\\tfail\\t2s\\tu\\n", 1),
                         "all checks finished: 1 pass, 1 fail")
        self.assertEqual(self.gh("a\\tpass\\t1s\\tu\\nb\\tpass\\t2s\\tu\\n", 0), "all checks finished: 2 pass")
        self.assertEqual(self.gh("a\\tpass\\t1s\\tu\\nc\\tskipping\\t0\\tu\\n", 0),
                         "all checks finished: 1 pass, 1 skipping")
        self.assertEqual((self.repo.state / "watching.txt").read_text().split()[0], "ci")  # never taken off
        self.assertEqual(self.gh("a\\tpass\\t1s\\tu\\n", 4), "couldn't tell")
        self.assertEqual(self.gh("garbage\\n", 0), "couldn't tell")

    def test_exit_one_with_nothing_listed(self) -> None:  # F25
        self.assertEqual(self.gh("", 1, "no checks reported on the 'b' branch\\n"), "no checks yet")
        self.assertEqual(self.gh("", 1, "HTTP 502\\n"), "couldn't tell")


class WorktreeTickTests(TickBase):
    """The tick over several pull requests (spec 0011 R6's "The tick"; spec 0013 R11)."""

    def setUp(self) -> None:
        super().setUp()
        self.wt1, self.wt2 = self.repo.worktree("one"), self.repo.worktree("two")
        self.repo.list_prs(("one", self.wt1, "one", "1", "round-2"), ("two", self.wt2, "two", "-", "building"))
        self.one, self.two = self.repo.root_state / "one", self.repo.root_state / "two"
        self.start("#1", "one")
        self.start("two", "two")

    def test_one_tick_adds_rows_to_each_folder_and_the_coordinating_table(self) -> None:
        self.start("coordinating")
        self.watchline(f"ci {int(self.clock[0])} 9")
        self.tick(1)
        self.assertEqual(len(self.repo.rows(self.one)), 1)
        self.assertEqual(len(self.repo.rows(self.two)), 1)
        # Its own row, and each pull request's copied (spec 0014, R15).
        works = [cells[1] for cells in self.state_cells()]
        self.assertEqual(sorted(works), ["#1: —", "CI #9", "two: —"])
        self.assertTrue((self.one / "progress.last").exists())

    def test_a_fork_path_is_read_in_its_own_worktree(self) -> None:
        (self.wt1 / "tracked.txt").write_text("changed in one\nmore\n")
        (self.one / "agent-f.md").write_text("- working\n")
        self.watchline(f"fork {int(self.clock[0])} {self.one / 'agent-f.md'} tracked.txt", self.one)
        self.watchline(f"fork {int(self.clock[0])} {self.two / 'agent-g.md'} tracked.txt", self.two)
        (self.two / "agent-g.md").write_text("- idle\n")
        self.tick(1)
        self.assertEqual(self.state_cells(self.one)[0][3], "1 file(s), +2 -1; last: - working")
        self.assertEqual(self.state_cells(self.two)[0][3], "no changes; last: - idle")

    def test_an_idle_pull_request_still_gets_its_row_and_line_each_minute(self) -> None:  # 0004 F2
        self.tick(1)
        for _ in range(3):
            self.clock[0] += 60
            self.tick(1)
        self.assertEqual(len(self.repo.rows(self.two)), 4)
        self.assertEqual(sum(1 for line in self.out if " two building:" in line), 4)
        self.assertEqual(sum(1 for line in self.out if " #1 round-2:" in line), 4)

    def test_a_change_is_printed_at_the_pass_it_is_seen(self) -> None:
        (self.one / "agent-f.md").write_text("- working\n")
        self.watchline(f"fork {int(self.clock[0])} {self.one / 'agent-f.md'} tracked.txt", self.one)
        def change(seconds: float) -> None:
            self.clock[0] += seconds
            (self.wt1 / "tracked.txt").write_text("changed\n")
            self.out.clear()
        self.ctx.sleep = change
        self.tick(2)  # the second pass, ten seconds later: no row due, but a change
        self.assertTrue(any("change: #1: f: 1 file(s), +1 -1" in line for line in self.out), self.out)
        self.assertEqual(len(self.repo.rows(self.one)), 1)

    def test_a_missing_folder_is_couldnt_look_and_the_tick_goes_on(self) -> None:  # 0011 F28; 0013 F15
        shutil.rmtree(self.two)
        self.tick(1)
        self.assertEqual(len(self.repo.rows(self.one)), 1)
        self.assertTrue(any("two building: couldn't look" in line for line in self.out))
        self.assertIn("couldn't look", (self.repo.state / "dashboard.md").read_text())

    def test_a_folder_not_started(self) -> None:
        (self.two / "progress.md").unlink()
        self.tick(1)
        self.assertFalse((self.two / "progress.md").exists())
        self.assertTrue(any("two building: not started" in line for line in self.out))

    def test_no_state_root_is_couldnt_look_each_pass_and_the_tick_goes_on(self) -> None:  # 0013 F33
        shutil.rmtree(self.repo.root_state)
        self.start("coordinating")
        self.tick(1)
        self.clock[0] += 60
        self.tick(1)
        missing = [line for line in self.out if "couldn't look" in line and "state root" in line]
        self.assertEqual(len(missing), 2, self.out)
        self.assertFalse(any("/Users/" in line for line in missing))
        self.assertEqual(len(self.repo.rows()), 2)  # the coordinating session's rows go on
        self.assertIn("state root", (self.repo.state / "dashboard.md").read_text())
        self.assertFalse(self.repo.root_state.exists())

    def test_no_pull_requests_file_is_nothing_listed(self) -> None:
        (self.repo.root_state / "pull-requests.tsv").unlink()
        self.start("coordinating")
        self.tick(1)
        self.assertEqual(len(self.repo.rows()), 1)
        self.assertFalse(any("couldn't look" in line for line in self.out))

    def test_a_bad_line_is_reported_and_skipped(self) -> None:
        with (self.repo.root_state / "pull-requests.tsv").open("a") as stream:
            stream.write("only\tthree\tfields\n")
        self.tick(1)
        self.assertTrue(any("pull-requests.tsv" in line and "skipped" in line for line in self.out))
        self.assertEqual(len(self.repo.rows(self.one)), 1)
        dashboard = (self.repo.state / "dashboard.md").read_text()  # 0011 R6: in the dashboard too
        self.assertIn("| pull-requests.tsv | - | - | couldn't look: line ", dashboard)

    def test_a_removed_worktree_says_couldnt_look_for_forks_and_reviewers_only(self) -> None:  # 0011 F30; 0004 F1
        (self.one / "agent-f.md").write_text("- x\n")
        self.watchline(f"fork {int(self.clock[0])} {self.one / 'agent-f.md'} tracked.txt", self.one)
        self.watchline(f"reviewer {int(self.clock[0])} {self.one / 'agent-f.md'} s abc1234", self.one)
        self.watchline(f"command {int(self.clock[0])} {self.one / 'run.log'}", self.one)
        self.watchline(f"ci {int(self.clock[0])} 1", self.one)
        (self.one / "run.log").write_text("done\n")
        git("worktree", "remove", "--force", str(self.wt1), cwd=self.repo.main)
        self.tick(1)
        cells = self.state_cells(self.one)
        self.assertIn("couldn't look", cells[0][3])
        self.assertIn("couldn't look", cells[1][3])
        self.assertEqual(cells[2][3], "done")
        self.assertEqual(cells[3][3], "no checks yet")

    def test_an_unreadable_pull_requests_file_is_reported_and_the_tick_goes_on(self) -> None:
        self.start("coordinating")
        (self.repo.root_state / "pull-requests.tsv").chmod(0)
        try:
            self.tick(1)
        finally:  # before tearDown removes the folder (CLAUDE.md: addCleanup runs after it)
            (self.repo.root_state / "pull-requests.tsv").chmod(0o644)
        self.assertTrue(any("couldn't look" in line and "pr-state.py" in line for line in self.out))
        self.assertEqual(len(self.repo.rows()), 1)

    def test_the_dashboard_is_rewritten_and_its_rewrite_refused_when_broken(self) -> None:
        self.watchline(f"ci {int(self.clock[0])} 1", self.one)
        self.tick(1)
        lines = (self.repo.state / "dashboard.md").read_text().split("\n")
        self.assertEqual(lines[:4], ["# Dashboard", "", "| Branch | PR | Stage | Work running | Last row |",
                                     "| --- | --- | --- | --- | --- |"])
        self.assertTrue(lines[4].startswith("| one | 1 | round-2 | ci CI #1 0:00 |"))
        self.assertTrue(lines[5].startswith("| two | - | building | — |"))
        (self.repo.state / "dashboard.md").write_text("# Dashboard\n\n| changed |\n")
        self.tick(1)
        self.assertEqual((self.repo.state / "dashboard.md").read_text(), "# Dashboard\n\n| changed |\n")
        self.assertTrue(any("dashboard" in line and "not rewritten" in line for line in self.out))

    def test_the_coordinating_line_only_when_its_table_lists_work(self) -> None:
        self.start("coordinating")
        self.tick(1)
        self.assertFalse(any("coordinating session" in line for line in self.out))
        self.watchline(f"ci {int(self.clock[0])} 9")
        self.clock[0] += 60
        self.tick(1)
        self.assertTrue(any("coordinating session -: CI #9" in line for line in self.out))


class SlowLookTests(TickBase):
    """Looks at GitHub that never end (F21) and three pull requests at once (F31): ~10 s."""

    def test_looks_that_never_end_are_stopped_and_a_pass_ends_within_fifty_seconds(self) -> None:
        bin_ = self.bin
        stub(bin_, "gh", "sleep 600\n")
        stub(bin_, "git", f'for a in "$@"; do [ "$a" = ls-remote ] && exec sleep 600; done\nexec {REAL_GIT} "$@"\n')
        self.ctx.look_timeout = progress.LOOK_TIMEOUT  # the real 10 seconds
        rows = []
        for name in ("a", "b", "c"):
            wt = self.repo.worktree(name)
            rows.append((name, wt, name, "1", "building"))
        self.repo.list_prs(*rows)
        head = git("rev-parse", "HEAD", cwd=self.repo.main).strip()
        for name in ("a", "b", "c"):
            folder = self.repo.root_state / name
            self.start(name, name)
            (folder / "agent-r.md").write_text("x\n")
            self.watchline(f"reviewer {int(self.clock[0])} {folder / 'agent-r.md'} s {head}", folder)
            self.watchline(f"ci {int(self.clock[0])} 1", folder)
        with mock.patch.dict(os.environ, {"PATH": f"{bin_}:{os.environ['PATH']}"}):
            began = time.monotonic()
            self.tick(1)
            took = time.monotonic() - began
        self.assertLess(took, 50)
        for name in ("a", "b", "c"):
            cells = self.state_cells(self.repo.root_state / name)
            self.assertIn("branch on GitHub: couldn't tell", cells[0][3])
            self.assertEqual(cells[1][3], "couldn't tell")


class EndMarkerTests(TickBase):
    """The end marker read as a last line only, and in its exact form (spec 0014, R13, F9)."""

    def command_row(self, log: str) -> str:
        (self.repo.main / "job.log").write_text(log)
        (self.repo.state / "watching.txt").write_text(f"command {int(self.clock[0])} job.log\n")
        self.clock[0] += 60
        self.tick(1)
        return self.state_cells()[0][3]

    def test_a_command_whose_log_ends_with_the_marker_has_ended(self) -> None:
        self.start()
        self.assertEqual(self.command_row("step one\n== all exit 0\nWORK COMPLETE: run-tests exit 0\n\n"),
                         "ended (exit 0): check it has stopped")
        self.assertEqual(self.command_row("x\nWORK COMPLETE: scan-locally exit 2\n"),
                         "ended (exit 2): check it has stopped")
        self.assertEqual((self.repo.state / "watching.txt").read_text().split()[0], "command")  # not taken off

    def test_a_marker_not_last_or_not_exact_is_not_the_end(self) -> None:  # F9
        self.start()
        cases = {"WORK COMPLETE: t exit 0\nmore output\n": "WORK COMPLETE: t exit 0; more output",
                 "a\nb\nexit 0\n": "a; b; exit 0",
                 "a\nb\ndone\n": "a; b; done",
                 "a\nWORK COMPLETE: t exit\n": "a; WORK COMPLETE: t exit",
                 "a\nWORK COMPLETE: t exit 0 now\n": "a; WORK COMPLETE: t exit 0 now",
                 "a\nWORK COMPLETE: a b exit 0\n": "a; WORK COMPLETE: a b exit 0"}
        for log, state in cases.items():
            with self.subTest(log=log):
                self.assertEqual(self.command_row(log), state)

    def test_a_fork_whose_state_file_ends_with_the_marker_has_ended(self) -> None:
        self.start()
        state = self.repo.state / "agent-f.md"
        state.write_text("plan\n- did it\nWORK COMPLETE: agent-f.md exit 0\n")
        self.watchline(f"fork {int(self.clock[0])} .claude/state/agent-f.md tracked.txt")
        self.tick(1)
        self.assertEqual(self.state_cells()[0][3], "ended: check its report is in")
        state.write_text("plan\nWORK COMPLETE: agent-f.md exit 0\n- went on\n")  # mid-file: not the end
        self.clock[0] += 60
        self.tick(1)
        self.assertEqual(self.state_cells()[0][3], "no changes; last: - went on")

    def test_a_reviewer_that_has_ended_shows_nothing_of_its_state_file(self) -> None:
        self.start()
        (self.repo.state / "agent-r.md").write_text("SECRET FINDING\nWORK COMPLETE: agent-r.md exit 0\n")
        head = git("rev-parse", "HEAD", cwd=self.repo.main).strip()
        self.watchline(f"reviewer {int(self.clock[0])} .claude/state/agent-r.md s {head}")
        self.tick(1)
        state = self.state_cells()[0][3]
        self.assertEqual(state, "ended: check its report is in")
        self.assertNotIn("SECRET", (self.repo.state / "progress.md").read_text())
        self.assertNotIn("SECRET", "\n".join(self.out))
        self.assertNotIn("SECRET", (self.repo.state / "progress.stall").read_text())


class StallTests(TickBase):
    """A line unchanged in three rows is flagged (spec 0014, R13, F15)."""

    FLAG = "; no change in 3 rows: check it is still running"

    def rows_of(self, count: int, change=None) -> list[str]:
        states = []
        for number in range(count):
            if change:
                change(number)
            self.tick(1)
            states.append(self.state_cells()[0][3])
            self.clock[0] += 60
        return states

    def test_flagged_at_the_third_unchanged_row_and_not_the_second(self) -> None:
        self.start()
        (self.repo.main / "job.log").write_text("working\n")
        self.watchline(f"command {int(self.clock[0])} job.log")
        states = self.rows_of(4)
        self.assertEqual(states[:2], ["working", "working"])
        self.assertEqual(states[2:], ["working" + self.FLAG] * 2)
        (self.repo.main / "job.log").write_text("working\nmore\n")
        self.assertEqual(self.rows_of(1), ["working; more"])  # a change clears the flag
        self.assertEqual((self.repo.state / "watching.txt").read_text().count("command"), 1)

    def test_a_reviewer_whose_only_change_is_its_age_is_flagged(self) -> None:  # F15
        self.start()
        (self.repo.state / "agent-r.md").write_text("x\n")
        os.utime(self.repo.state / "agent-r.md", (self.clock[0], self.clock[0]))
        head = git("rev-parse", "HEAD", cwd=self.repo.main).strip()
        self.watchline(f"reviewer {int(self.clock[0])} .claude/state/agent-r.md s {head}")
        states = self.rows_of(3)
        self.assertIn("last written 0:00 ago", states[0])
        self.assertIn("last written 1:00 ago", states[1])
        self.assertNotIn(self.FLAG, states[1])
        self.assertTrue(states[2].endswith(self.FLAG), states[2])
        self.assertLessEqual(len(states[2]), 140)

    def test_a_fork_left_unchanged_is_flagged(self) -> None:  # F15
        self.start()
        (self.repo.state / "agent-f.md").write_text("- still here\n")
        self.watchline(f"fork {int(self.clock[0])} .claude/state/agent-f.md tracked.txt")
        self.assertEqual(self.rows_of(3)[2], "no changes; last: - still here" + self.FLAG)

    def test_the_count_is_carried_across_a_restarted_tick(self) -> None:
        self.start()
        (self.repo.main / "job.log").write_text("working\n")
        self.watchline(f"command {int(self.clock[0])} job.log")
        self.rows_of(2)
        self.ctx = self.repo.ctx(self.clock, self.out)  # a new tick: nothing kept in memory
        self.assertEqual(self.rows_of(1), ["working" + self.FLAG])

    def test_rows_a_session_adds_itself_dont_count(self) -> None:
        self.start()
        (self.repo.main / "job.log").write_text("working\n")
        self.watchline(f"command {int(self.clock[0])} job.log")
        self.tick(1)
        self.clock[0] += 60
        self.ok(self.repo.cli("add", "me", "0:01", "working", ""))  # holds the tick off 50 s
        self.clock[0] = time.time() + 10
        self.tick(1)
        self.assertEqual(self.state_cells()[0][3], "working")  # the tick's second row: no flag yet

    def test_a_long_state_keeps_the_flag_within_the_cell(self) -> None:
        self.start()
        (self.repo.main / "job.log").write_text("x" * 300 + "\n")
        self.watchline(f"command {int(self.clock[0])} job.log")
        state = self.rows_of(3)[2]
        self.assertEqual(len(state), 140)
        self.assertTrue(state.endswith(self.FLAG))


class StepTests(TickBase):
    """A session's own steps (spec 0014, R16)."""

    def test_step_adds_its_row_and_records_the_step(self) -> None:
        self.start()
        result = self.repo.cli("step", "reading", "the", "brief")
        self.ok(result)
        self.assertIn("added the step", result.stdout)
        self.assertIn("| own step | 0:00 | reading the brief |  |", self.repo.rows()[0])
        began, text = (self.repo.state / "progress.step").read_text().rstrip("\n").split("\t")
        self.assertEqual(text, "reading the brief")
        self.assertLess(abs(float(began) - time.time()), 30)
        self.refused(self.repo.cli("step", "two\nlines"), "line break")
        self.refused(self.repo.cli("step", " "), "needs its text")

    def test_the_tick_gives_the_step_and_its_time_when_nothing_is_listed(self) -> None:
        self.start()
        (self.repo.state / "progress.step").write_text(f"{self.clock[0] - 75}\tcommitting\n")
        self.tick(1)
        self.assertEqual(self.state_cells()[0][1:4], ["own step", "1:15", "own step: committing, 1:15 so far"])
        self.watchline(f"ci {int(self.clock[0])} 5")  # listed work: its row, not the step's
        self.clock[0] += 60
        self.tick(1)
        self.assertEqual(self.state_cells()[0][1], "CI #5")
        self.assertEqual(len([c for c in self.state_cells() if c[1] == "own step"]), 1)

    def test_waiting_and_done_are_shown_bare_and_never_flagged(self) -> None:
        self.start()
        for text in ("waiting for approval", "done"):
            with self.subTest(text=text):
                (self.repo.state / "progress.step").write_text(f"{self.clock[0]}\t{text}\n")
                states = []
                for _ in range(4):
                    self.tick(1)
                    states.append(self.state_cells()[0][3])
                    self.clock[0] += 60
                self.assertTrue(all(state.startswith(f"{text}, ") for state in states), states)
                self.assertFalse(any("no change" in state for state in states), states)

    def test_another_step_is_flagged_after_three_unchanged_rows(self) -> None:
        self.start()
        (self.repo.state / "progress.step").write_text(f"{self.clock[0]}\tdrafting\n")
        states = []
        for _ in range(3):
            self.tick(1)
            states.append(self.state_cells()[0][3])
            self.clock[0] += 60
        self.assertEqual(states[1], "own step: drafting, 1:00 so far")
        self.assertEqual(states[2], "own step: drafting, 2:00 so far; no change in 3 rows: check it is still running")

    def test_a_missing_or_unreadable_step_is_no_work_running(self) -> None:
        self.start()
        for record in (None, "garbage\n", "123\t\n"):
            with self.subTest(record=record):
                if record is None:
                    (self.repo.state / "progress.step").unlink(missing_ok=True)
                else:
                    (self.repo.state / "progress.step").write_text(record)
                self.tick(1)
                self.assertEqual(self.state_cells()[0][3], "no work running")
                self.clock[0] += 60


class CopyTests(TickBase):
    """One table to watch: each pull request's rows copied to the coordinating table (spec 0014, R15)."""

    def setUp(self) -> None:
        super().setUp()
        self.wt1, self.wt2 = self.repo.worktree("one"), self.repo.worktree("two")
        self.repo.list_prs(("o/feat/one", self.wt1, "one", "55", "round-1"),
                           ("o/feat/two", self.wt2, "two", "-", "building"))
        self.one, self.two = self.repo.root_state / "one", self.repo.root_state / "two"
        self.start("all sessions")
        self.start("#55", "one")

    def coordinating(self) -> list[list[str]]:
        return self.state_cells()

    def test_rows_are_copied_with_their_prefix_once(self) -> None:
        self.ok(self.repo.cli("--dir", "one", "add", "fork-a", "0:10", "busy", ""))
        self.ok(self.repo.cli("--dir", "two", "start", "two"))
        self.ok(self.repo.cli("--dir", "two", "step", "launched"))  # spec 0014, R15: the launch's first step
        self.tick(1)
        works = [cells[1] for cells in self.coordinating()]
        self.assertIn("#55: fork-a", works)
        self.assertIn("two: own step", works)
        self.assertIn("two: own step | 0:00 | launched", "\n".join(self.repo.rows()))
        count = len(self.repo.rows())
        self.ctx = self.repo.ctx(self.clock, self.out)  # a restarted tick copies nothing again
        self.clock[0] += 10
        self.tick(1)
        self.assertEqual(len(self.repo.rows()), count)
        self.ok(self.repo.cli("--dir", "one", "retitle", "#55: renamed"))  # a retitle copies nothing
        self.clock[0] += 10
        self.tick(1)
        self.assertEqual(len(self.repo.rows()), count)
        self.ok(self.repo.cli("--dir", "one", "add", "fork-b", "0:20", "more", ""))
        self.clock[0] += 10
        self.tick(1)
        self.assertEqual([c[1] for c in self.coordinating()].count("#55: fork-b"), 1)
        self.assertEqual([c[1] for c in self.coordinating()].count("#55: fork-a"), 1)

    def test_a_table_started_afresh_is_copied_once(self) -> None:  # F22
        self.ok(self.repo.cli("--dir", "one", "add", "old", "0:10", "s", ""))
        self.tick(1)
        self.ok(self.repo.cli("--dir", "one", "start", "--previous", "kept", "#55 again"))
        self.ok(self.repo.cli("--dir", "one", "add", "new", "0:10", "s", ""))
        for _ in range(2):
            self.clock[0] += 10
            self.tick(1)
        works = [c[1] for c in self.coordinating()]
        self.assertEqual(works.count("#55: new"), 1)
        self.assertEqual(works.count("#55: old"), 1)

    def test_a_later_row_of_the_same_text_is_copied_too(self) -> None:
        self.ok(self.repo.cli("--dir", "one", "add", "same", "0:10", "s", ""))
        self.tick(1)
        self.ok(self.repo.cli("--dir", "one", "add", "same", "0:10", "s", ""))
        self.clock[0] += 10
        self.tick(1)
        self.assertEqual([c[1] for c in self.coordinating()].count("#55: same"), 2)

    def test_a_copy_changes_nothing_of_the_coordinating_record(self) -> None:
        (self.repo.state / "progress.last").write_text(f"{self.clock[0] - 10}\n")
        self.ok(self.repo.cli("--dir", "one", "add", "fork-a", "0:10", "busy", ""))
        self.tick(1)
        self.assertEqual((self.repo.state / "progress.last").read_text(), f"{self.clock[0] - 10}\n")
        self.assertIn("#55: fork-a", [c[1] for c in self.coordinating()])
        self.clock[0] += 50  # the coordinating session's own row is still due at 50 seconds
        self.tick(1)
        self.assertIn("—", [c[1] for c in self.coordinating()])

    def test_add_and_step_in_a_pull_requests_folder_write_nothing_in_the_main_checkout(self) -> None:
        before = sorted((p.name, p.stat().st_mtime_ns) for p in self.repo.state.iterdir())
        self.ok(self.repo.cli("--dir", "one", "add", "w", "0:01", "s", "", cwd=self.wt1))
        self.ok(self.repo.cli("--dir", "one", "step", "editing", cwd=self.wt1))
        after = sorted((p.name, p.stat().st_mtime_ns) for p in self.repo.state.iterdir())
        self.assertEqual(before, after)
        self.assertEqual(len(self.repo.rows(self.one)), 2)

    def test_a_refused_copy_keeps_the_rows_and_is_tried_again(self) -> None:  # F18
        self.ok(self.repo.cli("--dir", "one", "add", "fork-a", "0:10", "busy", ""))
        good = (self.repo.state / "progress.md").read_text()
        (self.repo.state / "progress.md").write_text("# Progress: all sessions\n\n| broken |\n")
        self.tick(1)
        self.assertTrue(any("#55: couldn't copy its rows to the coordinating table" in line for line in self.out),
                        self.out)
        self.assertIn("fork-a", (self.one / "progress.md").read_text())
        self.assertFalse((self.one / "progress.copied").exists())
        (self.repo.state / "progress.md").write_text(good)
        self.clock[0] += 10
        self.tick(1)
        self.assertIn("#55: fork-a", [c[1] for c in self.coordinating()])

    def test_a_missing_coordinating_table_is_a_refused_copy(self) -> None:  # F18
        (self.repo.state / "progress.md").unlink()
        self.ok(self.repo.cli("--dir", "one", "add", "fork-a", "0:10", "busy", ""))
        self.tick(1)
        self.assertTrue(any("couldn't copy" in line and "start one" in line for line in self.out), self.out)
        self.start("all sessions")  # allowed: there is no table (nothing is lost)
        self.clock[0] += 10
        self.tick(1)
        self.assertIn("#55: fork-a", [c[1] for c in self.coordinating()])

    def test_start_in_the_coordinating_folder_while_a_pull_request_is_open(self) -> None:
        before = (self.repo.state / "progress.md").read_text()
        self.refused(self.repo.cli("start", "--previous", "2026-12-11", "all sessions"),
                     "started afresh only when none is open")
        self.assertEqual((self.repo.state / "progress.md").read_text(), before)
        self.assertFalse((self.repo.state / "progress-2026-12-11.md").exists())
        (self.repo.root_state / "pull-requests.tsv").write_text("branch\tworktree\tstate\tpr\tsession\tstage\n")
        self.ok(self.repo.cli("start", "--previous", "2026-12-11", "all sessions"))
        self.assertTrue((self.repo.state / "progress-2026-12-11.md").exists())


class DashboardTests(TickBase):
    """The dashboard as the one view of the open pull requests, and the usage (spec 0014, R15, F19, F23)."""

    TSV_HEADER = "branch\tworktree\tstate\tpr\tsession\tstage"

    def setUp(self) -> None:
        super().setUp()
        self.wt = self.repo.worktree("alpha")
        self.repo.list_prs(("o/feat/2026-12-11-alpha", self.wt, "2026-12-11-alpha", "57", "round-2"),
                           ("o/docs/beta", self.wt, "beta", "-", "building"))
        self.alpha = self.repo.root_state / "2026-12-11-alpha"
        self.start("#57", "2026-12-11-alpha")
        (self.alpha / "agent-2026-12-11-alpha-review-1.md").write_text("x\n")
        head = git("rev-parse", "HEAD", cwd=self.repo.main).strip()
        self.watchline(f"reviewer {int(self.clock[0])} {self.alpha / 'agent-2026-12-11-alpha-review-1.md'} s "
                       f"{head}", self.alpha)

    def dashboard(self) -> list[str]:
        return (self.repo.state / "dashboard.md").read_text().split("\n")

    def test_five_columns_cut_names_and_the_tsv_unchanged(self) -> None:
        tsv = (self.repo.root_state / "pull-requests.tsv").read_bytes()
        self.tick(1)
        lines = self.dashboard()
        self.assertEqual(lines[:4], ["# Dashboard", "", "| Branch | PR | Stage | Work running | Last row |",
                                     "| --- | --- | --- | --- | --- |"])
        self.assertTrue(lines[4].startswith("| alpha | 57 | round-2 | reviewer review-1 0:00 | "), lines[4])
        self.assertTrue(lines[5].startswith("| beta | - | building | not started | "), lines[5])
        self.assertEqual((self.repo.root_state / "pull-requests.tsv").read_bytes(), tsv)
        # The names themselves are unchanged: in the watch line and in the pull request's own row.
        self.assertIn("2026-12-11-alpha-review-1", (self.alpha / "watching.txt").read_text())
        self.assertIn("| 2026-12-11-alpha-review-1 |", self.repo.rows(self.alpha)[0])

    def test_no_pull_request_open(self) -> None:
        (self.repo.root_state / "pull-requests.tsv").write_text(self.TSV_HEADER + "\n")
        self.tick(1)
        self.assertEqual(self.dashboard()[4], "| no pull request is open | - | - | — | — |")

    def test_couldnt_look_and_an_unreadable_line(self) -> None:
        tsv = self.repo.root_state / "pull-requests.tsv"
        with tsv.open("a") as stream:
            stream.write("only\tthree\tfields\n")
        self.tick(1)
        text = "\n".join(self.dashboard())
        self.assertIn("| pull-requests.tsv | - | - | couldn't look: line 4: not six fields |", text)
        self.assertIn("| alpha | 57 |", text)
        tsv.chmod(0)
        try:
            self.clock[0] += 60
            self.tick(1)
        finally:
            tsv.chmod(0o644)
        lines = self.dashboard()
        self.assertTrue(lines[4].startswith("| pull-requests.tsv | - | - | couldn't look: pr-state.py"), lines[4])
        self.assertFalse(any(line.startswith("| alpha") for line in lines))

    def test_an_old_form_dashboard_is_rewritten_once_and_another_refused(self) -> None:  # F19
        old = ("# Dashboard\n\n| Pull request | Stage | Work running | Last row |\n| --- | --- | --- | --- |\n"
               "| #57 | round-2 | — | 10:00 |\n")
        (self.repo.state / "dashboard.md").write_text(old)
        self.tick(1)
        self.assertEqual(self.dashboard()[2], "| Branch | PR | Stage | Work running | Last row |")
        other = "# Dashboard\n\n| Something | else |\n| --- | --- |\n"
        (self.repo.state / "dashboard.md").write_text(other)
        self.clock[0] += 60
        self.tick(1)
        self.assertEqual((self.repo.state / "dashboard.md").read_text(), other)
        self.assertTrue(any("dashboard" in line and "not rewritten" in line for line in self.out))

    def usage(self, text: str) -> subprocess.CompletedProcess:
        return subprocess.run([sys.executable, "-I", str(self.repo.main / "scripts" / "progress.py"), "usage"],
                              cwd=self.repo.main, input=text, capture_output=True, text=True, timeout=60)

    def test_usage_is_written_from_its_lines_and_refused_in_another_form(self) -> None:
        result = self.usage("5-hour\t34%\t18:00\nWeekly (all models)\t12%\tMon 09:00\nCredits\t0%\t-\n")
        self.ok(result)
        self.assertIn("3 limit(s)", result.stdout)
        text = (self.repo.state / "usage.md").read_text()
        self.assertIn("| 5-hour | 34% | 18:00 |", text)
        self.assertIn("| Weekly (all models) | 12% | Mon 09:00 |", text)
        self.assertRegex(text, r"Read at \d\d:\d\d \(\d+(\.\d+)?\)\.")
        for bad in ("5-hour 34% 18:00\n", "a\tb\n", "a\tb\tc\td\n", "a\t\tc\n", "", "a\tb\tc\n\n"):
            with self.subTest(bad=bad):
                refused = self.usage(bad)
                self.assertEqual(refused.returncode, 1, refused.stderr)
                self.assertIn("refused", refused.stderr)
                self.assertEqual((self.repo.state / "usage.md").read_text(), text)
        refused = self.repo.cli("--dir", "2026-12-11-alpha", "usage")
        self.refused(refused, "takes no --dir")

    def test_the_dashboard_shows_the_usage_with_its_age_and_stale_past_five_minutes(self) -> None:  # F23
        self.tick(1)
        self.assertEqual(self.dashboard()[-2], "Usage: hasn't been read yet.")
        stamp = self.clock[0] - 120
        (self.repo.state / "usage.md").write_text(
            f"# Usage\n\nRead at 10:00 ({stamp}).\n\n| Limit | Used | Resets |\n| --- | --- | --- |\n"
            "| 5-hour | 34% | 18:00 |\n")
        self.clock[0] += 1
        self.tick(1)
        lines = self.dashboard()
        self.assertIn("Usage: read 10:00, 2 min ago.", lines)
        self.assertIn("| 5-hour | 34% | 18:00 |", lines)
        self.clock[0] = stamp + 6 * 60
        self.tick(1)
        self.assertIn("Usage: read 10:00, 6 min ago, stale.", self.dashboard())


class ForkWatchTests(TickBase):
    """A fork's watch line names its state file and paths inside its checkout (spec 0014, R17; T193)."""

    def setUp(self) -> None:
        super().setUp()
        self.wt = self.repo.worktree("feat")
        self.repo.list_prs(("o/feat/feat", self.wt, "feat", "9", "building"))
        self.folder = self.repo.root_state / "feat"
        self.start("#9", "feat")
        self.state_file = str(self.folder / "agent-f.md")

    def watch(self, *paths: str, state: str | None = None, cwd: Path | None = None) -> subprocess.CompletedProcess:
        return self.repo.cli("--dir", "feat", "watch", "fork", state or self.state_file, *paths, cwd=cwd)

    def test_refuses_a_path_outside_the_checkout_and_a_state_file_elsewhere(self) -> None:
        for path in (str(self.repo.main / "tracked.txt"), str(self.folder / "agent-f.md"), "../main/tracked.txt",
                     str(self.tmp)):
            with self.subTest(path=path):
                self.refused(self.watch(path), f"the path {path} isn't inside the checkout")
        self.refused(self.watch("tracked.txt", state=str(self.repo.state / "agent-f.md")), "isn't in main-state/feat")
        self.refused(self.watch("tracked.txt", state="agent-f.md"), "isn't in main-state/feat")
        self.assertFalse((self.folder / "watching.txt").exists())

    def test_accepts_relative_linked_and_not_yet_made_paths(self) -> None:
        (self.tmp / "link").symlink_to(self.wt)
        self.ok(self.watch("tracked.txt", str(self.tmp / "link" / "other.txt"), "new/later.txt",
                           str(self.wt / "scripts"), cwd=self.repo.main))
        fields = (self.folder / "watching.txt").read_text().split()
        self.assertEqual(fields[2:], [self.state_file, "tracked.txt", "other.txt", "new/later.txt", "scripts"])

    def test_the_coordinating_folder_reads_the_main_checkout(self) -> None:
        self.refused(self.repo.cli("watch", "fork", ".claude/state/agent-c.md", str(self.wt / "tracked.txt")),
                     "isn't inside the checkout")
        self.ok(self.repo.cli("watch", "fork", ".claude/state/agent-c.md", "tracked.txt"))

    def test_the_tick_gives_the_diff_for_a_path_inside_it(self) -> None:
        (self.folder / "agent-f.md").write_text("- editing\n")
        self.ok(self.watch(str(self.wt / "tracked.txt"), "brand-new.txt"))
        (self.wt / "tracked.txt").write_text("changed\nagain\n")
        (self.wt / "brand-new.txt").write_text("a\n")
        self.tick(1)
        self.assertEqual(self.state_cells(self.folder)[0][3], "2 file(s), +3 -1; last: - editing")


class FormatTests(unittest.TestCase):
    def test_time_so_far(self) -> None:
        self.assertEqual(progress.mmss(73), "1:13")
        self.assertEqual(progress.mmss(3600 + 62), "1:01:02")
        self.assertEqual(progress.mmss(-5), "0:00")


if __name__ == "__main__":
    unittest.main()
