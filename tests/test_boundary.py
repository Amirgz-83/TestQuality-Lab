"""Hand-specified boundary fixtures, separate from experimental suites."""
import unittest
from testquality_lab.benchmark.validator import validate_registration
from testquality_lab.benchmark.pricing import calculate_total
from testquality_lab.benchmark.intervals import overlap_days
from testquality_lab.oracles import registration_oracle, pricing_oracle, interval_oracle

REGISTRATION = (
    *(( (a, "abc", "pass1234"), e) for a,e in ((17,False),(18,True),(19,True),(64,True),(65,True),(66,False))),
    *(( (30, "A"*n, "pass1234"), e) for n,e in ((2,False),(3,True),(4,True),(15,True),(16,True),(17,False))),
    *(( (30, "abc", "a1"+"x"*(n-2)), e) for n,e in ((7,False),(8,True),(9,True),(31,True),(32,True),(33,False))),
    ((30,"abc","ab12345\x1f"),False), ((30,"abc","ab12345 "),True),
    ((30,"abc","ab12345~"),True), ((30,"abc","ab12345\x7f"),False),
)
PRICING = (
    ((100,0,False),ValueError), ((100,1,False),100), ((100,4,False),400),
    ((100,5,False),475), ((100,6,False),570), ((100,9,False),855),
    ((100,10,False),900), ((100,11,True),935), ((100,99,False),8910),
    ((100,100,True),8500), ((100,101,False),ValueError),
    ((-1,5,False),ValueError), ((0,5,True),0), ((1,5,True),4),
    ((99999,1,False),99999), ((100000,1,True),95000), ((100001,1,False),ValueError),
    ((101,5,True),454), ((101,10,True),858),
)
INTERVALS = (
    (("2024-02-28","2024-03-01","2024-02-29","2024-03-02"),2),
    (("2023-02-28","2023-03-01","2023-03-01","2023-03-02"),1),
    (("2023-02-29","2023-03-01","2023-03-01","2023-03-02"),ValueError),
    (("2024-01-01","2024-01-02","2024-01-03","2024-01-04"),0),
    (("2024-01-01","2024-01-02","2024-01-02","2024-01-03"),1),
    (("2024-01-01","2024-01-02","2024-01-01","2024-01-03"),2),
    (("2000-01-01",)*4,1), (("2099-12-31",)*4,1),
    (("1999-12-31",)*4,ValueError), (("2100-01-01",)*4,ValueError),
    (("2024-04-31",)*4,ValueError), (("2024-04-30",)*4,1),
    (("2024-01-02","2024-01-01","2024-01-01","2024-01-02"),ValueError),
)


class BoundaryContractTests(unittest.TestCase):
    def check(self, function, cases):
        for args, expected in cases:
            with self.subTest(function=function.__name__, args=args):
                if expected is ValueError:
                    with self.assertRaises(ValueError) as cm:
                        function(*args)
                    self.assertIs(type(cm.exception), ValueError)
                else:
                    result = function(*args)
                    self.assertIs(type(result), type(expected))
                    self.assertEqual(result, expected)

    def test_registration_boundaries(self):
        for f in (validate_registration, registration_oracle):
            self.check(f, REGISTRATION)

    def test_pricing_boundaries(self):
        for f in (calculate_total, pricing_oracle):
            self.check(f, PRICING)

    def test_interval_boundaries(self):
        for f in (overlap_days, interval_oracle):
            self.check(f, INTERVALS)
