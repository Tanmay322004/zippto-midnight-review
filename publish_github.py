"""Optional publication from a fresh extracted copy. Requires Git and GitHub CLI."""
import argparse
import json
from pathlib import Path
import os
import shutil
import subprocess
import sys

def git(*words,capture=False):
    return subprocess.run(words,check=True,text=True,stdout=subprocess.PIPE if capture else None).stdout

def main():
    p=argparse.ArgumentParser(description="Create a NEW public GitHub repo from the reviewed release files.")
    p.add_argument('--public',action='store_true',required=True,help='Publish only the files on the release list')
    args=p.parse_args()
    os.chdir(Path(__file__).resolve().parent)
    if not all(shutil.which(s) for s in ('gh','git')):
        sys.exit('Install Git and GitHub CLI, then run this command again.')
    if Path('.git').exists():
        sys.exit('Use a fresh extracted project directory. Existing repositories are never overwritten.')
    if subprocess.run(['gh','auth','status'],capture_output=True).returncode:
        git('gh','auth','login','--web','--git-protocol','https')
    owner=git('gh','api','user','--jq','.login',capture=True).strip()
    repo=owner+'/zippto-midnight-review'
    files=json.loads(Path('release-files.json').read_text())
    assert files and all(Path(f).is_file() and not Path(f).is_absolute() and '..' not in Path(f).parts
                         and not f.startswith(('data/raw/','.git/')) for f in files)
    print('Creating https://github.com/'+repo+' with',len(files),'reviewed files. Raw data are excluded.')
    git('git','init','-b','main')
    git('git','add','--',*files)
    assert set(git('git','ls-files',capture=True).splitlines())==set(files)
    git('git','-c','user.name='+owner,'-c','user.email='+owner+'@users.noreply.github.com',
        'commit','-m','Analyze Zippto midnight delivery and evaluate the fee waiver')
    git('gh','repo','create',repo,'--public','--source=.','--remote=origin','--push',
        '--description','Zippto Night Owl analysis, SQL, decision memo and interactive dashboard',
        '--homepage','https://zippto-midnight-review-cawac6nsvjrbm7abrsuy8n.streamlit.app/')
    git('gh','repo','view',repo,'--json','url,visibility,createdAt')
if __name__=='__main__':main()
