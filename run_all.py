"""Run from anywhere. Build outputs, dashboard and PDFs without network access."""
import os
from pathlib import Path
import hashlib
import json
from src.pipeline import build
from src.experiment import experiment
from src.dashboard import compile_app
from src.report import reports
from src.notebook_data import export_inputs

def main():
    os.chdir(Path(__file__).resolve().parent)
    expected=json.loads(Path('data/checksums.json').read_text())
    for name,sha in expected.items():
        f=Path('data/raw')/name
        if not f.exists():
            raise SystemExit(f'Missing {f}. Put the original v1.1 files in data/raw first.')
        if hashlib.sha256(f.read_bytes()).hexdigest()!=sha:
            raise SystemExit(f'{f} differs from the original v1.1 release. Review the changes before refreshing the report.')
    Path('docs').mkdir(exist_ok=True)
    db=build()
    experiment(db)
    export_inputs(db)
    compile_app(db)
    reports()
    db.close()
    print('Rebuilt outputs and docs')
if __name__=='__main__':
    main()
