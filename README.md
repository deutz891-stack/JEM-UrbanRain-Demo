# Urban growth and extreme rainfall

[简体中文](README.zh-CN.md) · [Method walkthrough](src/urban_rain/analysis.py) · [Study DOI](https://doi.org/10.1016/j.jenvman.2026.130665)

How can we compare a changing urban surface with a changing rainfall regime? This small, offline demonstration walks through four statistical ideas from Dou et al. (2026) using **144 fictional cities and 20 simulated years**. Everything needed for the example is in this repository.

![Synthetic overview of initial and final urban indicators, rainfall changes and variance shares](docs/images/overview.png)

*All panels show simulated observations. Use the published article for empirical findings.*

## Three commands

Run these commands in a Python 3.12 virtual environment at the repository root.

```sh
python -m pip install -r requirements.txt
python run_demo.py
python -m unittest discover -s tests
```

Open `results/demo/overview.png`. To repeat the exercise, select a fresh folder with `python run_demo.py --out results/second`. The program preserves existing files. There is no download step for research data, account or API key.

## Four ideas to explore

| Question | Method | Output |
| --- | --- | --- |
| Which cities changed in similar ways? | Fit four K-means groups using standardized early and late impervious fractions (UI), vegetation indices (VI) and their changes. | `patterns.csv` |
| How did heavy rainfall change? | Subtract the 2000–2004 average from the 2015–2019 average of annual R95p, measured in mm. | `changes.csv` |
| Which variables move together within cities? | Fit a two-way fixed-effects illustration on standardized predictors after removing city and year means on the balanced panel. | `fixed_effects.csv` |
| How is the model's explained variance distributed? | Allocate window-regression R² among six predictors using 64 subsets, for all cities and each pattern. | `shares.csv` |

R95p is the annual sum of rain on days exceeding a wet-day 95th percentile threshold. Here the generator simulates the annual index directly. The climate covariates illustrate aridity, temperature, drought and vapor pressure deficit. The final three columns in the fixture are optional descriptive attributes.

The panel estimates are expressed in mm per standard deviation. The variance shares describe separate window regressions. They add to 100% within a fit. These associations do not establish a causal effect. The generator deliberately creates four trajectories, so cluster recovery demonstrates how the code works.

## Scope and citation

The [generator](scripts/make_demo.py) uses a fixed seed and no observed city records. To regenerate a separate copy, run `python scripts/make_demo.py --out results/sample.csv`. The example omits satellite processing, private datasets, manuscript versions and paper-specific robustness checks. It illustrates the research design without trying to reconstruct published coefficients.

Dou, Y., Chen, F., Yu, B., Wang, N., & Wang, L. (2026). [Rapid urbanization is associated with pronounced intensification of extreme precipitation](https://doi.org/10.1016/j.jenvman.2026.130665). *Journal of Environmental Management*, 415, 130665. [Citation metadata](CITATION.cff)

## License

The code in this methods demo is available under the [MIT License](LICENSE). The example is synthetic. The article and its underlying research data are separate from the software license. For scholarly citation, see [CITATION.cff](CITATION.cff).
