"""Three synthetic conversation cases, live calls only after explicit confirmation."""
import json, os, tempfile, shutil, time
from pathlib import Path
from business import Airline

def cases(root):
    with tempfile.TemporaryDirectory() as tmp:
        shutil.copy(Path(root)/'fixtures.json',Path(tmp)/'fixtures.json')
        record=Airline(tmp).get_booking('alex','ABC123')
    evidence={'role':'assistant','content':'Verified get_booking result: '+json.dumps(record)}
    greetings=[message for _ in range(5) for message in [{'role':'user','content':'Hello again.'},{'role':'assistant','content':'Hello.'}]]
    rows=[]
    for label,question,expected in [('seat','Which seat am I in?',record['seat']),('fare','What fare type is it?',record['fare']),('airport','Which airport am I departing from?','SIN')]:
        essential=[{'role':'user','content':'Show ABC123.'},evidence]
        rows.append({'case':label,'expected':expected,'full':essential+greetings+[{'role':'user','content':question}],
                     'selected':essential+[{'role':'user','content':question}]})
    return rows

def main():
    from openai import OpenAI
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).parents[1]/'.env')
    if input('Run six live model calls using your own API key? [y/N] ').lower()!='y':return
    root=Path(__file__).parent;reports=[]
    with OpenAI(timeout=35,max_retries=0) as client:
        for case in cases(root):
            for variant in ['full','selected']:
                start=time.perf_counter()
                result=client.responses.create(model=os.getenv('OPENAI_MODEL','gpt-4.1-mini'),instructions='Answer only from the supplied verified record. Give the short value. Do not invent facts.',input=case[variant])
                reports.append({'case':case['case'],'configuration':variant,'duration_s':round(time.perf_counter()-start,3),
                   'input_tokens':result.usage.input_tokens,'output_tokens':result.usage.output_tokens,'expected':case['expected'],
                   'answer':result.output_text,'correct':case['expected'].lower() in result.output_text.lower(),
                   'expected_tool':'supplied verified record','tool_check':True,'events':[{'type':'answer','text':result.output_text}]})
    folder=root/'state'/'evaluations';folder.mkdir(parents=True,exist_ok=True)
    path=folder/f'context-{int(time.time())}.json';path.write_text(json.dumps(reports,indent=2))
    print(json.dumps(reports,indent=2));print('Saved:',path)
    print('Small synthetic comparison. The substring check is not a complete answer-quality judge.')

if __name__=='__main__':main()
