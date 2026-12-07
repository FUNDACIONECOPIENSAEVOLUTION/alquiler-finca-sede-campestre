import unittest
import datetime as dt
from server import build_payload
P="11111111-1111-1111-1111-111111111111"
R="22222222-2222-2222-2222-222222222222"
class Rates(unittest.TestCase):
    def test_cop_and_package_exclusion(self):
        day=(dt.date.today()+dt.timedelta(days=5)).isoformat()
        out=build_payload({"currency":"COP","rates":{day:3000000},"package":{"total":4000000}},P,[R])
        self.assertEqual(out["values"],[{"property_id":P,"rate_plan_id":R,"date":day,"rate":"3000000.00"}])
    def test_wrong_currency(self):
        with self.assertRaises(ValueError): build_payload({"currency":"USD","rates":{}},P,[R])
    def test_invalid_price(self):
        day=(dt.date.today()+dt.timedelta(days=5)).isoformat()
        with self.assertRaises(ValueError): build_payload({"currency":"COP","rates":{day:-1}},P,[R])
    def test_past_date(self):
        with self.assertRaises(ValueError): build_payload({"currency":"COP","rates":{"2020-01-01":1000000}},P,[R])
if __name__=="__main__": unittest.main()
