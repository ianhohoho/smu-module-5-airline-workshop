from pathlib import Path
import json
root=Path(__file__).resolve().parents[1]
demos=json.loads((root/'authoring/current-demos.json').read_text())
rows=['# Current demo map','', 'All parts belong to the main demo. Start once, complete every part, then finish once.','', '| Day | Demo | Start → finish | Parts |','| --- | --- | --- | --- |']
for d in demos:
    rows.append(f"| {d['day']} | {d['number']} | {d['start']} → {d['end']} | "+' → '.join(p['title'] for p in d['participant']['phases'])+' |')
rows += ['', 'Checkpoints 16, 18 and 20 are prepared starts. The hotel group project is separate and uses Codex + Sites.']
(root/'SESSIONS.md').write_text('\n'.join(rows)+'\n')
print('Updated the current demo map. Instructor guides remain local-only.')
