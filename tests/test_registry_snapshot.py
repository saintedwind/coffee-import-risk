import json
import tempfile
import unittest
from pathlib import Path
import pandas as pd
from coffee_risk.registry import register, verify


class ForecastSnapshotTests(unittest.TestCase):
    def test_caller_mutation_does_not_change_registered_record(self):
        target = str((pd.Timestamp.now().to_period('M') + 3).to_timestamp().date())
        payload = {'target_month': target, 'forecast': {'engine': {'var_irr': 10.}}}
        with tempfile.TemporaryDirectory() as folder:
            record = register(folder, payload)
            payload['forecast']['engine']['var_irr'] = 999.
            self.assertEqual(record['payload']['forecast']['engine']['var_irr'], 10.)
            verify(record)
            saved = json.loads((Path(folder) / (record['record_id'] + '.json')).read_text())
            self.assertEqual(record, saved)
