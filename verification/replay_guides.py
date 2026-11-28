"""Reconstruct every demo from its printed edits without using completed code.

Run: python verification/replay_guides.py
Uses only the standard library. No model calls, credentials, server or git required.
"""
from __future__ import annotations

import argparse
import ast
import json
from pathlib import Path
import re
import shutil
import tempfile


class ReplayError(ValueError):
    pass


def apply_unified_diff(original: str, patch: str) -> str:
    """Apply exact hunk context. Reject drift rather than guessing a fuzzy match."""
    source = original.splitlines()
    lines = patch.splitlines()
    result: list[str] = []
    cursor = 0
    index = 0
    hunks = 0
    while index < len(lines):
        line = lines[index]
        if not line.startswith('@@ '):
            index += 1
            continue
        match = re.match(r'@@ -(\d+)(?:,(\d+))? \+(\d+)(?:,(\d+))? @@', line)
        if not match:
            raise ReplayError('Malformed diff hunk header: ' + line)
        start, old_count, _, new_count = match.groups()
        old_count = int(old_count or 1)
        new_count = int(new_count or 1)
        position = int(start) - (1 if old_count else 0)
        if position < cursor:
            raise ReplayError('Overlapping/out-of-order diff hunks')
        result.extend(source[cursor:position])
        cursor = position
        consumed = produced = 0
        index += 1
        while consumed < old_count or produced < new_count:
            if index >= len(lines):
                raise ReplayError('Truncated diff hunk')
            entry = lines[index]
            index += 1
            if entry.startswith('\\ No newline'):
                continue
            if not entry or entry[0] not in ' +-':
                raise ReplayError('Malformed diff entry: ' + entry)
            prefix, text = entry[0], entry[1:]
            if prefix in ' -':
                if cursor >= len(source) or source[cursor] != text:
                    raise ReplayError(f'Diff context differs at source line {cursor + 1}')
                cursor += 1
                consumed += 1
            if prefix in ' +':
                result.append(text)
                produced += 1
        if consumed != old_count or produced != new_count:
            raise ReplayError('Diff hunk line counts do not match')
        hunks += 1
    if not hunks:
        raise ReplayError('No diff hunks found')
    result.extend(source[cursor:])
    return '\n'.join(result) + '\n'


def replace_assignments(original: str, replacement: str) -> str:
    """Replace only named top-level assignments printed in the guide."""
    proposed = ast.parse(replacement)
    existing = ast.parse(original)
    lines = original.splitlines(keepends=True)
    changes = []
    for item in proposed.body:
        if not isinstance(item, ast.Assign) or len(item.targets) != 1 or not isinstance(item.targets[0], ast.Name):
            raise ReplayError('Focused Python block must contain simple named assignments')
        name = item.targets[0].id
        matches = [node for node in existing.body if isinstance(node, ast.Assign)
                   and any(isinstance(target, ast.Name) and target.id == name for target in node.targets)]
        if len(matches) != 1:
            raise ReplayError(f'Expected one existing assignment for {name}')
        target = matches[0]
        code = ast.get_source_segment(replacement, item)
        changes.append((target.lineno - 1, target.end_lineno, code + '\n'))
    for start, end, code in sorted(changes, reverse=True):
        lines[start:end] = [code]
    return ''.join(lines)


def apply_section(workspace: Path, relative: str, body: str) -> None:
    target = workspace / relative
    if not target.resolve().is_relative_to(workspace.resolve()):
        raise ReplayError('Guide target leaves the working folder')
    blocks = re.findall(r'```([^\n]+)\n(.*?)\n```', body, re.S)
    if relative == 'fixtures.json' and 'Change only its `seats` value' in body:
        match = re.search(r'`id` \*\*([^*]+)\*\*.*?`seats` value from `(\d+)` to `(\d+)`', body, re.S)
        if not match:
            raise ReplayError('Unrecognised focused flight edit')
        flight_id, old_value, new_value = match.groups()
        value = json.loads(target.read_text())
        matches = [row for row in value['flights'] if row['id'] == flight_id]
        if len(matches) != 1 or matches[0]['seats'] != int(old_value):
            raise ReplayError('Flight fixture does not match the guide starting value')
        matches[0]['seats'] = int(new_value)
        target.write_text(json.dumps(value, indent=2) + '\n')
        return
    if len(blocks) != 1:
        raise ReplayError(f'Expected one edit block for {relative}, found {len(blocks)}')
    language, code = blocks[0]
    original = target.read_text() if target.exists() else ''
    if relative == 'config.json' and language == 'json':
        values = json.loads(original)
        changes = json.loads(code)
        if 'checkpoint' in changes or 'title' in changes:
            raise ReplayError('Guide must leave checkpoint metadata at the starting value')
        values.update(changes)
        updated = json.dumps(values, indent=2) + '\n'
    elif language == 'diff':
        updated = apply_unified_diff(original, code)
    elif 'Replace these named assignments' in body and language == 'python':
        updated = replace_assignments(original, code)
    elif relative.endswith('.css') and 'replace only that rule' in body:
        match = re.fullmatch(r'\s*(\.[\w-]+)\s*\{[^}]*\}\s*', code)
        if not match:
            raise ReplayError('Expected one CSS class rule')
        updated, count = re.subn(r'^' + re.escape(match[1]) + r'\s*\{[^}]*\}', lambda _: code.strip(), original, flags=re.M)
        if count != 1:
            raise ReplayError('Expected one existing CSS rule to replace')
    elif 'Replace/create this file' in body:
        updated = code.rstrip() + '\n'
    else:
        raise ReplayError(f'Unrecognised edit instructions for {relative}')
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(updated)


def comparable(path: Path):
    if path.suffix == '.json':
        value = json.loads(path.read_text())
        if path.name == 'config.json':
            value.pop('checkpoint', None)
            value.pop('title', None)
        return value
    try:
        return path.read_text().rstrip()
    except UnicodeDecodeError:
        return path.read_bytes()


def replay(root: Path, guide: Path, temporary: Path) -> dict:
    text = guide.read_text()
    match = re.search(r'Practical session (\d+) · checkpoint (\d+) → (\d+)', text)
    if not match:
        raise ReplayError('Missing practical-session checkpoint metadata')
    session, before, after = map(int, match.groups())
    if session != after or before != after - 1:
        raise ReplayError('Demo must start at X-1 and finish at X')
    workspace = temporary / guide.stem
    shutil.copytree(root / 'checkpoints' / str(before), workspace,
                    ignore=shutil.ignore_patterns('__pycache__', 'state', '*.pyc'))
    sections = re.findall(r'### workspace/([^\n]+)\n(.*?)(?=\n### |\n## |\Z)', text, re.S)
    for relative, body in sections:
        apply_section(workspace, relative.strip(), body)
    for file in workspace.rglob('*.py'):
        ast.parse(file.read_text(), filename=str(file))
    expected = root / 'checkpoints' / str(after)
    skip = {'CHECKPOINT.md'}
    def inventory(folder):
        return {p.relative_to(folder) for p in folder.rglob('*') if p.is_file()
                and '__pycache__' not in p.parts and 'state' not in p.parts
                and p.name not in skip and p.suffix != '.pyc'}
    differences = []
    for relative in sorted(inventory(workspace) | inventory(expected)):
        actual_path, expected_path = workspace / relative, expected / relative
        if not actual_path.exists() or not expected_path.exists():
            differences.append(str(relative) + ': file missing/extra')
        elif comparable(actual_path) != comparable(expected_path):
            differences.append(str(relative))
    if differences:
        raise ReplayError('Undocumented/mismatched changes: ' + ', '.join(differences))
    return {'demo': int(guide.stem), 'start': before, 'finish': after,
            'edit_sections': len(sections), 'status': 'pass'}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--root', type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    root = args.root.resolve()
    guides = sorted((root / 'instructor').glob('[0-9][0-9].md'))
    if not guides:
        raise SystemExit('No numbered instructor guides found')
    reports = []
    failures = []
    with tempfile.TemporaryDirectory(prefix='workshop-guide-replay-') as temp:
        for guide in guides:
            try:
                reports.append(replay(root, guide, Path(temp)))
            except (ReplayError, SyntaxError, ValueError, OSError) as error:
                failures.append(f'{guide.name}: {error}')
    for report in reports:
        print(f"PASS demo {report['demo']:02}: checkpoint {report['start']} -> {report['finish']}; {report['edit_sections']} documented edit sections")
    for failure in failures:
        print('FAIL ' + failure)
    print(f'{len(reports)}/{len(guides)} guides reconstructed without completed-file copying. No live API calls.')
    raise SystemExit(bool(failures))


if __name__ == '__main__':
    main()
