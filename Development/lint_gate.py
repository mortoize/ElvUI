"""Reject new Lua diagnostics; retain an explicit source-bound adoption baseline.
The baseline covers inherited 7.01 aliases/placeholders and deliberate detached
conversion scopes. Syntax errors and every new diagnostic remain blocking.
"""
from pathlib import Path
from collections import Counter
import subprocess,sys,json,re,hashlib
ROOT=Path(__file__).resolve().parents[1]
def key(path,code,message,line):
 message=re.sub(r"'([A-Za-z_][A-Za-z0-9_]*)'",r'\1',message)
 message=re.sub(r' on line \d+',' on reviewed line',message)
 return (path,code,message,hashlib.sha256(line.strip().encode()).hexdigest())
def main():
 command=sys.argv[1:]+['--formatter','plain','--codes','--ranges','--no-color']
 p=subprocess.run(command,cwd=ROOT,capture_output=True,encoding='utf-8')
 text=p.stdout+'\n'+p.stderr
 baseline=json.loads((ROOT/'Development/lint-baseline.json').read_text('utf-8'))
 allowed=Counter(tuple(item['key']) for item in baseline['diagnostics'])
 actual=Counter();errors=[];rows=0
 for match in re.finditer(r'([^\n:]+\.lua):(\d+):(\d+)(?:-\d+)?:\s*\(([WE]?\d+)\)\s*([^\n]+)',text):
  name,number,column,code,message=match.groups();name=name.strip().replace('\\','/').removeprefix('./')
  if name.startswith(str(ROOT).replace('\\','/')+'/'):name=name[len(str(ROOT))+1:]
  source=ROOT/name;assert source.resolve().is_relative_to(ROOT.resolve())
  line=source.read_text('utf-8-sig').splitlines()[int(number)-1]
  k=key(name,code.removeprefix('W'),message,line);actual[k]+=1;rows+=1
  if code.startswith('E'):errors.append(match.group())
 new=actual-allowed
 if p.returncode not in [0,1]or errors or new or(p.returncode and not rows):
  print(text);print('New diagnostics:',list(new.elements()));raise SystemExit(1)
 report={'passed':True,'diagnostics':rows,'baseline_entries':sum(allowed.values()),'new_diagnostics':0,'syntax_errors':0,'baseline_source_commit':baseline['source_commit']}
 out=ROOT/'dist';out.mkdir(exist_ok=True);(out/'lint-results.json').write_text(json.dumps(report,indent=2)+'\n',encoding='utf-8')
 print(json.dumps(report))
if __name__=='__main__':main()
