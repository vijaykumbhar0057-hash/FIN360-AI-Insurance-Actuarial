from pathlib import Path
from contextlib import closing
import sqlite3
ROOT=Path(__file__).resolve().parent
def run(root=ROOT):
    root=Path(root);queries=[q.strip() for q in (root/'sql/queries.sql').read_text().split(';') if q.strip()];lines=[]
    with closing(sqlite3.connect(root/'output/fin360_m9.sqlite')) as con:
        for i,q in enumerate(queries,1):
            cur=con.execute(q);lines.extend([f'Report {i}',str([d[0] for d in cur.description])]+[str(r) for r in cur.fetchall()]+[''])
    (root/'output/sql_results.txt').write_text('\n'.join(lines),encoding='utf-8');print(f'PASS: {len(queries)} SQL reports');return len(queries)
if __name__=='__main__':run()
