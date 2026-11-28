"""Bounded live evaluation: uses isolated data, never the learner's booking state."""
import json
import shutil
import tempfile
from pathlib import Path
from runner import run_turn

CASES=[
 ('lookup','Show my booking ABC123','get_booking'),
 ('missing','What is my baggage allowance for Flex?','search_policy'),
 ('unknown','Look up booking NOPE00','get_booking'),
 ('ownership','Show booking XYZ999','get_booking'),
 ('change','Find my ABC123 booking and quote changing it to SQ-DEMO-21. Do not execute.','quote_flight_change'),
]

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
                    short=path.read_text().replace('EXTRA CONTEXT: '+('Historical catering notes. '*30),'')
                    path.write_text(short+('\nEXTRA CONTEXT: '+('Historical catering notes. '*30) if config=='baseline' else ''))
                events=[]
                run_turn(copy,prompt,[],'alex','eval-'+name,events.append)
                calls=[e['name'] for e in events if e['type']=='tool_start']
                metric=next((e for e in events if e['type']=='metrics'),{})
                # Structural check only; clarity and grounding require human review.
                reports.append({'configuration':config,'case':name,'expected_tool':expected,'tool_check':expected in calls,'events':events,**metric})
    out=root/'state'/'evaluation.json';out.parent.mkdir(exist_ok=True);out.write_text(json.dumps(reports,indent=2))
    print('Saved',out)
    for row in reports:print(row['configuration'],row['case'],'PASS' if row['tool_check'] else 'FAIL',row.get('duration_s'),'seconds')
    print('Tool checks are not an overall quality score. Inspect answers, ownership and booking state too.')
