#!/usr/bin/env python3
"""Tests for scripts/changelog.py (#52): python3 scripts/test-changelog.py"""
import importlib.util
import os
import shutil
import tempfile
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
spec = importlib.util.spec_from_file_location("changelog", os.path.join(HERE, "changelog.py"))
cl = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cl)

HEAD = """# Changelog

Intro.

## [Unreleased]

Entries live in `changelog.d/` until the release.

## [1.7.0] — 2026-09-13

### Added

- **Old entry.**
"""

BOM = "﻿"


def fragment(kind, body):
    return "---\ntype: %s\n---\n%s\n" % (kind, body)


class Parse(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(cl.parse_fragment(fragment("Fixed", "- **X** (#1).")),
                         {"type": "Fixed", "body": "- **X** (#1)."})

    def test_crlf(self):
        self.assertEqual(cl.parse_fragment("---\r\ntype: Added\r\n---\r\n- x\r\n")["type"], "Added")

    def test_invalid(self):
        self.assertIn("header", cl.parse_fragment("- x")["error"])
        self.assertIn("not one of", cl.parse_fragment(fragment("Novo", "- x"))["error"])
        self.assertIn("no entry", cl.parse_fragment(fragment("Added", ""))["error"])
        self.assertIn('"- "', cl.parse_fragment(fragment("Added", "loose text"))["error"])


class DirectEntries(unittest.TestCase):
    def test_clean(self):
        self.assertEqual(cl.direct_entries(HEAD), [])

    def test_bullet_or_heading_under_unreleased(self):
        for added in ("- **New.**\n", "### Fixed\n", "* star bullet\n"):
            text = HEAD.replace("until the release.\n", "until the release.\n\n" + added)
            self.assertEqual(len(cl.direct_entries(text)), 1, added)

    def test_older_versions_are_not_unreleased(self):
        self.assertEqual(cl.direct_entries(HEAD + "\n- **another old one.**\n"), [])


class ReleaseChangelog(unittest.TestCase):
    def test_groups_by_type_in_keep_a_changelog_order(self):
        frags = [{"type": "Fixed", "body": "- **b**"}, {"type": "Added", "body": "- **a**"},
                 {"type": "Fixed", "body": "- **c**\n\n  second paragraph."}]
        out = cl.release_changelog(HEAD, "1.8.0", "2026-12-28", frags)
        self.assertIn("## [Unreleased]\n\nEntries live in `changelog.d/` until the release.\n\n"
                      "## [1.8.0] — 2026-12-28\n\n### Added\n\n- **a**\n\n### Fixed\n\n"
                      "- **b**\n\n- **c**\n\n  second paragraph.\n\n## [1.7.0]", out)
        self.assertEqual(cl.latest_version(out), "1.8.0")
        self.assertEqual(cl.direct_entries(out), [])

    def test_refusals(self):
        one = [{"type": "Added", "body": "- x"}]
        with self.assertRaisesRegex(ValueError, "already has"):
            cl.release_changelog(HEAD, "1.7.0", "d", one)
        with self.assertRaisesRegex(ValueError, "not newer"):
            cl.release_changelog(HEAD, "1.6.9", "d", one)
        with self.assertRaisesRegex(ValueError, "x.y.z"):
            cl.release_changelog(HEAD, "v1.8", "d", one)
        with self.assertRaisesRegex(ValueError, "no fragment"):
            cl.release_changelog(HEAD, "1.8.0", "d", [])
        dirty = HEAD.replace("until the release.\n", "until the release.\n\n- **direct**\n")
        with self.assertRaisesRegex(ValueError, "directly"):
            cl.release_changelog(dirty, "1.8.0", "d", one)


class OnDisk(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp()
        os.mkdir(os.path.join(self.root, "changelog.d"))
        cl.write(os.path.join(self.root, "CHANGELOG.md"), HEAD)
        cl.write(os.path.join(self.root, "statusline-command.sh"), '#!/bin/bash\nCCSL_VERSION="1.7.0"\necho\n')
        cl.write(os.path.join(self.root, "statusline-command.ps1"),
                 BOM + "# x\r\n$CCSL_VERSION = '1.7.0'\r\n$y = 1\r\n")
        cl.write(os.path.join(self.root, "changelog.d", "README.md"), "not a fragment")

    def tearDown(self):
        shutil.rmtree(self.root)

    def frag(self, name, text):
        cl.write(os.path.join(self.root, "changelog.d", name), text)

    def test_check(self):
        self.assertEqual(cl.check(self.root), [])
        self.frag("52-x.md", fragment("Added", "- x"))
        self.frag("53-bad.md", "- no header")
        problems = cl.check(self.root)
        self.assertEqual(len(problems), 1)
        self.assertIn("53-bad.md", problems[0])
        cl.write(os.path.join(self.root, "CHANGELOG.md"),
                 HEAD.replace("until the release.\n", "until the release.\n\n- **direct**\n"))
        self.assertTrue(any("directly under [Unreleased]" in p for p in cl.check(self.root)))

    def test_release_stamps_both_scripts_and_deletes_fragments(self):
        self.frag("52-x.md", fragment("Added", "- **x**"))
        self.assertEqual(cl.release("1.8.0", "2026-12-28", self.root), ["52-x.md"])
        self.assertIn("## [1.8.0] — 2026-12-28", cl.read(os.path.join(self.root, "CHANGELOG.md")))
        self.assertIn('CCSL_VERSION="1.8.0"', cl.read(os.path.join(self.root, "statusline-command.sh")))
        with open(os.path.join(self.root, "statusline-command.ps1"), "rb") as f:
            ps1 = f.read()
        self.assertTrue(ps1.startswith(b"\xef\xbb\xbf"), "BOM lost")
        self.assertIn(b"$CCSL_VERSION = '1.8.0'\r\n$y = 1\r\n", ps1)
        self.assertEqual(cl.fragment_names(self.root), [])
        self.assertTrue(os.path.exists(os.path.join(self.root, "changelog.d", "README.md")))

    def test_failed_release_writes_nothing(self):
        self.frag("52-x.md", fragment("Added", "- **x**"))
        cl.write(os.path.join(self.root, "statusline-command.ps1"), BOM + "no version here\r\n")
        with self.assertRaises(ValueError):
            cl.release("1.8.0", "2026-12-28", self.root)
        self.assertEqual(cl.read(os.path.join(self.root, "CHANGELOG.md")), HEAD)
        self.assertEqual(cl.fragment_names(self.root), ["52-x.md"])


class Template(unittest.TestCase):
    def test_name_type_and_issue_from_branch(self):
        name, body = cl.fragment_template("fix/48-spend-limit")
        self.assertEqual(name, "48-spend-limit.md")
        self.assertEqual(cl.parse_fragment(body)["type"], "Fixed")
        self.assertIn("[#48]", body)
        self.assertEqual(cl.parse_fragment(cl.fragment_template("feat/49-x")[1])["type"], "Added")
        self.assertEqual(cl.parse_fragment(cl.fragment_template("docs/50-x", "Security")[1])["type"], "Security")


class RepositoryIsClean(unittest.TestCase):
    """The real CHANGELOG and fragments pass the same check CI and the pre-push hook run."""

    def test_repository(self):
        self.assertEqual(cl.check(), [])


if __name__ == "__main__":
    unittest.main()
