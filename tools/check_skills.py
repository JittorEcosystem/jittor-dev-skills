"""Validate skill discovery, frontmatter, references, links, and hygiene without third-party dependencies."""

import argparse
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
    root = root.resolve()
    entries = sorted((root / "skills").glob("*/SKILL.md"))
    actual = {p.relative_to(root).as_posix() for p in entries}
    readme_text = (root / "README.md").read_text(encoding="utf-8")
    indexed = set(re.findall(r"\]\((skills/[^)]+/SKILL\.md)\)", readme_text))
    if not actual or actual != indexed:
        errors.append("README catalogue differs from actual skills: " + str(sorted(actual ^ indexed)))

    seen_names = set()
    for path in entries:
        text = path.read_text(encoding="utf-8")
        match = re.match(r"^---\n(.*?)\n---\n", text, re.S)
        if not match:
            errors.append(f"{path.relative_to(root)}: missing YAML frontmatter")
            continue
        fields = dict(re.findall(r"^(name|description):\s*(.+)$", match.group(1), re.M))
        name = (fields.get("name") or "").strip()
        desc = (fields.get("description") or "").strip()
        if name != path.parent.name or not desc:
            errors.append(f"{path.relative_to(root)}: invalid name/description frontmatter")
        elif name in seen_names:
            errors.append(f"{path.relative_to(root)}: duplicate skill name {name}")
        else:
            seen_names.add(name)

        # Ensure every file under skills/<name>/references/ is referenced by its SKILL.md
        ref_dir = path.parent / "references"
        if ref_dir.is_dir():
            local_targets = set(re.findall(r"\]\(([^)\s#]+)", text))
            for ref in sorted(ref_dir.rglob("*.md")):
                rel_ref = ref.relative_to(path.parent).as_posix()
                if rel_ref not in local_targets:
                    errors.append(
                        f"{path.relative_to(root)}: orphan reference file not linked in SKILL.md: {rel_ref}"
                    )

    for path in sorted(root.rglob("*.md")):
        if ".git" in path.parts:
            continue
        rel = path.relative_to(root).as_posix()
        text = path.read_text(encoding="utf-8")
        prose = _strip_code_fences(text)

        # Relative links must exist and stay within repo
        for target in re.findall(r"\]\(([^)\s]+)\)", prose):
            parsed = urlsplit(target)
            if parsed.scheme or not parsed.path:
                continue
            resolved = (path.parent / unquote(parsed.path)).resolve()
            if root not in resolved.parents or not resolved.exists():
                errors.append(f"{rel}: missing or escaping link {target}")

        # Hygiene checks (no personal home paths, private mounts, or retired main-repo paths)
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

        # Optional cross-repo check against a local Jittor/jittor checkout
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
    print(f"Skill catalogue, frontmatter, references, hygiene and links OK{extra}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
