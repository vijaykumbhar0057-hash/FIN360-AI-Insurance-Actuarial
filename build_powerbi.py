"""Generate a native PBIP using the same PBIR / model.bim structure as Module 4.
Native rendering and DAX refresh must be checked in Power BI Desktop on Windows.
"""
from pathlib import Path, PureWindowsPath
import json,uuid,copy,math,sys
import pipeline
ROOT=Path(__file__).resolve().parent
NAME='FIN360_Module9_Insurance_Actuarial'
def build(root=ROOT,target=None,windows_root=None):
    root=Path(root);target=Path(target or root/'powerbi/native_project');templates=root/'powerbi/templates';tables=pipeline.calculate(root)
    def load(n):return json.loads((templates/n).read_text(encoding='utf-8'))
    def write(p,d):p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(d,indent=2,ensure_ascii=False),encoding='utf-8')
    def uid(key):return uuid.uuid5(uuid.NAMESPACE_URL,'fin360-m9/'+key).hex[:20]
    def tag(key):return str(uuid.uuid5(uuid.NAMESPACE_URL,'fin360-m9/'+key))
    def fmt(k):
        return '0.00%' if k in {'target_weight','assumed_return','equity_return','portfolio_return','drawdown','inflation','funded_ratio','fund_return','benchmark_return','tracking_difference','ter','fund_yield','benchmark_yield','after_weight','success_rate','observed_share','expected_share','precision','recall','f1','accuracy','pat_margin','combined_ratio','expense_ratio','loss_ratio','frequency','premium_growth','pat_growth','vnb_margin','persistency13','persistency61','qx','survival_start','survival_end','death_prob','mortality_multiplier','discount_rate','claim_shock','indemnity','actuarial_rate','farmer_cap','prob_cost_above_premium','expense_loading','profit_loading','coinsurance'} else '#,##0.00;(#,##0.00);-'
    model=load('model.json');model['name']=NAME;model['model']['tables']=[];byname={}
    for name,rows in tables.items():
        keys=list(rows[0]);cols=[];mtypes=[];quoted=[];numeric=[]
        for k in keys:
            values=[r[k] for r in rows if r[k] is not None];numeric_col=bool(values) and all(isinstance(v,(int,float)) for v in values)
            dtype='double' if numeric_col else 'string';typ='type number' if numeric_col else 'type text'
            if k in {'month'} and not numeric_col:dtype='dateTime';typ='type date'
            cc=dict(name=k,dataType=dtype,sourceColumn=k,summarizeBy='none',lineageTag=tag(name+'/'+k))
            if dtype=='double':cc['formatString']=fmt(k)
            if dtype=='dateTime':cc['formatString']='yyyy-MM-dd'
            cols.append(cc);mtypes.append('{"'+k+'", '+typ+'}');quoted.append('"'+k+'"');
            if dtype!='string':numeric.append('"'+k+'"')
        path=str(PureWindowsPath(windows_root)/'output'/(name+'.csv')) if windows_root else str((root/'output'/(name+'.csv')).resolve())
        path=path.replace('"','""')
        expr=['let',f'    Source = Csv.Document(File.Contents("{path}"), [Delimiter=",", Encoding=65001, QuoteStyle=QuoteStyle.Csv]),','    Headers = Table.PromoteHeaders(Source, [PromoteAllScalars=true]),','    Nulls = Table.ReplaceValue(Headers, "", null, Replacer.ReplaceValue, {'+', '.join(numeric)+'}),','    Typed = Table.TransformColumnTypes(Nulls, {'+', '.join(mtypes)+'}, "en-US"),','    Selected = Table.SelectColumns(Typed, {'+', '.join(quoted)+'})','in','    Selected']
        td=dict(name=name,lineageTag=tag(name),columns=cols,measures=[],partitions=[dict(name=name,mode='import',source=dict(type='m',expression=expr))]);model['model']['tables'].append(td);byname[name]=td
    def measure(t,n,e,fs):
        n='M9 '+n
        if n not in [m['name'] for m in byname[t]['measures']]:byname[t]['measures'].append(dict(name=n,expression=e,formatString=fs,lineageTag=tag(t+'/'+n)))
        return (t,n,'Measure')
    model['model']['annotations'][0]['value']=json.dumps(list(tables))
    def metric(k,title,fs='#,##0.00'):
        return measure('summary',title,f'CALCULATE(MAX(\'summary\'[value]), \'summary\'[metric] = "{k}")',fs)
    def m(t,k,title=None):return measure(t,title or k.replace('_',' ').title(),f'SELECTEDVALUE(\'{t}\'[{k}])',fmt(k))
    def field(t,k):return (t,k,'Column')
    def project(q):
        t,k,kind=q;return dict(field={kind:dict(Expression=dict(SourceRef=dict(Entity=t)),Property=k)},queryRef=t+'.'+k,nativeQueryRef=k)
    rep=target/(NAME+'.Report');sem=target/(NAME+'.SemanticModel');pages=rep/'definition/pages';order=[];vis_count=0
    def page(num,title,cards,graphs,tab):
        nonlocal vis_count
        pid=uid('page'+str(num));order.append(pid);d=load('page.json');d.update(name=pid,displayName=f'{num:02} | {title}');write(pages/pid/'page.json',d)
        def add(kind,title,state,x,y,w,h,sort=None):
            nonlocal vis_count
            vis_count+=1;vid=uid('visual'+str(vis_count));v=load(kind+'.json');v['name']=vid;v['position']=dict(x=x,y=y,z=vis_count*1000,width=w,height=h,tabOrder=vis_count*1000);query={'queryState':{role:{'projections':[project(q) for q in fields]} for role,fields in state.items()}}
            if sort:query['sortDefinition']={'sort':[{'field':project(sort)['field'],'direction':'Ascending'}]}
            v['visual']['query']=query;v['visual']['visualContainerObjects']['title'][0]['properties']['text']['expr']['Literal']['Value']="'"+title.replace("'","''")+"'";write(pages/pid/'visuals'/vid/'visual.json',v)
        for i,(title,q) in enumerate(cards):
            w=1240/len(cards);add('card',title,{'Values':[q]},20+i*w,12,w-8,100)
        top=125 if cards else 12
        for i,(kind,title,category,ys) in enumerate(graphs):
            w=1240/len(graphs);add(kind,title,{'Category':[category],'Y':ys},20+i*w,top,w-12,325,category)
        start=top+340 if graphs else top
        for i,(title,t,keys) in enumerate(tab):
            w=1240/len(tab);add('tableEx',title,{'Values':[field(t,k) for k in keys]},20+i*w,start,w-12,700-start)
    chk=measure('validation','Checks',"COUNTROWS('validation')",'0');passed=measure('validation','Passed checks','CALCULATE(COUNTROWS(\'validation\'), \'validation\'[status] = "PASS")','0');failed=measure('validation','Failed checks','[M9 Checks] - [M9 Passed checks]','0')
    page(1,'General insurance historical results',[],[('clusteredColumnChart','Lombard premium by year | INR crore',field('history','period'),[measure('history','Lombard premium','CALCULATE(MAX(\'history\'[premium_cr]), \'history\'[company] = "ICICI Lombard")','#,##0.00')]),('clusteredColumnChart','Lombard combined ratio',field('history','period'),[measure('history','Lombard combined','CALCULATE(MAX(\'history\'[combined_ratio]), \'history\'[company] = "ICICI Lombard")','0.00%')])],[('Company public disclosures; separate accounting bases','history',['company','period','premium_cr','pat_cr','combined_ratio','solvency_ratio','basis'])])
    page(2,'Life insurance and industry',[],[('clusteredColumnChart','LIC premium | INR crore',field('history','period'),[measure('history','LIC premium','CALCULATE(MAX(\'history\'[premium_cr]), \'history\'[company] = "LIC")','#,##0')]),('clusteredColumnChart','LIC VNB | INR crore',field('history','period'),[measure('history','LIC VNB','CALCULATE(MAX(\'history\'[vnb_cr]), \'history\'[company] = "LIC")','#,##0')])],[('Indian insurance industry FY25; mixed units','industry',['metric','value','unit']),('Reported life metrics; other rows blank','history',['company','period','vnb_cr','vnb_margin','persistency13','persistency61'])])
    page(3,'Mortality and term premium',[('Net annual premium | INR',metric('life_net','Life net premium')),('Gross annual premium | INR',metric('life_gross','Life gross premium')),('20-year survival',metric('life_survival','Life survival','0.00%'))],[('lineChart','Synthetic mortality probability by age',field('life','age'),[m('life','qx','Mortality qx')]),('lineChart','Survival probability',field('life','age'),[m('life','survival_end','Survival end')])],[('Pricing sensitivity; independent scenarios','life_sensitivity',['mortality_multiplier','discount_rate','net_premium','gross_premium'])])
    page(4,'Claims frequency severity and pricing',[],[('clusteredColumnChart','Frequency by business line',field('lines','line'),[m('lines','frequency','Claim frequency')]),('clusteredColumnChart','Pure and loaded premium | INR',field('pricing','line'),[m('pricing','pure_premium','Pure premium'),m('pricing','loaded_premium','Loaded premium')])],[('Synthetic portfolio experience','lines',['line','exposure','claims','incurred','severity','pure_premium']),('Deductible and coinsurance examples','benefits',['cover','bill','deductible','coinsurance','policy_limit','payable'])])
    page(5,'Paid claims chain ladder',[('Total outstanding reserve | INR',metric('reserve_total','Outstanding reserve'))],[('clusteredColumnChart','Paid and ultimate claims | INR',field('reserves','accident_year'),[m('reserves','latest_paid','Latest paid'),m('reserves','ultimate','Ultimate claims')])],[('Observed paid triangle','triangle',['accident_year','d12','d24','d36','d48','d60']),('Volume-weighted factors','factors',['age_from','age_to','factor'])])
    page(6,'Underwriting and insurance ratios',[('Gross combined ratio',metric('gross_combined','Gross combined','0.00%')),('Gross underwriting profit | INR',metric('gross_profit','Gross underwriting profit'))],[('clusteredColumnChart','Loss expense combined ratios',field('lines','line'),[m('lines','loss_ratio','Line loss ratio'),m('lines','expense_ratio','Line expense ratio'),m('lines','combined_ratio','Line combined ratio')])],[('Synthetic underwriting results','lines',['line','earned_premium','incurred','expenses','underwriting_profit']),('Separate synthetic balance sheet','financial_position',['item','amount'])])
    page(7,'Solvency stress and capital',[('Base solvency proxy',metric('solvency_base','Base solvency','0.00"x"'))],[('lineChart','Capital proxy under incurred-claim shocks',field('capital','claim_shock'),[m('capital','solvency_proxy','Solvency stress')])],[('Stress scenarios; not regulatory capital computation','capital',['claim_shock','available_capital','required_capital','solvency_proxy','buffer_to_1_5'])])
    page(8,'Reinsurance and risk transfer',[('Net combined ratio',metric('net_combined','Net combined','0.00%'))],[('clusteredColumnChart','Gross vs quota share | INR',field('treaties','treaty'),[m('treaties','premium','Treaty premium'),m('treaties','claims','Treaty claims'),m('treaties','profit','Treaty profit')])],[('Illustrative quota share; ceding commission included','treaties',['treaty','premium','claims','expenses','profit','combined_ratio'])])
    page(9,'Crop insurance and PMFBY mechanics',[('Synthetic crop claims | INR',metric('crop_claim','Crop claim total')),('Synthetic gross crop premium | INR',metric('crop_premium','Crop premium total'))],[('clusteredColumnChart','Area yield claim | INR',field('crop','crop'),[m('crop','claim','Crop claim'),m('crop','farmer_premium','Farmer premium'),m('crop','subsidy_proxy','Subsidy proxy')])],[('Illustrative yields and notified-area formula','crop',['insurance_unit','crop','season','threshold_yield','actual_yield','sum_insured','claim'])])
    page(10,'Monte Carlo compound loss and XOL',[('Gross 99th percentile | INR',metric('sim_p99','Gross P99')),('XOL cost 99th percentile | INR',metric('xl_p99','XOL P99'))],[('clusteredColumnChart','Simulated mean and tail cost | INR',field('sim_summary','scenario'),[m('sim_summary','mean_cost','Mean cost'),m('sim_summary','p99','Tail cost P99')])],[('3,000 paired paths; hypothetical frequency and severity','sim_summary',['scenario','paths','mean_cost','p95','p99','tail_mean_99','prob_cost_above_premium'])])
    page(11,'Claims anomaly research',[('Holdout records',metric('test_records','Test records','0')),('Injected positives',metric('test_positives','Test positives','0'))],[('clusteredColumnChart','Synthetic holdout metrics',field('ml_metrics','method'),[m('ml_metrics','precision','Precision'),m('ml_metrics','recall','Recall'),m('ml_metrics','f1','F1')])],[('Confusion matrices; no real fraud labels','ml_metrics',['method','tp','fp','fn','tn','precision','recall','f1'])])
    page(12,'Validation and provenance',[('Checks',chk),('Passed',passed),('Failed',failed)],[],[('Implementation checks','validation',['check_name','status','detail']),('Data source register','sources',['source_id','scope','url'])])
    d=load('project.json');d['artifacts'][0]['report']['path']=NAME+'.Report';write(target/(NAME+'.pbip'),d)
    d=load('definition.pbir');d['datasetReference']['byPath']['path']='../'+NAME+'.SemanticModel';write(rep/'definition.pbir',d)
    write(rep/'definition/report.json',load('report.json'));write(rep/'definition/version.json',load('version.json'));d=load('pages.json');d.update(pageOrder=order,activePageName=order[0]);write(pages/'pages.json',d);write(sem/'definition.pbism',load('definition.pbism'));write(sem/'model.bim',model)
    # Case-insensitive namespace test: protect against the Module 4 column/measure collision.
    colnames={c['name'].casefold() for t in byname.values() for c in t['columns']}
    measures=[m['name'].casefold() for t in byname.values() for m in t['measures']]
    assert len(measures)==len(set(measures)), 'Duplicate measure names'
    assert not colnames.intersection(measures), 'Column/measure collision'
    # field and position structural verification
    for path in pages.glob('*/visuals/*/visual.json'):
        v=json.loads(path.read_text());pos=v['position'];assert pos['x']+pos['width']<=1280 and pos['y']+pos['height']<=720
        for role in v['visual']['query']['queryState'].values():
            for pr in role['projections']:
                kind,obj=next(iter(pr['field'].items()));t=obj['Expression']['SourceRef']['Entity'];assert obj['Property'] in [a['name'] for a in byname[t]['measures' if kind=='Measure' else 'columns']]
    total=sum(len(t['measures']) for t in byname.values());print(f'PASS: PBIP structural checks | {len(order)} pages | {vis_count} visuals | {len(byname)} tables | {total} measures');return dict(pages=len(order),visuals=vis_count,tables=len(byname),measures=total)
if __name__=='__main__':build(windows_root=r'C:\FIN360_AI\FIN360_Module9_Final')
