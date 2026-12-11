"""Run locally; only new Module 9 files and launcher catalog entry are written.
Never changes application server code, earlier research modules or Git remotes.
"""
from pathlib import Path
from datetime import datetime
import shutil, json, os, sys, subprocess, argparse, tempfile
import pipeline, build_powerbi, verify_workbook, run_sql
ROOT=Path(__file__).resolve().parent
ENTRY={'dashboard':['FIN360_Module9_Final/output/dashboard.html'],'excel':['FIN360_Module9_Final/FIN360_Module9_Final_Master.xlsx'],'powerbi':['FIN360_Module9_Final/FIN360_Module9_Insurance_Actuarial.pbix','FIN360_PowerBI_Module9/FIN360_Module9_Insurance_Actuarial.pbip'],'guide':['FIN360_Module9_Final/docs/LEARNING_GUIDE.md','FIN360_Module9_Final/README.md'],'repo':'FIN360-AI-Insurance-Actuarial'}
def write_atomic(path,text):
    with tempfile.NamedTemporaryFile(mode='w',encoding='utf-8',dir=path.parent,delete=False) as f:f.write(text);tmp=Path(f.name)
    try:os.replace(tmp,path)
    finally:tmp.unlink(missing_ok=True)
def register(base):
    launcher=base/'FIN360_Launcher';config=launcher/'modules.local.json'
    if not (launcher/'modern_gui.py').is_file():print('SKIP: Modern launcher not installed; use OPEN_DASHBOARD.bat');return False
    old=config.read_text(encoding='utf-8') if config.exists() else '{}';data=json.loads(old)
    if not isinstance(data,dict):raise ValueError('Launcher configuration is not a JSON object')
    # Preserve other registrations exactly. Never silently replace a custom Module 9 entry.
    if '9' in data and data['9']!=ENTRY:print('SKIP: Existing custom Module 9 registration retained. See docs/INSTALL.md.');return False
    if data.get('9')==ENTRY:print('PASS: Module 9 already registered');return True
    backup=base/'FIN360_Launcher_Backups';backup.mkdir(exist_ok=True)
    if config.exists():shutil.copy2(config,backup/('modules_before_m9_'+datetime.now().strftime('%Y%m%d_%H%M%S_%f')+'.json'))
    data['9']=ENTRY;write_atomic(config,json.dumps(data,indent=2)+'\n');print('PASS: Module 9 registered; other launcher entries retained');return True

def prepare_portfolio(root,base,pbi):
    target=base/'GitHub_Portfolio'/'FIN360-AI-Insurance-Actuarial'
    if target.exists() and any(target.iterdir()):print('SKIP: Existing Module 9 portfolio retained');return target
    target.mkdir(parents=True,exist_ok=True)
    for name in ['install.py','pipeline.py','run_sql.py','build_powerbi.py','verify_workbook.py','build_workbook.py','README.md']:
        shutil.copy2(root/name,target/name)
    for name in ['docs','sql','tests']:
        shutil.copytree(root/name,target/name,dirs_exist_ok=True,ignore=shutil.ignore_patterns('__pycache__','*.pyc'))
    # Share templates and report definitions, not raw source CSVs, output datasets, workbooks, DBs or user caches.
    shutil.copytree(root/'powerbi/templates',target/'powerbi/templates',dirs_exist_ok=True)
    for name in ['README.md','measures.dax']:shutil.copy2(root/'powerbi'/name,target/'powerbi'/name)
    shutil.copytree(pbi,target/'powerbi/native_project',dirs_exist_ok=True,ignore=shutil.ignore_patterns('.pbi','*.pbix','cache.abf'))
    # Replace generated absolute connections with standard sample path in public copy.
    bim=target/'powerbi/native_project'/('FIN360_Module9_Insurance_Actuarial.SemanticModel/model.bim');obj=json.loads(bim.read_text())
    for t in obj['model']['tables']:
        t['partitions'][0]['source']['expression'][1]=f'    Source = Csv.Document(File.Contents("C:\\FIN360_AI\\FIN360_Module9_Final\\output\\{t["name"]}.csv"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),'
    bim.write_text(json.dumps(obj,indent=2),encoding='utf-8')
    (target/'.gitignore').write_text('__pycache__/\n*.pyc\n*.sqlite\n*.sqlite-*\n*.xlsx\n*.pbix\n.pbi/\noutput/\ndata/\n*.log\n.env\n',encoding='utf-8')
    (target/'README.md').write_text((target/'README.md').read_text(encoding='utf-8')+'\n## Public portfolio scope\nSource-only research portfolio. Market data, input files, workbook, databases and outputs are deliberately omitted. Run the full local installation package for reproduction. Power BI refresh requires local analytical CSVs.\n',encoding='utf-8')
    (target/'docs/screenshots').mkdir(exist_ok=True);(target/'docs/screenshots/README.md').write_text('Add actual exported Power BI screenshots after checking content and licensing.\n',encoding='utf-8')
    print('PASS: Source-only portfolio prepared');return target

def install(root=ROOT,open_report=False,run_tests=True):
    root=Path(root).resolve();base=root.parent
    verify_workbook.verify(root) # Refuse changed default inputs before regenerating outputs.
    pipeline.run(root)
    if run_tests:subprocess.run([sys.executable,'-m','unittest','discover','-s','tests','-v'],cwd=root,check=True)
    run_sql.run(root)
    pbi=base/'FIN360_PowerBI_Module9'
    if pbi.exists() and any(pbi.iterdir()):
        # existing project might have been edited; use prepared copy only if clearly the same output
        print('Existing Power BI directory retained; verify its contents.');
        if not (pbi/(build_powerbi.NAME+'.pbip')).exists():raise FileExistsError('Existing Power BI directory does not contain expected PBIP')
        source=root/'powerbi/native_project'
        if not source.exists():build_powerbi.build(root,source)
        # Keep user-edited native project untouched; verify its existence only.
    else:build_powerbi.build(root,pbi);source=pbi
    register(base);prepare_portfolio(root,base,source)
    print('PASS: Module 9 local installation completed. No Git upload performed.')
    if open_report and os.name=='nt':
        try:os.startfile(str(pbi/(build_powerbi.NAME+'.pbip')))
        except OSError as exc:print('Open Power BI Desktop manually:',exc)
    return pbi
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--open',action='store_true');args=ap.parse_args();install(open_report=args.open)
