"""Validate skill discovery and local links without third-party dependencies."""
from pathlib import Path
import re
import sys
from urllib.parse import unquote, urlsplit

ROOT = Path(__file__).resolve().parents[1]

def check(root):
    errors = []
    entries = sorted((root / 'skills').glob('*/SKILL.md'))
    actual = {p.relative_to(root).as_posix() for p in entries}
    indexed = set(re.findall(r'\]\((skills/[^)]+/SKILL\.md)\)', (root/'README.md').read_text()))
    if not actual or actual != indexed:
        errors.append('README catalogue differs from actual skills: '+str(actual ^ indexed))
    for path in entries:
        text = path.read_text()
        match = re.match(r'^---\n(.*?)\n---\n', text, re.S)
        if not match:
            errors.append(str(path)+': missing frontmatter')
            continue
        fields = dict(re.findall(r'^(name|description):\s*(.+)$', match[1], re.M))
        if fields.get('name') != path.parent.name or not fields.get('description'):
            errors.append(str(path)+': invalid name/description')
    for path in root.rglob('*.md'):
        for target in re.findall(r'\]\(([^)\s]+)\)',path.read_text()):
            parsed = urlsplit(target)
            if parsed.scheme or not parsed.path:
                continue
            resolved = (path.parent/unquote(parsed.path)).resolve()
            if root.resolve() not in resolved.parents or not resolved.exists():
                errors.append(str(path)+': missing or escaping link '+target)
    return errors

if __name__ == '__main__':
    errors = check(ROOT)
    if errors:
        print('\n'.join(errors), file=sys.stderr)
        raise SystemExit(1)
    print('Skill catalogue, frontmatter and local links OK')
