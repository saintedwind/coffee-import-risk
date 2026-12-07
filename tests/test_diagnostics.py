import unittest
import pandas as pd
from coffee_risk.diagnostics import paired_loss_sensitivity


class PairedReproducibility(unittest.TestCase):
    def test_unrelated_method_does_not_change_existing_comparison(self):
        rows = [dict(origin=i, method=method, quantile_loss=value)
                for i, loss in enumerate([1., 9., 2., 14., 3., 20., 4.])
                for method, value in [('gbm', 0.), ('z_model', loss)]]
        frame = pd.DataFrame(rows)
        first = paired_loss_sensitivity(frame, repeats=100)
        extra = frame[frame.method == 'z_model'].assign(method='a_model')
        second = paired_loss_sensitivity(pd.concat([frame, extra]), repeats=100)
        self.assertEqual(first['z_model'], second['z_model'])
