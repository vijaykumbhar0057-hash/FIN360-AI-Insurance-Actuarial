"""Development-only Excel exporter; runtime verifies bundled cached workbook."""
from artifact_tool import Workbook, SpreadsheetFile
from pathlib import Path
import pipeline,json,hashlib
ROOT=Path(__file__).resolve().parent

def build(root=ROOT):
    root=Path(root);data=pipeline.calculate(root);config=json.loads((root/'data/config.json').read_text());wb=Workbook.create();checks=[]
    num='#,##0.00;[Red](#,##0.00);"-"';pct='0.00%;[Red](0.00%);"-"';integer='#,##0;[Red](#,##0);"-"'
    def col(i):
        s='';i+=1
        while i:i,r=divmod(i-1,26);s=chr(65+r)+s
        return s
    def sheet(name,headers,body,widths=None):
        sh=wb.worksheets.add(name);last=col(len(headers)-1);end=len(body)+1;sh.get_range(f'A1:{last}1').values=[headers];sh.get_range(f'A1:{last}1').format={'fill':'#17334D','font':{'bold':True,'color':'#FFFFFF'},'row_height':32,'wrap_text':True}
        if body:sh.get_range(f'A2:{last}{end}').values=body;sh.get_range(f'A2:{last}{end}').format.font.color='#174C9C';sh.get_range(f'A2:{last}{end}').set_number_format(num)
        sh.get_range(f'A1:{last}{max(2,end)}').format.column_width=19;sh.freeze_panes.freeze_rows(1)
        for k,v in (widths or {}).items():sh.get_range(f'{k}:{k}').format.column_width=v
        return sh
    def raw(name,table,widths=None):
        rs=data[table];sh=sheet(name,list(rs[0]),[list(r.values()) for r in rs],widths)
        for i,k in enumerate(rs[0]):
            if k in {'frequency','loss_ratio','expense_ratio','combined_ratio','premium_growth','pat_growth','vnb_margin','persistency13','persistency61','qx','survival_start','survival_end','death_prob','discount_rate','claim_shock','indemnity','actuarial_rate','farmer_cap','prob_cost_above_premium','expense_loading','profit_loading','coinsurance','precision','recall','f1'}:sh.get_range(f'{col(i)}2:{col(i)}{len(rs)+1}').set_number_format(pct)
        return sh
    def f(sh,cell,formula,expect,fmt=None):
        r=sh.get_range(cell);r.formulas=[[formula]];r.format.font.color='#008000' if '!' in formula else '#000000';r.set_number_format(fmt or num);checks.append([sh.name,cell,float(expect)])
    summ={r['metric']:r['value'] for r in data['summary']};dash=sheet('Dashboard',['FIN360 M9 | Insurance analytics','Value','Basis / unit'],[[label,None,scope] for label,scope in [('Annual term net premium','INR; illustrative'),('Annual term gross premium','INR; illustrative'),('Survival at 20 years','Synthetic mortality'),('Paid-claims outstanding reserve','INR; separate synthetic triangle'),('Gross combined ratio','Synthetic; common earned denominator'),('Gross underwriting result','INR; synthetic'),('Net quota share combined','Synthetic; commission included'),('Base solvency proxy','Times; not regulatory'),('Crop claims total','INR; synthetic area yields'),('Crop total premium','INR; synthetic'),('Gross loss P99','INR; simulated snapshot'),('XOL cost P99','INR; simulated incl premium'),('K-means holdout F1','Synthetic only')]],{'A':37,'B':22,'C':49})
    sheet('Start',['Stage','Scope'],[[1,'Historical insurer metrics and industry data: published; do not combine company premium bases.'],[2,'Life, health and motor benefit examples; no real product quotes.'],[3,'Separate fictional insurance financial position and underwriting results.'],[4,'Synthetic qx rates and survival; annual death benefit at year end.'],[5,'Level premiums paid in advance while alive; no lapse or tax.'],[6,'Observed synthetic claims / exposure; loaded premiums are illustrative.'],[7,'Paid cumulative triangle; volume-weighted factors; tail fixed at 1.'],[8,'Loss and expense ratios use earned premium in synthetic case.'],[9,'Quota share and per-claim XOL; solvency proxy holds required capital fixed.'],[10,'PMFBY area-yield teaching cases; not actual claim entitlements.'],[11,'Simulation and ML sheets are frozen Python outputs; compare control rules.'],[12,'Excel formulas recalculate independent schedules only; no automatic Python sync.']],{'A':13,'B':100})
    inp=sheet('Inputs',['Assumption','Value','Basis'],[[k,v,'Hypothetical teaching input'] for k,v in config.items()],{'A':33,'B':22,'C':32});ir={k:i for i,k in enumerate(config,2)};I=lambda k:f'Inputs!$B${ir[k]}'
    inp.get_range(f'B2:B{len(config)+1}').format.fill='#FFF2CC'
    for k in ['initial_qx','mortality_growth','discount_rate','expense_loading','profit_loading','quota_share','ceding_commission','simulation_frequency']:inp.get_range(f'B{ir[k]}').set_number_format(pct)
    # Source URLs in the historical input sheets as well as the full register.
    urls={r['source_id']:r['url'] for r in data['sources']}
    hs=sheet('Historical',list(data['history'][0])+['source_url'],[list(r.values())+[urls[r['source_id']]] for r in data['history']],{'A':24,'N':45,'O':60});
    for x in 'FIJKL':hs.get_range(f'{x}2:{x}5').set_number_format(pct)
    hs.get_range('J2:J5').set_number_format(pct)
    industry=sheet('Industry',list(data['industry'][0])+['source_url'],[list(r.values())+[urls[r['source_id']]] for r in data['industry']],{'B':30,'D':28,'F':60});industry.get_range('C2:C4').set_number_format(pct)
    growth=raw('Growth','growth',{'A':25});
    for i,r in enumerate(data['growth'],2):
        a=2 if i==2 else 4;b=a+1
        f(growth,f'B{i}',f'=Historical!C{b}/Historical!C{a}-1',r['premium_growth'],pct);f(growth,f'C{i}',f'=Historical!E{b}/Historical!E{a}-1',r['pat_growth'],pct);f(growth,f'D{i}',f'=Historical!G{b}-Historical!G{a}',r['solvency_change'])
    raw('FinancialPosition','financial_position',{'A':32});fin=wb.worksheets.get_item('FinancialPosition');f(fin,'B5','=SUM(B2:B4)',37500000);f(fin,'B8','=B5-SUM(B6:B7)',25000000)
    lf=raw('Mortality','life')
    for i,r in enumerate(data['life'],2):
        for l,form,key,fmt in [('B',f'={I("entry_age")}+A{i}-1','age',integer),('C',f'={I("initial_qx")}*(1+{I("mortality_growth")})^(A{i}-1)','qx',pct),('D','=1' if i==2 else f'=F{i-1}','survival_start',pct),('E',f'=C{i}*D{i}','death_prob',pct),('F',f'=D{i}-E{i}','survival_end',pct),('G',f'=E{i}*{I("sum_assured")}/(1+{I("discount_rate")})^A{i}','pv_benefit',num),('H',f'=D{i}/(1+{I("discount_rate")})^(A{i}-1)','pv_premium_factor',num)]:f(lf,f'{l}{i}',form,r[key],fmt)
    pr=sheet('LifePricing',['Metric','Value','Meaning'],[['PV benefits',None,'INR'],['Annuity due factor',None,'Premium payment probability x discount'],['Net level annual premium',None,'INR'],['Gross annual premium',None,'INR'],['Survival at end',None,'Fraction'],['Death + survival check',None,'Must be 1']],{'A':34,'B':23,'C':47})
    for cell,form,key,fmt in [('B2','=SUM(Mortality!G2:G21)','life_epv',num),('B3','=SUM(Mortality!H2:H21)','life_annuity',num),('B4','=B2/B3','life_net',num),('B5',f'=(B4+{I("fixed_expense")})/(1-{I("expense_loading")}-{I("profit_loading")})','life_gross',num),('B6','=Mortality!F21','life_survival',pct)]:f(pr,cell,form,summ[key],fmt)
    f(pr,'B7','=SUM(Mortality!E2:E21)+B6',1)
    raw('LifeSensitivity','life_sensitivity')
    ls=raw('GeneralLines','lines',{'A':20})
    for i,r in enumerate(data['lines'],2):
        for l,form,key,fmt in [('G',f'=C{i}/B{i}','frequency',pct),('H',f'=D{i}/C{i}','severity',num),('I',f'=G{i}*H{i}','pure_premium',num),('J',f'=D{i}/E{i}','loss_ratio',pct),('K',f'=F{i}/E{i}','expense_ratio',pct),('L',f'=J{i}+K{i}','combined_ratio',pct),('M',f'=E{i}-D{i}-F{i}','underwriting_profit',num)]:f(ls,f'{l}{i}',form,r[key],fmt)
    gp=raw('GeneralPricing','pricing');
    for i,r in enumerate(data['pricing'],2):
        for l,form,key,fmt in [('B',f'=GeneralLines!I{i}','pure_premium',num),('C',f'={I("expense_loading")}','expense_loading',pct),('D',f'={I("profit_loading")}','profit_loading',pct),('E',f'=B{i}/(1-C{i}-D{i})','loaded_premium',num)]:f(gp,f'{l}{i}',form,r[key],fmt)
    be=raw('Benefits','benefits',{'A':30})
    for i,r in enumerate(data['benefits'],2):f(be,f'F{i}',f'=MIN(E{i},MAX(0,B{i}-C{i})*(1-D{i}))',r['payable']);f(be,f'G{i}',f'=B{i}-F{i}',r['customer_cost'])
    raw('Triangle','triangle');fa=raw('Factors','factors')
    for j,r in enumerate(data['factors']):
        i=j+2;a=col(j+1);b=col(j+2);end=5-j
        f(fa,f'C{i}',f'=SUM(Triangle!{a}2:{a}{end})',r['denominator']);f(fa,f'D{i}',f'=SUM(Triangle!{b}2:{b}{end})',r['numerator']);f(fa,f'E{i}',f'=D{i}/C{i}',r['factor'],'0.000000')
    re=raw('Reserves','reserves')
    for i,r in enumerate(data['reserves'],2):
        f(re,f'C{i}',f'=Triangle!{col(7-i)}{i}',r['latest_paid']);f(re,f'D{i}','=1' if i==2 else f'=PRODUCT(Factors!E{8-i}:E5)',r['cdf'],'0.000000');f(re,f'E{i}',f'=C{i}*D{i}',r['ultimate']);f(re,f'F{i}',f'=E{i}-C{i}',r['outstanding'])
    re.get_range('A8').values=[['Total reserve']];f(re,'F8','=SUM(F2:F6)',summ['reserve_total'])
    tr=raw('Treaties','treaties',{'A':22})
    for i,r in enumerate(data['treaties'],2):
        for l,formula,k in [('B','=SUM(GeneralLines!E2:E4)' if i==2 else f'=B2*(1-{I("quota_share")})','premium'),('C','=SUM(GeneralLines!D2:D4)' if i==2 else f'=C2*(1-{I("quota_share")})','claims'),('D','=SUM(GeneralLines!F2:F4)' if i==2 else f'=D2-B2*{I("quota_share")}*{I("ceding_commission")}','expenses'),('E',f'=B{i}-C{i}-D{i}','profit'),('F',f'=(C{i}+D{i})/B{i}','combined_ratio')]:f(tr,f'{l}{i}',formula,r[k],pct if l=='F' else num)
    ca=raw('Capital','capital')
    for i,r in enumerate(data['capital'],2):
        for l,formula,k in [('B',f'={I("available_capital")}-Treaties!C2*A{i}','available_capital'),('C',f'={I("required_capital")}','required_capital'),('D',f'=B{i}/C{i}','solvency_proxy'),('E',f'=B{i}-1.5*C{i}','buffer_to_1_5')]:f(ca,f'{l}{i}',formula,r[k])
    cr=raw('Crop','crop',{'A':20,'B':19});
    for i,r in enumerate(data['crop'],2):
        for l,formula,k in [('Q',f'=(SUM(F{i}:L{i})-SMALL(F{i}:L{i},1)-SMALL(F{i}:L{i},2))/5*M{i}','threshold_yield'),('R',f'=D{i}*E{i}','sum_insured'),('S',f'=R{i}*O{i}','total_premium'),('T',f'=R{i}*MIN(O{i},P{i})','farmer_premium'),('U',f'=S{i}-T{i}','subsidy_proxy'),('V',f'=R{i}*MAX(0,1-N{i}/Q{i})','claim')]:f(cr,f'{l}{i}',formula,r[k])
    # Stochastic and ML results are frozen outputs from Python (not spreadsheet recalculations).
    raw('SimulationSummary','sim_summary',{'A':24});raw('SimulationPaths','simulation');raw('Claims','claims');ml=raw('MLMetrics','ml_metrics',{'A':25})
    for i,r in enumerate(data['ml_metrics'],2):
        for l,form,key in [('F',f'=IF(B{i}+C{i}=0,0,B{i}/(B{i}+C{i}))','precision'),('G',f'=IF(B{i}+D{i}=0,0,B{i}/(B{i}+D{i}))','recall'),('H',f'=IF(2*B{i}+C{i}+D{i}=0,0,2*B{i}/(2*B{i}+C{i}+D{i}))','f1')]:f(ml,f'{l}{i}',form,r[key],pct)
    raw('Sources','sources',{'A':18,'B':70,'C':75});raw('Validation','validation',{'A':46,'B':15,'C':40})
    for i,(form,value,fmt) in enumerate([('=LifePricing!B4',summ['life_net'],num),('=LifePricing!B5',summ['life_gross'],num),('=LifePricing!B6',summ['life_survival'],pct),('=Reserves!F8',summ['reserve_total'],num),('=Treaties!F2',summ['gross_combined'],pct),('=Treaties!E2',summ['gross_profit'],num),('=Treaties!F3',summ['net_combined'],pct),('=Capital!D2',summ['solvency_base'],num),('=SUM(Crop!V2:V4)',summ['crop_claim'],num),('=SUM(Crop!S2:S4)',summ['crop_premium'],num),('=SimulationSummary!F2',summ['sim_p99'],num),('=SimulationSummary!F3',summ['xl_p99'],num),('=MLMetrics!H2',data['ml_metrics'][0]['f1'],pct)],2):f(dash,f'B{i}',form,value,fmt)
    # Summary chart kept clear of the metric table.
    chart=dash.charts.add('bar',{'title':'Paid and estimated ultimate claims | INR','has_legend':True});chart.bar_options.direction='column';chart.bar_options.grouping='clustered'
    for label,letter in [('Latest paid','C'),('Ultimate','E')]:
        ser=chart.series.add(label);ser.category_formula="'Reserves'!$A$2:$A$6";ser.formula=f"'Reserves'!${letter}$2:${letter}$6"
    chart.set_position('E2','L17')
    print(wb.inspect({'kind':'table','range':'Dashboard!A1:C14','include':'values,formulas','table_max_rows':14,'table_max_cols':3}).ndjson)
    try:wb.render({'sheet_name':'Dashboard','range':'A1:L17','scale':1}).save(str(root/'output/workbook_preview.png'))
    except Exception as exc:print('Preview unavailable:',exc)
    SpreadsheetFile.export_xlsx(wb).save(str(root/'FIN360_Module9_Final_Master.xlsx'))
    (root/'data/workbook_checks.json').write_text(json.dumps(checks),encoding='utf-8');(root/'data/workbook_input_hashes.json').write_text(json.dumps({p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in (root/'data').iterdir() if p.name not in {'workbook_checks.json','workbook_input_hashes.json'}}),encoding='utf-8');print('Expected comparisons:',len(checks))
if __name__=='__main__':build()
