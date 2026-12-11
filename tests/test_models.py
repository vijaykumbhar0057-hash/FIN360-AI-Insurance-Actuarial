import unittest,tempfile,shutil,json,math,random,sqlite3
from pathlib import Path
from contextlib import closing
import pipeline,build_powerbi,verify_workbook,install,run_sql
ROOT=Path(__file__).resolve().parents[1]
class Models(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.t=pipeline.calculate(ROOT);cls.c=json.loads((ROOT/'data/config.json').read_text());cls.s={r['metric']:r['value'] for r in cls.t['summary']}
    def test_mortality_mass(self):self.assertAlmostEqual(sum(r['death_prob'] for r in self.t['life'])+self.s['life_survival'],1)
    def test_life_premium(self):self.assertAlmostEqual(self.s['life_net']*self.s['life_annuity'],self.s['life_epv'])
    def test_life_gross(self):self.assertAlmostEqual(self.s['life_gross']*.8,self.s['life_net']+300)
    def test_zero_mortality(self):self.assertEqual(pipeline.life(dict(self.c,initial_qx=0))[3],0)
    def test_zero_interest(self):self.assertGreater(pipeline.life(dict(self.c,discount_rate=0))[3],0)
    def test_invalid_mortality(self):
        with self.assertRaises(ValueError):pipeline.life(dict(self.c,initial_qx=1))
    def test_mortality_sensitivity(self):self.assertGreater(pipeline.life(dict(self.c,initial_qx=.003))[3],self.s['life_net'])
    def test_benefits(self):self.assertEqual([r['payable'] for r in self.t['benefits']],[56000,150000,0])
    def test_frequency_severity(self):
        for r in self.t['lines']:self.assertAlmostEqual(r['frequency']*r['severity'],r['pure_premium'])
    def test_loaded_pricing(self):
        for r in self.t['pricing']:self.assertAlmostEqual(r['loaded_premium']*.8,r['pure_premium'])
    def test_underwriting(self):self.assertEqual(self.s['gross_profit'],750000)
    def test_chain_link(self):self.assertAlmostEqual(self.t['factors'][0]['factor'],3970000/2620000)
    def test_mature_reserve(self):self.assertEqual(self.t['reserves'][0]['outstanding'],0)
    def test_reserve_reconciliation(self):self.assertAlmostEqual(sum(r['ultimate']-r['latest_paid'] for r in self.t['reserves']),self.s['reserve_total'])
    def test_invalid_triangle(self):
        tri=[dict(r) for r in self.t['triangle']];tri[0]['d24']=100
        with self.assertRaises(ValueError):pipeline.reserve(tri)
    def test_triangle_hole(self):
        tri=[dict(r) for r in self.t['triangle']];tri[0]['d24']=None
        with self.assertRaises(ValueError):pipeline.reserve(tri)
    def test_xl(self):self.assertEqual([pipeline.xl(x,50000,150000) for x in [20000,50000,80000,300000]],[0,0,30000,150000])
    def test_quota_share(self):self.assertEqual(self.t['treaties'][1]['profit'],357000)
    def test_solvency(self):self.assertAlmostEqual(self.t['capital'][2]['solvency_proxy'],1.4125)
    def test_crop_threshold(self):self.assertEqual(self.t['crop'][1]['threshold_yield'],3008)
    def test_crop_claim(self):self.assertAlmostEqual(self.t['crop'][0]['claim'],100000*(1696-1250)/1696)
    def test_crop_no_claim(self):self.assertEqual(self.t['crop'][2]['claim'],0)
    def test_crop_premium(self):
        for r in self.t['crop']:self.assertAlmostEqual(r['farmer_premium']+r['subsidy_proxy'],r['total_premium'])
    def test_poisson_zero(self):self.assertEqual(pipeline.poisson(random.Random(3),0),0)
    def test_poisson_limit(self):
        with self.assertRaises(ValueError):pipeline.poisson(random.Random(3),101)
    def test_quantile(self):self.assertAlmostEqual(pipeline.quantile([1,2,3,4,5],.95),4.8)
    def test_paired_simulation(self):
        for r in self.t['simulation']:self.assertAlmostEqual(r['net_cost'],r['gross_loss']-r['xl_recovery']+180000)
    def test_simulation_tail(self):self.assertLess(self.s['xl_p99'],self.s['sim_p99'])
    def test_ml_holdout(self):
        self.assertEqual(len([r for r in self.t['claims'] if r['split']=='test']),150);self.assertEqual(self.t['ml_metrics'][0]['tp'],24)
    def test_ml_rules_baseline(self):self.assertEqual(self.t['ml_metrics'][1]['f1'],1)
    def test_repeatability(self):self.assertEqual(pipeline.calculate(ROOT),self.t)
    def test_workbook(self):self.assertEqual(verify_workbook.verify(ROOT),(25,292,292))
    def test_sqlite_recreate(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);shutil.copytree(ROOT/'data',p/'data');shutil.copytree(ROOT/'sql',p/'sql');pipeline.run(p)
            with closing(sqlite3.connect(p/'output/fin360_m9.sqlite')) as con:self.assertEqual(con.execute('SELECT COUNT(*) FROM simulation').fetchone()[0],3000)
            self.assertEqual(run_sql.run(p),15);(p/'output/fin360_m9.sqlite').unlink();pipeline.run(p)
    def test_invalid_config(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);shutil.copytree(ROOT/'data',p/'data');(p/'data/config.json').write_text(json.dumps(dict(self.c,expense_loading=1)))
            with self.assertRaises(ValueError):pipeline.calculate(p)
    def test_powerbi_structure(self):
        with tempfile.TemporaryDirectory() as d:self.assertEqual(build_powerbi.build(ROOT,Path(d)),dict(pages=12,visuals=49,tables=22,measures=43))
    def test_launcher_preserve(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);la=p/'FIN360_Launcher';la.mkdir();(la/'modern_gui.py').write_text('original');cfg=la/'modules.local.json';cfg.write_text(json.dumps({'8':{'dashboard':['m8.html']}}));before=cfg.read_bytes();self.assertTrue(install.register(p));self.assertEqual(json.loads(cfg.read_text())['8'],{'dashboard':['m8.html']});self.assertEqual((la/'modern_gui.py').read_text(),'original');self.assertEqual(next((p/'FIN360_Launcher_Backups').iterdir()).read_bytes(),before);self.assertTrue(install.register(p))
    def test_launcher_custom(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d);la=p/'FIN360_Launcher';la.mkdir();(la/'modern_gui.py').write_text('original');cfg=la/'modules.local.json';cfg.write_text('{"9":{"dashboard":["custom.html"]}}');before=cfg.read_bytes();self.assertFalse(install.register(p));self.assertEqual(cfg.read_bytes(),before)
if __name__=='__main__':unittest.main()
