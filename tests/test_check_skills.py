"""Unit tests for tools/check_skills.py and tools/install_skills.py."""

import json
from pathlib import Path
import sys
from tempfile import TemporaryDirectory
import unittest

REPO_ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO_ROOT / "tools"))

import check_skills  # noqa: E402
import install_skills  # noqa: E402


def _make_minimal_repo(root: Path):
    (root / "skills" / "demo-skill" / "references").mkdir(parents=True)
    (root / "AGENTS.md").write_text("# Rules\n", encoding="utf-8")
    (root / "README.md").write_text(
        "# Skills\n\n- [demo-skill](skills/demo-skill/SKILL.md)\n",
        encoding="utf-8",
    )
    (root / "skills" / "demo-skill" / "SKILL.md").write_text(
        "---\nname: demo-skill\ndescription: Demo skill.\n---\n\n"
        "# Demo\n\nSee [ref](references/detail.md).\n",
        encoding="utf-8",
    )
    (root / "skills" / "demo-skill" / "references" / "detail.md").write_text(
        "# Detail\n\nClean content.\n",
        encoding="utf-8",
    )
    (root / "skills" / "manifest.json").write_text(
        json.dumps(
            {
                "schema_version": 2,
                "profiles": {"all": "All", "core": "Core"},
                "skills": [
                    {
                        "name": "demo-skill",
                        "category": "core",
                        "profiles": ["all", "core"],
                        "references": ["references/detail.md"],
                        "replaces": [],
                    }
                ],
            }
        ),
        encoding="utf-8",
    )


class TestCheckSkills(unittest.TestCase):
    def test_real_repository_passes(self):
        self.assertEqual(check_skills.check(REPO_ROOT), [])

    def test_detects_orphan_reference(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            _make_minimal_repo(root)
            (root / "skills" / "demo-skill" / "references" / "unused.md").write_text(
                "# Unused\n", encoding="utf-8"
            )
            errors = check_skills.check(root)
            self.assertTrue(any("orphan reference" in e for e in errors), errors)

    def test_detects_manifest_mismatch(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            _make_minimal_repo(root)
            (root / "skills" / "manifest.json").write_text(
                json.dumps({"schema_version": 2, "profiles": {"all": "All"}, "skills": []}),
                encoding="utf-8",
            )
            errors = check_skills.check(root)
            self.assertTrue(any("manifest.json differs" in e for e in errors), errors)

    def test_detects_personal_home_and_stale_paths(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp)
            _make_minimal_repo(root)
            (root / "skills" / "demo-skill" / "references" / "detail.md").write_text(
                "Bad: /home/" + "alice/cache and python/jittor/src/core/node.h\n",
                encoding="utf-8",
            )
            errors = check_skills.check(root)
            self.assertTrue(any("personal home path" in e for e in errors), errors)
            self.assertTrue(any("stale main-repo path" in e for e in errors), errors)

    def test_detects_broken_cross_repo_jittor_url(self):
        with TemporaryDirectory() as tmp:
            root = Path(tmp) / "skills_repo"
            jittor = Path(tmp) / "jittor_repo"
            root.mkdir()
            (jittor / "docs").mkdir(parents=True)
            (jittor / "docs" / "real.md").write_text("# Real\n", encoding="utf-8")
            _make_minimal_repo(root)
            (root / "skills" / "demo-skill" / "references" / "detail.md").write_text(
                "[ok](https://github.com/Jittor/jittor/blob/2.0-refactor/docs/real.md)\n"
                "[bad](https://github.com/Jittor/jittor/blob/2.0-refactor/docs/missing.md)\n",
                encoding="utf-8",
            )
            errors = check_skills.check(root, jittor_root=jittor)
            self.assertEqual(len(errors), 1, errors)
            self.assertIn("docs/missing.md", errors[0])


class TestInstallSkills(unittest.TestCase):
    def test_profile_selection_and_symlink_install_uninstall(self):
        manifest = install_skills.load_manifest(REPO_ROOT)
        ascend = install_skills.select_skills(manifest, "ascend")
        self.assertIn("jittor-ascend-acl", ascend)
        self.assertNotIn("jittor-downstream-bootstrap", ascend)

        with TemporaryDirectory() as tmp:
            dest = Path(tmp) / "agent-skills"
            actions = install_skills.install_skills(dest, profile="ascend", mode="symlink", root=REPO_ROOT)
            self.assertEqual(len(actions), len(ascend))
            for name in ascend:
                link = dest / name
                self.assertTrue(link.is_symlink())
                self.assertTrue((link / "SKILL.md").is_file())
            removed = install_skills.uninstall_skills(dest, profile="ascend", root=REPO_ROOT)
            self.assertEqual(len(removed), len(ascend))
            self.assertEqual(list(dest.iterdir()), [])

    def test_copy_install_and_refuses_unmanaged_directory(self):
        with TemporaryDirectory() as tmp:
            dest = Path(tmp) / "agent-skills"
            install_skills.install_skills(dest, profile="ascend", mode="copy", root=REPO_ROOT)
            self.assertTrue((dest / "jittor-ascend-acl" / install_skills.MARKER_FILE).is_file())
            removed = install_skills.uninstall_skills(dest, profile="ascend", root=REPO_ROOT)
            self.assertGreaterEqual(len(removed), 1)

            unmanaged = dest / "jittor-ascend-acl"
            unmanaged.mkdir(parents=True)
            (unmanaged / "custom.txt").write_text("keep", encoding="utf-8")
            with self.assertRaises(RuntimeError):
                install_skills.install_skills(dest, profile="ascend", mode="symlink", root=REPO_ROOT)


if __name__ == "__main__":
    unittest.main()
