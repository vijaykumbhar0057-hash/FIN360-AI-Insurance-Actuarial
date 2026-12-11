"""FIN360 M9: educational actuarial models. Standard library only."""
from pathlib import Path
from contextlib import closing
import csv, json, math, statistics as st, random, sqlite3, html
ROOT=Path(__file__).resolve().parent

def read(root,name):
    def convert(v):
        if v=='':return None
        try:return float(v)
        except ValueError:return v
    with (Path(root)/'data'/name).open(encoding='utf-8',newline='') as f:return [{k:convert(v) for k,v in r.items()} for r in csv.DictReader(f)]
def quantile(xs,p):
    s=sorted(xs);i=(len(s)-1)*p;j=int(i);return s[j]+(s[min(j+1,len(s)-1)]-s[j])*(i-j)
def close(a,b):return math.isclose(a,b,rel_tol=1e-9,abs_tol=1e-7)
def life(c):
    s=1;out=[]
    for t in range(1,c['life_term']+1):
        q=c['initial_qx']*(1+c['mortality_growth'])**(t-1)
        if not 0<=q<1:raise ValueError('Invalid mortality probability')
        d=s*q;v=(1+c['discount_rate'])**(-t);out.append(dict(year=t,age=c['entry_age']+t-1,qx=q,survival_start=s,death_prob=d,survival_end=s-d,pv_benefit=d*c['sum_assured']*v,pv_premium_factor=s*(1+c['discount_rate'])**(-(t-1))));s-=d
    epv=sum(r['pv_benefit'] for r in out);ann=sum(r['pv_premium_factor'] for r in out);net=epv/ann;gross=(net+c['fixed_expense'])/(1-c['expense_loading']-c['profit_loading']);return out,epv,ann,net,gross

def reserve(tri):
    keys=['d12','d24','d36','d48','d60'];factors=[];rs=[]
    for i,row in enumerate(tri):
        observed=[row[k] for k in keys if row[k] is not None]
        if len(observed)!=len(keys)-i or any(v<=0 for v in observed) or any(a>b for a,b in zip(observed,observed[1:])) or any(row[k] is None for k in keys[:len(observed)]):raise ValueError('Invalid cumulative triangle')
    for j in range(4):
        eligible=[r for r in tri if r[keys[j+1]] is not None];a=sum(r[keys[j]] for r in eligible);b=sum(r[keys[j+1]] for r in eligible);factors.append(dict(age_from=12*(j+1),age_to=12*(j+2),denominator=a,numerator=b,factor=b/a))
    for r in tri:
        n=sum(r[k] is not None for k in keys);paid=r[keys[n-1]];cdf=math.prod(x['factor'] for x in factors[n-1:]);ultimate=paid*cdf;rs.append(dict(accident_year=r['accident_year'],latest_age=12*n,latest_paid=paid,cdf=cdf,ultimate=ultimate,outstanding=ultimate-paid))
    return factors,rs

def xl(loss,ret,limit):return min(max(loss-ret,0),limit)
def poisson(rng,lam):
    # Knuth algorithm for deliberately bounded teaching lambda.
    if not 0<=lam<=100:raise ValueError('Simulation lambda must be 0..100')
    if lam==0:return 0
    L=math.exp(-lam);k=0;p=1
    while p>L:k+=1;p*=rng.random()
    return k-1

def anomalies(seed):
    rng=random.Random(seed+1);records=[]
    for i in range(600):
        limit=rng.choice([50000,100000,200000]);ratio=rng.uniform(.1,.8);delay=rng.randint(1,35);docs=0;dup=0;label=0
        if i>=300 and i%9==0:ratio=rng.uniform(1.05,1.5);label=1
        if i>=300 and i%13==0:docs=1;label=1
        if i>=300 and i%17==0:dup=1;label=1
        # Some legitimate long reporting delays; not injected fraud.
        if i%29==0:delay=70
        records.append(dict(claim_id=f'C{i+1:04d}',split='train' if i<300 else 'validation' if i<450 else 'test',policy_limit=limit,claim_amount=round(ratio*limit,2),amount_ratio=ratio,report_days=delay,missing_docs=docs,duplicate_ref=dup,injected_label=label))
    keys=['amount_ratio','report_days','missing_docs','duplicate_ref'];train=records[:300];means=[st.mean(r[k] for r in train) for k in keys];sd=[st.pstdev(r[k] for r in train) or 1 for k in keys]
    def vector(r):return [(r[k]-m)/s for k,m,s in zip(keys,means,sd)]
    def dist(a,b):return sum((x-y)**2 for x,y in zip(a,b))
    vectors=[vector(r) for r in train];centers=[vectors[i][:] for i in (0,100,200)]
    for _ in range(30):
        groups=[[] for _ in centers]
        for v in vectors:groups[min(range(len(centers)),key=lambda j:dist(v,centers[j]))].append(v)
        centers=[[st.mean(v[k] for v in g) for k in range(len(keys))] if g else centers[j] for j,g in enumerate(groups)]
    for r in records:r['distance']=math.sqrt(min(dist(vector(r),v) for v in centers));r['rule_flag']=int(r['amount_ratio']>1 or r['missing_docs'] or r['duplicate_ref'])
    def metrics(rs,pred):
        tp=sum(r['injected_label']==1 and pred(r) for r in rs);fp=sum(r['injected_label']==0 and pred(r) for r in rs);fn=sum(r['injected_label']==1 and not pred(r) for r in rs);tn=len(rs)-tp-fp-fn;prec=tp/(tp+fp) if tp+fp else 0;rec=tp/(tp+fn) if tp+fn else 0;return dict(tp=tp,fp=fp,fn=fn,tn=tn,precision=prec,recall=rec,f1=2*tp/(2*tp+fp+fn) if 2*tp+fp+fn else 0)
    val=records[300:450];threshold=max(sorted({r['distance'] for r in val}),key=lambda t:metrics(val,lambda r:r['distance']>=t)['f1'])
    for r in records:r['ml_flag']=int(r['distance']>=threshold)
    test=records[450:];result=[dict(method=name,**metrics(test,p)) for name,p in [('K-means distance',lambda r:r['ml_flag']),('Control rules',lambda r:r['rule_flag']),('Never flag',lambda r:False)]]
    return records,result,threshold

def calculate(root=ROOT):
    root=Path(root);c=json.loads((root/'data/config.json').read_text());checks=[]
    def check(name,ok,detail=''):
        if not ok:raise ValueError(name+' failed: '+detail)
        checks.append(dict(check_name=name,status='PASS',detail=detail))
    check('Finite nonnegative assumptions',all(isinstance(v,(int,float)) and math.isfinite(v) and v>=0 for v in c.values()));check('Fixed workbook scope',c['life_term']==20 and c['paths']==3000 and isinstance(c['seed'],int));check('Loadings below one',c['expense_loading']+c['profit_loading']<1);check('Positive capital and benefit',c['required_capital']>0 and c['sum_assured']>0);check('Valid treaty shares',0<=c['quota_share']<1 and 0<=c['ceding_commission']<=1);check('Valid simulation inputs',c['severity_mean']>0 and 0<=c['simulation_exposure']*c['simulation_frequency']<=100)
    hist=read(root,'history.csv');industry=read(root,'industry.csv');sources=read(root,'sources.csv');check('Historical rows',len(hist)==4 and {(r['company'],r['period']) for r in hist}=={(a,b) for a in ['LIC','ICICI Lombard'] for b in ['FY25','FY26']});check('Historical premium and capital',all(r['premium_cr']>0 and r['solvency_ratio']>0 for r in hist));growth=[]
    for name in ['ICICI Lombard','LIC']:
        a,b=sorted((r for r in hist if r['company']==name),key=lambda r:r['period']);growth.append(dict(company=name,premium_growth=b['premium_cr']/a['premium_cr']-1,pat_growth=b['pat_cr']/a['pat_cr']-1,solvency_change=b['solvency_ratio']-a['solvency_ratio']))
    check('Industry penetration bridge',close(industry[0]['value'],industry[1]['value']+industry[2]['value']))
    lt,epv,ann,net,gross=life(c);check('Mortality survival mass',close(sum(r['death_prob'] for r in lt)+lt[-1]['survival_end'],1));check('Net premium equivalence',close(net*ann,epv));check('Gross premium equivalence',close(gross*(1-c['expense_loading']-c['profit_loading']),net+c['fixed_expense']));check('Survival nonincreasing',all(r['survival_end']<=r['survival_start'] for r in lt))
    sensitivity=[]
    for shock in [.75,1,1.25]:
        for rate in [.04,.06,.08]:
            _,_,_,n,g=life(dict(c,initial_qx=c['initial_qx']*shock,discount_rate=rate));sensitivity.append(dict(mortality_multiplier=shock,discount_rate=rate,net_premium=n,gross_premium=g))
    lines=read(root,'lines.csv');check('Line inputs valid',all(r['exposure']>0 and 0<r['claims']<=r['exposure'] and r['earned_premium']>0 and r['incurred']>=0 and r['expenses']>=0 for r in lines))
    for r in lines:
        r.update(frequency=r['claims']/r['exposure'],severity=r['incurred']/r['claims'],pure_premium=r['incurred']/r['exposure'],loss_ratio=r['incurred']/r['earned_premium'],expense_ratio=r['expenses']/r['earned_premium'],combined_ratio=(r['incurred']+r['expenses'])/r['earned_premium'],underwriting_profit=r['earned_premium']-r['incurred']-r['expenses']);check('Frequency severity '+r['line'],close(r['frequency']*r['severity'],r['pure_premium']))
    earned=sum(r['earned_premium'] for r in lines);inc=sum(r['incurred'] for r in lines);ex=sum(r['expenses'] for r in lines);q=c['quota_share'];ceded=earned*q;recover=inc*q;commission=ceded*c['ceding_commission'];retained=earned-ceded;netclaims=inc-recover;netexpenses=ex-commission
    treaties=[dict(treaty='Gross',premium=earned,claims=inc,expenses=ex,profit=earned-inc-ex,combined_ratio=(inc+ex)/earned),dict(treaty='Quota share',premium=retained,claims=netclaims,expenses=netexpenses,profit=retained-netclaims-netexpenses,combined_ratio=(netclaims+netexpenses)/retained)]
    check('Quota-share premium and claims bridge',close(retained+ceded,earned) and close(netclaims+recover,inc));check('Ceding commission bridge',close(netexpenses+commission,ex))
    tri=read(root,'triangle.csv');check('Triangle cohort count',len(tri)==5);fac,rs=reserve(tri);check('Reserve nonnegative',all(r['outstanding']>=0 for r in rs));check('Mature cohort fully developed',close(rs[0]['outstanding'],0));check('Ultimate paid reserve bridge',all(close(r['latest_paid']+r['outstanding'],r['ultimate']) for r in rs));reserve_total=sum(r['outstanding'] for r in rs)
    crop=read(root,'crop.csv');
    for r in crop:
        check('Valid crop inputs '+r['insurance_unit'],r['hectares']>0 and r['scale_per_ha']>0 and all(r[f'y{i}']>0 for i in range(1,8)) and 0<r['indemnity']<=1 and r['actual_yield']>=0 and 0<=r['actuarial_rate']<=1 and 0<=r['farmer_cap']<=1)
        ty=st.mean(sorted(r[f'y{i}'] for i in range(1,8))[-5:])*r['indemnity'];si=r['hectares']*r['scale_per_ha'];premium=si*r['actuarial_rate'];farmer=si*min(r['actuarial_rate'],r['farmer_cap']);claim=si*max(0,1-r['actual_yield']/ty);r.update(threshold_yield=ty,sum_insured=si,total_premium=premium,farmer_premium=farmer,subsidy_proxy=premium-farmer,claim=claim);check('Crop payout bounded '+r['insurance_unit'],0<=claim<=si and close(farmer+r['subsidy_proxy'],premium))
    capital=[]
    for shock in [0,.1,.25,.5]:
        available=c['available_capital']-inc*shock;capital.append(dict(claim_shock=shock,available_capital=available,required_capital=c['required_capital'],solvency_proxy=available/c['required_capital'],buffer_to_1_5=available-1.5*c['required_capital']))
    check('Capital stress monotonic',all(a['solvency_proxy']>=b['solvency_proxy'] for a,b in zip(capital,capital[1:])))
    rng=random.Random(c['seed']);sigma=math.sqrt(math.log1p(c['severity_cv']**2));mu=math.log(c['severity_mean'])-sigma*sigma/2;paths=[];lam=c['simulation_exposure']*c['simulation_frequency'];sim_premium=lam*c['severity_mean']/.7
    for i in range(c['paths']):
        n=poisson(rng,lam);losses=[rng.lognormvariate(mu,sigma) for _ in range(n)];total=sum(losses);recovery=sum(xl(x,c['xl_retention'],c['xl_limit']) for x in losses);paths.append(dict(path=i+1,claim_count=n,gross_loss=total,xl_recovery=recovery,net_loss=total-recovery,gross_cost=total,net_cost=total-recovery+c['xl_premium']))
    check('XOL recovery bounded',all(0<=r['xl_recovery']<=r['gross_loss'] and close(r['gross_loss'],r['net_loss']+r['xl_recovery']) for r in paths));check('Poisson simulated mean',abs(st.mean(r['claim_count'] for r in paths)-lam)<max(.2,lam*.1));check('Claim simulation count',len(paths)==c['paths']);sim=[]
    for name,key in [('Gross','gross_cost'),('XOL incl premium','net_cost')]:
        v=[r[key] for r in paths];p95=quantile(v,.95);p99=quantile(v,.99);sim.append(dict(scenario=name,paths=len(v),mean_cost=st.mean(v),std_cost=st.pstdev(v),p95=p95,p99=p99,tail_mean_99=st.mean(x for x in v if x>=p99),prob_cost_above_premium=sum(x>sim_premium for x in v)/len(v)))
    check('Simulated quantiles ordered',all(r['p95']<=r['p99']<=r['tail_mean_99'] for r in sim));check('Analytic expected compound loss',abs(sim[0]['mean_cost']-lam*c['severity_mean'])<max(1,lam*c['severity_mean']*.12))
    scores,ml,threshold=anomalies(c['seed']);check('Synthetic anomaly split sizes',len(scores)==600 and sum(r['split']=='test' for r in scores)==150);check('Confusion matrix sums',all(sum(r[k] for k in ['tp','tn','fp','fn'])==150 for r in ml));check('Metrics bounded',all(0<=r[k]<=1 for r in ml for k in ['precision','recall','f1']));check('Training rows normal',not any(r['injected_label'] for r in scores[:300]))
    # Separate synthetic insurer financial position; not the regulatory solvency formula.
    bs=[dict(item=k,amount=v) for k,v in [('Investments',30000000),('Cash',5000000),('Receivables',2500000),('Total assets',37500000),('Technical provisions',10000000),('Other liabilities',2500000),('Equity',25000000)]]
    check('Synthetic balance sheet identity',sum(r['amount'] for r in bs[:3])==bs[3]['amount']==sum(r['amount'] for r in bs[4:]))
    pricing=[dict(line=r['line'],pure_premium=r['pure_premium'],expense_loading=c['expense_loading'],profit_loading=c['profit_loading'],loaded_premium=r['pure_premium']/(1-c['expense_loading']-c['profit_loading'])) for r in lines]
    check('General loaded premium equivalence',all(close(r['loaded_premium']*(1-r['expense_loading']-r['profit_loading']),r['pure_premium']) for r in pricing))
    benefits=[]
    for typ,bill,deductible,coinsurance,limit in [('Health',80000,10000,.2,100000),('Motor',210000,5000,.1,150000),('Health below deductible',5000,10000,.2,100000)]:
        payable=min(limit,max(0,bill-deductible)*(1-coinsurance));benefits.append(dict(cover=typ,bill=bill,deductible=deductible,coinsurance=coinsurance,policy_limit=limit,payable=payable,customer_cost=bill-payable));check('Benefit bound '+typ,0<=payable<=min(bill,limit))
    summary=[dict(metric=k,value=v) for k,v in {'life_net':net,'life_gross':gross,'life_epv':epv,'life_annuity':ann,'life_survival':lt[-1]['survival_end'],'reserve_total':reserve_total,'gross_combined':(inc+ex)/earned,'gross_profit':earned-inc-ex,'net_combined':(netclaims+netexpenses)/retained,'solvency_base':capital[0]['solvency_proxy'],'crop_claim':sum(r['claim'] for r in crop),'crop_premium':sum(r['total_premium'] for r in crop),'sim_mean':sim[0]['mean_cost'],'sim_p99':sim[0]['p99'],'xl_p99':sim[1]['p99'],'simulation_premium':sim_premium,'ml_threshold':threshold,'test_records':150,'test_positives':sum(r['injected_label'] for r in scores[450:])}.items()]
    return dict(history=hist,industry=industry,growth=growth,financial_position=bs,pricing=pricing,benefits=benefits,life=lt,life_sensitivity=sensitivity,lines=lines,triangle=tri,factors=fac,reserves=rs,treaties=treaties,crop=crop,capital=capital,simulation=paths,sim_summary=sim,claims=scores,ml_metrics=ml,summary=summary,sources=sources,validation=checks)

def run(root=ROOT):
    root=Path(root);tables=calculate(root);out=root/'output';out.mkdir(exist_ok=True);db=out/'fin360_m9.sqlite'
    # Build in a temporary database, close before replace (Windows compatible).
    tmp=out/'fin360_m9.tmp.sqlite';tmp.unlink(missing_ok=True)
    with closing(sqlite3.connect(tmp)) as con:
        for name,rows in tables.items():
            keys=list(rows[0]);
            with (out/(name+'.csv')).open('w',newline='',encoding='utf-8') as f:w=csv.DictWriter(f,fieldnames=keys);w.writeheader();w.writerows(rows)
            types=['REAL' if all(isinstance(r[k],(int,float)) or r[k] is None for r in rows) and any(isinstance(r[k],(int,float)) for r in rows) else 'TEXT' for k in keys];con.execute(f'CREATE TABLE "{name}" ('+', '.join(f'"{k}" {t}' for k,t in zip(keys,types))+')');con.executemany(f'INSERT INTO "{name}" VALUES ('+','.join('?' for k in keys)+')',[tuple(r[k] for k in keys) for r in rows])
        con.commit()
    tmp.replace(db)
    h=['<!doctype html><html><meta charset="utf-8"><title>FIN360 M9</title><style>body{font:15px system-ui;background:#eef3f8;color:#17334d;margin:32px}h1{color:#0e6170}section{background:white;padding:20px;margin:20px 0;border-radius:10px;overflow:auto}table{border-collapse:collapse;width:100%}td,th{padding:8px;border-bottom:1px solid #ddd;text-align:left}th{background:#17334d;color:white}input{padding:10px;width:300px}nav a{margin:8px;color:#0e6170}</style><h1>FIN360 AI | Insurance & Actuarial Analytics</h1><p>Historical company disclosures and separate synthetic teaching cases. Not actuarial certification or real insurance quotes.</p><input id="q" placeholder="Search sections" oninput="for(const s of document.querySelectorAll(\'section\'))s.hidden=!s.textContent.toLowerCase().includes(this.value.toLowerCase())"><nav>']
    summ={r['metric']:r['value'] for r in tables['summary']}
    h.append('<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px;margin:16px 0">')
    for label,key,scale,unit in [('Annual gross term premium','life_gross',1,'INR'),('Outstanding reserve','reserve_total',100000,'INR lakh'),('Gross combined ratio','gross_combined',.01,'%'),('Crop claim total','crop_claim',1,'INR'),('Gross P99','sim_p99',100000,'INR lakh'),('XOL cost P99','xl_p99',100000,'INR lakh')]:
        h.append(f'<div style="background:#17334d;color:white;border-radius:9px;padding:16px"><small>{label}</small><br><strong style="font-size:24px">{summ[key]/scale:,.2f} {unit}</strong></div>')
    h.append('</div>')
    def bars(title,rows,label,cols):
        maxval=max(r[k] for r in rows for k,_ in cols) or 1;parts=[f'<section><h2>{title}</h2>']
        for r in rows:
            parts.append('<h3>'+html.escape(str(r[label]))+'</h3>')
            for j,(k,desc) in enumerate(cols):
                v=r[k];parts.append(f'<div style="display:flex;align-items:center;gap:10px;margin:7px 0"><span style="width:150px">{desc}</span><div style="flex:1;background:#e5edf5"><div style="height:18px;background:{["#3577a3","#188c82","#d19c45"][j]};width:{v/maxval*100:.3f}%"></div></div><span style="width:120px;text-align:right">{v:,.2f}</span></div>')
        return ''.join(parts)+'</section>'
    h.append(bars('Paid versus ultimate claims | INR',tables['reserves'],'accident_year',[('latest_paid','Paid'),('ultimate','Ultimate')]))
    h.append(bars('Reinsurance cost comparison | INR',tables['sim_summary'],'scenario',[('mean_cost','Mean cost'),('p99','99th percentile')]))
    names=[x for x in tables if x not in ('simulation','claims')];h+=['<a href="#'+n+'">'+n+'</a>' for n in names];h+=['</nav>']
    for n in names:
        rows=tables[n];h.append('<section id="'+n+'"><h2>'+n.replace('_',' ').title()+'</h2><table><tr>'+''.join('<th>'+html.escape(k)+'</th>' for k in rows[0])+'</tr>');h+=['<tr>'+''.join('<td>'+html.escape(f'{v:,.4f}' if isinstance(v,float) else str(v if v is not None else '—'))+'</td>' for v in r.values())+'</tr>' for r in rows];h.append('</table></section>')
    h.append('</html>');(out/'dashboard.html').write_text(''.join(h),encoding='utf-8');print(f'PASS: {len(tables["validation"])} checks | {len(tables)} tables');return tables
if __name__=='__main__':run()
