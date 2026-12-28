import unittest
from pathlib import Path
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


class ArchivedComparisons(unittest.TestCase):
    def setUp(self):
        archive = Path(__file__).resolve().parents[1] / 'reports' / '2026-10-27-release'
        self.frame = pd.read_csv(archive / 'native_train24_q95.csv')

    def test_selected_baseline_controls_sign_and_interpretation(self):
        default = paired_loss_sensitivity(self.frame, repeats=20)['block']
        reverse = paired_loss_sensitivity(self.frame, baseline='block', repeats=20)['gbm']
        self.assertAlmostEqual(reverse['mean_loss_difference'], -default['mean_loss_difference'])
        self.assertIn('worse than block.', reverse['interpretation'])

    def test_rejects_mismatched_outcomes_at_same_origin(self):
        for field in ('target', 'realized_loss'):
            with self.subTest(field=field):
                frame = self.frame.copy()
                frame.loc[0, field] = frame[field].iloc[-1]
                with self.assertRaisesRegex(ValueError, field):
                    paired_loss_sensitivity(frame, repeats=20)

    def test_rejects_missing_baseline(self):
        with self.assertRaisesRegex(ValueError, 'baseline'):
            paired_loss_sensitivity(self.frame, baseline='missing', repeats=20)
