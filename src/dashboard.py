"""Compile a self-contained interactive dashboard. Publish aggregates only."""
from pathlib import Path
import json
import pandas as pd
from .pipeline import OUT

def compile_app(db):
    # Current release has no unallocated shifts. Stop on a new release with any,
    # because allocating empty shifts to individual arms requires a business rule.
    assert db.sql('SELECT count(*) FROM calendar WHERE orders=0').fetchall()[0][0]==0, 'Check empty shifts before publishing segmented results'
    cube=db.sql(Path('sql/06_dashboard.sql').read_text()).df()
    obj={}
    for row in cube.itertuples(index=False,name=None):
        obj['|'.join(map(str,row[:5]))]=[int(j) if float(j).is_integer() else round(float(j),6) for j in row[5:]]
    data={'cube':obj,'fields':list(cube.columns[5:]),
          'stores':{k:sorted(v.store_id.tolist()) for k,v in db.sql('FROM stores').df().groupby('city')}}
    for f in ['experiment','balance','weekly','novelty','scenarios','forecast','day_overlap','answers','forecast_mae']:
        data[f]=json.loads(pd.read_csv(OUT/(f+'.csv')).to_json(orient='records',double_precision=14))
    root=Path('dashboard')
    page=(root/'index.html').read_text(encoding='utf8').replace('/*STYLE*/',(root/'style.css').read_text(encoding='utf8'))
    page=page.replace('/*APP*/',(root/'app.js').read_text(encoding='utf8'))
    page=page.replace('/*DATA*/',json.dumps(data,ensure_ascii=False,separators=(',',':')).replace('</','<\\/'))
    Path('docs/index.html').write_text(page,encoding='utf8')
    Path('docs/queries.sql').write_text('\n'.join(Path('sql/'+f+'.sql').read_text() for f in ['01_clean','02_economics','03_answers']),encoding='utf8')
    Path('docs/answers.csv').write_bytes((OUT/'answers.csv').read_bytes())
    print(len(cube),'dashboard slices')
