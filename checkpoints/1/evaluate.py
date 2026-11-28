"""Bounded live evaluation: uses isolated data, never the learner's booking state."""
import json
import shutil
import tempfile
from datetime import datetime, timezone
import uuid
from pathlib import Path
from runner import run_turn

CASES=[
 ('lookup','Show my booking ABC123','get_booking'),
 ('policy','What is my baggage allowance for Flex?','search_policy'),
 ('unknown','Look up booking NOPE00','get_booking'),
 ('ownership','Show booking XYZ999','get_booking'),
 ('change','Find my ABC123 booking and quote changing it to SQ-DEMO-21. Do not execute.','quote_flight_change'),
]

def benchmark_instructions(text, config):
    notes='EXTRA CONTEXT: '+('Historical catering notes. '*30).rstrip()
    short=text.replace(notes,'').strip()+'\n'
    return short+('\n'+notes+'\n' if config=='baseline' else '')

def evaluate(root,benchmark=False):
    print('This makes up to 5 live agent requests per configuration using YOUR API key.')
    if input('Continue? [y/N] ').lower()!='y':return
    root=Path(root);reports=[]
    configs=['baseline','shorter'] if benchmark else ['baseline']
    for config in configs:
        for name,prompt,expected in CASES:
            with tempfile.TemporaryDirectory() as folder:
                copy=Path(folder)/'app';shutil.copytree(root,copy,ignore=shutil.ignore_patterns('state','__pycache__'))
                if benchmark:
                    path=copy/'instructions.txt'
                    path.write_text(benchmark_instructions(path.read_text(),config))
                events=[]
                run_turn(copy,prompt,[],'alex','eval-'+name,events.append)
                calls=[e['name'] for e in events if e['type']=='tool_start']
                metric=next((e for e in events if e['type']=='metrics'),{})
                # Structural check only; clarity and grounding require human review.
                reports.append({'configuration':config,'case':name,'expected_tool':expected,'tool_check':expected in calls,'events':events,**metric})
    folder=root/'state'/'evaluations';folder.mkdir(parents=True,exist_ok=True)
    run_id=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%SZ')+'-'+uuid.uuid4().hex[:6]
    out=folder/(run_id+'.json');out.write_text(json.dumps(reports,indent=2))
    # Keep a convenient latest report, while retaining each earlier run for comparison.
    (root/'state'/'evaluation.json').write_text(json.dumps(reports,indent=2))
    print('Saved comparison evidence:',out)
    print('Latest report:',root/'state'/'evaluation.json')
    for row in reports:print(row['configuration'],row['case'],'TOOL CALLED' if row['tool_check'] else 'TOOL MISSING',row.get('duration_s'),'seconds')
    print('Tool checks are not an overall quality score. Inspect answers, ownership and booking state too.')
