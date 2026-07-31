"""Export reviewed document text to JSONL for continued pretraining.
This starter exports all text-extracted documents. In production, add a passage
review table and export only human-approved passages.
"""
import json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
processed=ROOT/'corpus'/'02_extracted_pages'; out=ROOT/'corpus'/'04_training_data'/'continued_pretraining.jsonl'
out.parent.mkdir(parents=True, exist_ok=True)
count=0
with out.open('w',encoding='utf-8') as f:
    for item in processed.glob('*.json'):
        data=json.loads(item.read_text(encoding='utf-8'))
        if data['document']['status'] != 'ready_for_review': continue
        for page in data['pages']:
            text=page['text'].strip()
            if len(text) < 100: continue
            f.write(json.dumps({'text':text,'source':data['document']['title'],'page':page['page'],'language':'bpy'},ensure_ascii=False)+'\n')
            count+=1
print(f'Wrote {count} page-level records to {out}')
