#!/usr/bin/env python3
"""Security and behavior tests for the plugin's scripts. Standard library only.

  python -I tools/test_scripts.py
"""
import ast
import os
import re
import subprocess
import sys
import tempfile
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SKILLS = ROOT / "plugins" / "think-inside-a-box" / "skills"
CHECK = SKILLS / "define-scope" / "scripts" / "check_agent_scope.py"
BASELINE = SKILLS / "define-scope" / "assets" / "baseline-agent-scope.md"
EXAMPLE = SKILLS / "define-scope" / "examples" / "orders-service-agent-scope.md"
SCRIPTS = [CHECK]
RULE_LINE = re.compile(r"^- (H|CTX|PRC|THK|BND|HRN|ESC|EXC)-\d+ ").match


def run(*args):
    r = subprocess.run([sys.executable, "-I", str(CHECK), *map(str, args)],
                       capture_output=True, text=True, encoding="utf-8", timeout=30)
    return r.returncode, r.stdout + r.stderr


class CheckScope(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())

    def test_shipped_scopes_pass(self):
        self.assertEqual(run(BASELINE)[0], 0)
        self.assertEqual(run(EXAMPLE, "--parent", BASELINE)[0], 0)

    def test_unverified_parent_hash_warns_not_fails(self):
        scope = self.tmp / "orders-service-agent-scope.md"
        scope.write_text(EXAMPLE.read_text(encoding="utf-8").replace(
            next(l for l in EXAMPLE.read_text(encoding="utf-8").splitlines() if l.startswith("extends:")),
            "extends: baseline@unverified"), encoding="utf-8")
        code, out = run(scope, "--parent", BASELINE)
        self.assertEqual(code, 0, out)
        self.assertIn("STALE", out)

    def test_previous_lists_changes_hard_first_and_never_fails(self):
        old = self.tmp / "old"; new = self.tmp / "new"; old.mkdir(); new.mkdir()
        text = EXAMPLE.read_text(encoding="utf-8")
        (old / EXAMPLE.name).write_text(text, encoding="utf-8")
        (new / EXAMPLE.name).write_text(
            text.replace("- PRC-7 ", "- PRC-9 ").replace("additive changes only.", "additive only."), encoding="utf-8")
        code, out = run(new / EXAMPLE.name, "--parent", BASELINE, "--previous", old / EXAMPLE.name)
        self.assertEqual(code, 0, out)
        lines = [l.strip() for l in out.splitlines() if l.startswith("  ")]
        self.assertTrue(lines[0].startswith("HARD changed  H-2"), out)
        self.assertTrue(any(l.startswith("removed  PRC-7") for l in lines), out)
        self.assertTrue(any(l.startswith("added    PRC-9") for l in lines), out)

    def _with_exception(self, line):
        scope = self.tmp / EXAMPLE.name
        scope.write_text(EXAMPLE.read_text(encoding="utf-8").replace(
            next(l for l in EXAMPLE.read_text(encoding="utf-8").splitlines() if l.startswith("- EXC-1 ")),
            line), encoding="utf-8")
        return run(scope, "--parent", BASELINE)

    def test_exceptions_need_target_until_and_no_hard(self):
        for line, expected in [
            ("- EXC-1 H-1: x. — y | until: z", "HARD rules have no exceptions"),
            ("- EXC-1 baseline/H-3: x. — y | until: z", "HARD rules have no exceptions"),
            ("- EXC-1 PRC-5: x. — y", "until:"),
            ("- EXC-1 PRC-99: x. — y | until: z", "not a rule in this scope"),
            ("- EXC-1 nosuch: x. — y | until: z", "not in this scope"),
        ]:
            code, out = self._with_exception(line)
            self.assertEqual(code, 1, line)
            self.assertIn(expected, out, line)
        self.assertEqual(self._with_exception("- EXC-1 verify: x. — y | until: z")[0], 0)

    def test_exceptions_section_is_optional_and_inherited_targets_resolve(self):
        self.assertEqual(run(BASELINE)[0], 0)  # no 8 Exceptions section
        parent = self.tmp / "p"; parent.mkdir()
        (parent / EXAMPLE.name).write_text(EXAMPLE.read_text(encoding="utf-8"), encoding="utf-8")
        h = run("--hash", parent / EXAMPLE.name)[1].strip()
        lines = []
        for l in EXAMPLE.read_text(encoding="utf-8").splitlines():
            if l.startswith("name:"):
                l = "name: child"
            elif l.startswith("extends:"):
                l = f"extends: orders-service@{h}"
            elif l.startswith("# "):
                l = "# child agent scope"
            elif l.startswith("- ") and not l.startswith("- baseline/") and RULE_LINE(l):
                l = "- orders-service/" + l[2:]
            lines.append(l)
        child = self.tmp / "child-agent-scope.md"
        child.write_text("\n".join(lines) + "\n", encoding="utf-8")
        code, out = run(child, "--parent", parent / EXAMPLE.name)
        self.assertEqual(code, 0, out)

    def test_refuses_non_scope_file_without_echoing_it(self):
        env = self.tmp / ".env"
        env.write_text("## HARD constraints\nDB_PASSWORD=hunter2\n")
        for args in ([env], ["--hash", env]):
            code, out = run(*args)
            self.assertEqual(code, 2)
            self.assertNotIn("hunter2", out)

    def test_refuses_oversized_file(self):
        big = self.tmp / "big-agent-scope.md"
        big.write_bytes(b"x" * (300 * 1024))
        self.assertEqual(run(big)[0], 2)

    def test_refuses_invalid_utf8(self):
        bad = self.tmp / "bad-agent-scope.md"
        bad.write_bytes(b"---\nname: bad\n---\n\xff\xfe")
        code, out = run(bad)
        self.assertEqual(code, 2)
        self.assertNotIn("Traceback", out)

    def test_refuses_symlink(self):
        link = self.tmp / "link-agent-scope.md"
        try:
            os.symlink(BASELINE, link)
        except (OSError, NotImplementedError):
            self.skipTest("symlinks not permitted here")
        self.assertEqual(run(link)[0], 2)

    def test_strips_terminal_escapes_from_output(self):
        scope = self.tmp / "evil-agent-scope.md"
        scope.write_text("---\nname: evil\n---\n## HARD constraints\n"
                       "\x1b]0;pwned\x07\x1b[2J hidden ‮ text\n", encoding="utf-8")
        out = run(scope)[1]
        for ch in ("\x1b", "\x07", "‮"):
            self.assertNotIn(ch, out)

    def test_long_line_is_fast(self):
        scope = self.tmp / "slow-agent-scope.md"
        scope.write_text("---\nname: slow\n---\n## HARD constraints\n- H-1 " + "a " * 100_000 + "\n")
        start = time.monotonic()
        run(scope)
        self.assertLess(time.monotonic() - start, 5)


class Hygiene(unittest.TestCase):
    def test_standard_library_only(self):
        for script in SCRIPTS:
            tree = ast.parse(script.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                names = ([a.name for a in node.names] if isinstance(node, ast.Import)
                         else [node.module] if isinstance(node, ast.ImportFrom) else [])
                for n in names:
                    self.assertIn(n.split(".")[0], sys.stdlib_module_names, f"{script.name}: {n}")

    def test_no_code_execution_network_or_deserialization(self):
        banned_builtins = {"eval", "exec", "compile", "__import__"}          # bare calls only; re.compile is fine
        banned_attrs = {"system", "popen", "spawnl", "execv", "execve", "startfile"}
        banned_modules = {"subprocess", "socket", "urllib", "http", "pickle", "marshal", "shelve", "ctypes", "importlib"}
        for script in SCRIPTS:
            tree = ast.parse(script.read_text(encoding="utf-8"))
            for node in ast.walk(tree):
                if isinstance(node, ast.Call):
                    f = node.func
                    if isinstance(f, ast.Name):
                        self.assertNotIn(f.id, banned_builtins, f"{script.name}: {f.id}()")
                    elif isinstance(f, ast.Attribute):
                        self.assertNotIn(f.attr, banned_attrs, f"{script.name}: .{f.attr}()")
                if isinstance(node, (ast.Import, ast.ImportFrom)):
                    names = [a.name for a in node.names] if isinstance(node, ast.Import) else [node.module or ""]
                    for n in names:
                        self.assertNotIn(n.split(".")[0], banned_modules, f"{script.name}: import {n}")

    def test_work_in_scope_needs_no_python(self):
        skill = SKILLS / "work-in-scope"
        self.assertEqual([f.name for f in skill.rglob("*") if f.is_file()], ["SKILL.md"])
        self.assertNotIn("python", (skill / "SKILL.md").read_text(encoding="utf-8").lower())


if __name__ == "__main__":
    unittest.main(verbosity=2)
