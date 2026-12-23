import unittest
from pathlib import Path
from tempfile import TemporaryDirectory

import numpy as np
import pandas as pd

from run_demo import DATA, run
from scripts.make_demo import artificial
from src.urban_rain.analysis import analyze, period_means, panel_slopes, GROUPS


class DemoTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.panel = pd.read_csv(DATA)
        cls.tables = analyze(cls.panel)

    def test_fake_panel_can_be_regenerated(self):
        np.testing.assert_allclose(self.panel.values, artificial().values, atol=1e-9)
        self.assertEqual(self.panel.shape[0], 144 * 20)

    def test_four_classification_labels(self):
        groups = self.tables["patterns"]
        self.assertEqual(groups.pattern.tolist(), GROUPS)
        self.assertEqual(groups.cities.sum(), 144)
        self.assertEqual(groups.UI_diff.idxmax(), 3)

    def test_window_contrast(self):
        data = self.panel.copy()
        data["R95p"] = data.year - 2000
        a, b = period_means(data)
        self.assertTrue(((b - a).R95p == 15).all())

    def test_effects_absorb_time_and_city_constants(self):
        changed = self.panel.copy()
        changed.R95p += (changed.ORIG_FID - 10000) + (changed.year - 2000) * 10
        np.testing.assert_allclose(
            panel_slopes(changed).mm_per_sd, self.tables["fixed_effects"].mm_per_sd, atol=1e-8
        )

    def test_unbalanced_input(self):
        with self.assertRaises(ValueError):
            analyze(self.panel.iloc[:-1])

    def test_partition_totals(self):
        for _, t in self.tables["shares"].groupby("group"):
            self.assertEqual(len(t), 6)
            self.assertAlmostEqual(t.share_pct.sum(), 100)
            self.assertAlmostEqual(t.shapley_r2.sum(), t.model_r2.iloc[0])

    def test_render_and_protect_existing_files(self):
        with TemporaryDirectory() as temp:
            target = Path(temp) / "demo"
            run(target)
            self.assertEqual(len(list(target.glob("*.csv"))), 4)
            self.assertGreater((target / "overview.png").stat().st_size, 10000)
            with self.assertRaises(ValueError):
                run(target)
