#!/usr/bin/env python3
"""Install or uninstall Jittor development skills by profile into Cursor, Codex, Claude, or a custom directory."""

import argparse
import json
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]
MANIFEST_PATH = ROOT / "skills" / "manifest.json"
MARKER_FILE = ".jittor-dev-skills-managed"

TARGET_DIRS = {
    "cursor": lambda: Path.home() / ".cursor" / "skills",
    "codex": lambda: Path.home() / ".codex" / "skills",
    "claude": lambda: Path.home() / ".claude" / "skills",
}


def load_manifest(root=ROOT):
    return json.loads((root / "skills" / "manifest.json").read_text(encoding="utf-8"))


def select_skills(manifest, profile):
    if profile not in manifest["profiles"]:
        valid = ", ".join(sorted(manifest["profiles"]))
        raise ValueError(f"Unknown profile {profile!r}; choose from: {valid}")
    return [entry["name"] for entry in manifest["skills"] if profile in entry["profiles"]]


def _remove_managed_entry(dst, repo_root):
    if dst.is_symlink():
        target = dst.resolve()
        if repo_root.resolve() in target.parents:
            dst.unlink()
            return True
        raise RuntimeError(f"Refusing to remove symlink not owned by this repo: {dst} -> {target}")
    if dst.is_dir():
        marker = dst / MARKER_FILE
        if marker.is_file():
            shutil.rmtree(dst)
            return True
        raise RuntimeError(f"Refusing to remove unmanaged directory without {MARKER_FILE}: {dst}")
    return False


def install_skills(dest_dir, profile="all", mode="symlink", dry_run=False, root=ROOT):
    manifest = load_manifest(root)
    names = select_skills(manifest, profile)
    dest_dir = Path(dest_dir).expanduser().resolve()
    actions = []
    if not dry_run:
        dest_dir.mkdir(parents=True, exist_ok=True)
    for name in names:
        src = (root / "skills" / name).resolve()
        if not (src / "SKILL.md").is_file():
            raise FileNotFoundError(f"Skill source missing: {src}")
        dst = dest_dir / name
        actions.append((mode, src, dst))
        if dry_run:
            continue
        if dst.exists() or dst.is_symlink():
            _remove_managed_entry(dst, root)
        if mode == "symlink":
            dst.symlink_to(src, target_is_directory=True)
        elif mode == "copy":
            shutil.copytree(src, dst)
            (dst / MARKER_FILE).write_text(f"{name}\n", encoding="utf-8")
        else:
            raise ValueError(f"Unsupported mode: {mode}")
    return actions


def uninstall_skills(dest_dir, profile="all", dry_run=False, root=ROOT):
    manifest = load_manifest(root)
    names = select_skills(manifest, profile)
    dest_dir = Path(dest_dir).expanduser().resolve()
    removed = []
    for name in names:
        dst = dest_dir / name
        if not (dst.exists() or dst.is_symlink()):
            continue
        if dry_run:
            removed.append(dst)
            continue
        if _remove_managed_entry(dst, root):
            removed.append(dst)
    return removed


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--target",
        choices=("cursor", "codex", "claude", "custom"),
        default="cursor",
        help="Agent skills directory preset (default: cursor).",
    )
    parser.add_argument(
        "--dest",
        type=Path,
        default=None,
        help="Destination directory (required when --target custom; overrides preset).",
    )
    parser.add_argument(
        "--profile",
        default="all",
        help="Skill profile from skills/manifest.json: all, core, ecosystem, ascend (default: all).",
    )
    parser.add_argument(
        "--mode",
        choices=("symlink", "copy"),
        default="symlink",
        help="Install via symlinks (default) or managed copies.",
    )
    parser.add_argument("--uninstall", action="store_true", help="Remove managed skills for the profile.")
    parser.add_argument("--dry-run", action="store_true", help="Print planned changes without writing.")
    args = parser.parse_args(argv)

    if args.dest is not None:
        dest = args.dest
    elif args.target == "custom":
        parser.error("--dest is required when --target custom")
    else:
        dest = TARGET_DIRS[args.target]()

    if args.uninstall:
        removed = uninstall_skills(dest, profile=args.profile, dry_run=args.dry_run)
        verb = "Would remove" if args.dry_run else "Removed"
        for path in removed:
            print(f"{verb}: {path}")
        print(f"Done ({len(removed)} skill(s) processed in {dest}).")
        return 0

    actions = install_skills(dest, profile=args.profile, mode=args.mode, dry_run=args.dry_run)
    verb = "Would install" if args.dry_run else "Installed"
    for mode, src, dst in actions:
        print(f"{verb} [{mode}]: {dst} <- {src}")
    print(f"Done ({len(actions)} skill(s) for profile '{args.profile}' in {dest}).")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
