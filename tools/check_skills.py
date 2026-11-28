"""Validate skill discovery, manifest sync, frontmatter, references, links, and hygiene."""

import argparse
import json
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]

PLACEHOLDER_HOMES = frozenset(("x", "user", "username", "you", "name", "runner"))
PERSONAL_HOME_RE = re.compile(r"(?<![\w.$-])/home/([A-Za-z0-9_][A-Za-z0-9_.-]*)/")
PRIVATE_MOUNT_RE = re.compile(r"/root/jittor-lab|/apdcephfs|/jizhicfs|(?<![\w.$-])/data1/")
STALE_TOKENS = (
    "agent/manuals/",
    "python/jittor/src/",
    "doc/source/",
    "README.cn.md",
)
JITTOR_REF_URL_RE = re.compile(
    r"https://github\.com/Jittor/jittor/(?:blob|tree)/2\.0-refactor/([^)\s#]+)"
)


def _strip_code_fences(text):
    out = []
    in_fence = False
    for line in text.splitlines():
        if re.match(r"^\s*(`{3,}|~{3,})", line):
            in_fence = not in_fence
            continue
        if not in_fence:
            out.append(line)
    return "\n".join(out)


def check(root, jittor_root=None):
    errors = []
    root = Path(root).resolve()
    entries = sorted((root / "skills").glob("*/SKILL.md"))
    actual = {p.relative_to(root).as_posix() for p in entries}
    actual_names = {p.parent.name for p in entries}

    # 1. README catalogue exact match
    readme_text = (root / "README.md").read_text(encoding="utf-8")
    indexed = set(re.findall(r"\]\((skills/[^)]+/SKILL\.md)\)", readme_text))
    if not actual or actual != indexed:
        errors.append("README catalogue differs from actual skills: " + str(sorted(actual ^ indexed)))

    # 2. Manifest exact match & profile/reference integrity
    manifest_path = root / "skills" / "manifest.json"
    manifest_by_name = {}
    if not manifest_path.is_file():
        errors.append("missing skills/manifest.json")
    else:
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        except json.JSONDecodeError as exc:
            errors.append(f"skills/manifest.json invalid JSON: {exc}")
            manifest = {}
        profiles = set((manifest.get("profiles") or {}).keys())
        if "all" not in profiles:
            errors.append("skills/manifest.json must define the 'all' profile")
        manifest_names = []
        for item in manifest.get("skills", []):
            sname = item.get("name", "")
            manifest_names.append(sname)
            if sname in manifest_by_name:
                errors.append(f"skills/manifest.json duplicate skill entry: {sname}")
            manifest_by_name[sname] = item
            item_profiles = set(item.get("profiles", []))
            unknown = item_profiles - profiles
            if unknown:
                errors.append(f"skills/manifest.json {sname}: unknown profiles {sorted(unknown)}")
            if "all" not in item_profiles:
                errors.append(f"skills/manifest.json {sname}: missing 'all' profile")
        if set(manifest_names) != actual_names:
            errors.append(
                "skills/manifest.json differs from actual skills: "
                + str(sorted(set(manifest_names) ^ actual_names))
            )

    # 3. Frontmatter & per-skill references validation
    seen_names = set()
    for path in entries:
        text = path.read_text(encoding="utf-8")
        skill_dir = path.parent
        skill_name = skill_dir.name
        rel_skill = path.relative_to(root).as_posix()
        match = re.match(r"^---\n(.*?)\n---\n", text, re.S)
        if not match:
            errors.append(f"{rel_skill}: missing YAML frontmatter")
            continue
        fields = dict(re.findall(r"^(name|description):\s*(.+)$", match.group(1), re.M))
        name = (fields.get("name") or "").strip()
        desc = (fields.get("description") or "").strip()
        if name != skill_name or not desc:
            errors.append(f"{rel_skill}: invalid name/description frontmatter")
        elif name in seen_names:
            errors.append(f"{rel_skill}: duplicate skill name {name}")
        else:
            seen_names.add(name)

        # Ensure every references/*.md is linked in SKILL.md and matches manifest.json
        ref_dir = skill_dir / "references"
        actual_refs = (
            sorted(ref.relative_to(skill_dir).as_posix() for ref in ref_dir.rglob("*.md"))
            if ref_dir.is_dir()
            else []
        )
        local_targets = set(re.findall(r"\]\(([^)\s#]+)", _strip_code_fences(text)))
        for rel_ref in actual_refs:
            if rel_ref not in local_targets:
                errors.append(f"{rel_skill}: orphan reference file not linked in SKILL.md: {rel_ref}")
        if skill_name in manifest_by_name:
            declared_refs = sorted(manifest_by_name[skill_name].get("references", []))
            if declared_refs != actual_refs:
                errors.append(
                    f"skills/manifest.json {skill_name}: references {declared_refs} != actual {actual_refs}"
                )

    # 4. Relative links, hygiene, and optional cross-repo Jittor URL checks
    for path in sorted(root.rglob("*.md")):
        if ".git" in path.parts:
            continue
        rel = path.relative_to(root).as_posix()
        text = path.read_text(encoding="utf-8")
        prose = _strip_code_fences(text)

        for target in re.findall(r"\]\(([^)\s]+)\)", prose):
            parsed = urlsplit(target)
            if parsed.scheme or not parsed.path:
                continue
            resolved = (path.parent / unquote(parsed.path)).resolve()
            if root not in resolved.parents or not resolved.exists():
                errors.append(f"{rel}: missing or escaping link {target}")

        for lineno, line in enumerate(text.splitlines(), 1):
            for m in PERSONAL_HOME_RE.finditer(line):
                if m.group(1) not in PLACEHOLDER_HOMES:
                    errors.append(f"{rel}:{lineno}: personal home path '/home/{m.group(1)}/'")
            if PRIVATE_MOUNT_RE.search(line):
                errors.append(f"{rel}:{lineno}: private mount path in skill documentation")
            if rel != "AGENTS.md":
                for tok in STALE_TOKENS:
                    if tok in line:
                        errors.append(f"{rel}:{lineno}: stale main-repo path '{tok}'")

        if jittor_root is not None:
            for m in JITTOR_REF_URL_RE.finditer(prose):
                target_path = unquote(m.group(1)).rstrip("/")
                if not (jittor_root / target_path).exists():
                    errors.append(
                        f"{rel}: Jittor/jittor 2.0-refactor link target does not exist: {target_path}"
                    )

    return errors


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--jittor-root",
        type=Path,
        default=None,
        help="Optional local Jittor/jittor checkout path to verify 2.0-refactor URL targets.",
    )
    args = parser.parse_args(argv)
    jittor_root = args.jittor_root.resolve() if args.jittor_root else None
    errors = check(ROOT, jittor_root=jittor_root)
    if errors:
        print("\n".join(errors), file=sys.stderr)
        return 1
    extra = f" + Jittor cross-repo links ({jittor_root})" if jittor_root else ""
    print(f"Skill catalogue, manifest, frontmatter, references, hygiene and links OK{extra}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
