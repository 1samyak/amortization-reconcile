import unittest
from amortization_reconcile import run


class TestTool(unittest.TestCase):
    def base(self,**extra):
        d=dict(opening_principal='1000.00',annual_nominal_rate='.12',payments_per_year=12,payments=[dict(period=1,amount='110.00'),dict(period=2,amount='109.00')]);d.update(extra);return d
    def test_interest_principal(self):
        r=run(self.base());self.assertEqual(r['schedule'][0]['interest_paid'],'10.00');self.assertEqual(r['schedule'][0]['principal_paid'],'100.00');self.assertEqual(r['closing_balance'],'800.00')
    def test_capitalization(self):
        r=run(self.base(payments=[dict(period=1,amount='0')]));self.assertEqual(r['closing_balance'],'1010.00');self.assertEqual(r['capitalized_interest'],'10.00')
    def test_overpayment(self):
        r=run(self.base(payments=[dict(period=1,amount='1020.00')]));self.assertEqual(r['closing_balance'],'0.00');self.assertEqual(r['unapplied_cash'],'10.00')
    def test_reported_mismatch(self):
        d=self.base();d['payments'][0]['reported_closing_balance']='901.00';self.assertEqual(run(d)['mismatch_periods'],[1])
    def test_tolerance(self):
        d=self.base();d['payments'][0]['reported_closing_balance']='900.01';self.assertEqual(run(d)['mismatch_periods'],[])
    def test_missing_period(self):
        with self.assertRaises(ValueError):run(self.base(payments=[dict(period=2,amount='20')]))
    def test_reject_subcent(self):
        with self.assertRaises(ValueError):run(self.base(payments=[dict(period=1,amount='20.001')]))
    def test_half_up(self):
        self.assertEqual(run(self.base(opening_principal='1.00',annual_nominal_rate='.06',payments=[dict(period=1,amount='0.00')]))['capitalized_interest'],'0.01')


if __name__ == "__main__":
    unittest.main()
