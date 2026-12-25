import unittest

from benchmark_gate import hold, verify


class BenchmarkGateTests(unittest.TestCase):
    def test_round_trip(self):
        self.assertAlmostEqual(hold(100, 120, "long", .01, .001),
                               .2*(19.98-.22)/100.01)
        self.assertAlmostEqual(hold(100, 80, "short", .01, .001),
                               .2*(19.98-.18)/99.99)

    def test_near_tie_and_clear_lead(self):
        for net in [.03, .034, .03+.005]:
            self.assertFalse(verify(net, 5, .03, .01, -.01, "long")["benchmark_pass"])
        self.assertTrue(verify(.036, 5, .03, .01, -.01, "long")["benchmark_pass"])

    def test_short_must_clear_all_three(self):
        for returns in [(.04, .01, -.01), (.01, .04, -.04), (.01, -.04, .04)]:
            self.assertFalse(verify(.04, 10, *returns, "short")["benchmark_pass"])
        self.assertTrue(verify(.05, 10, .01, -.04, .04, "short")["benchmark_pass"])

    def test_cash_loss_and_invalid(self):
        for net, trades in [(0, 0), (-.01, 2)]:
            self.assertFalse(verify(net, trades, -.03, -.02, .02, "long")["benchmark_pass"])
        with self.assertRaises(ValueError):
            verify(.05, 1, .02, float("nan"), .01, "short")
