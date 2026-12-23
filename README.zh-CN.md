# 城市化与极端降雨 · 方法演示

[English](README.md) · [核心代码](src/urban_rain/analysis.py) · [论文](https://doi.org/10.1016/j.jenvman.2026.130665)

一座城市在扩张，另一座城市主要发生植被变化。如何对比它们的极端降雨变化？这份示例用 **144 个虚构城市和 20 年模拟记录**，展示四个研究步骤。运行时只读取项目内的示例文件，无需下载真实观测、开通云平台或配置密钥。

![模拟城市的地表变化、降水差值和贡献率示意](docs/images/overview.png)

图表和数值仅用于讲解方法，实证结论请参阅原论文。

## 怎么读这份示例

| 问题 | 分析过程 | 结果文件 |
| --- | --- | --- |
| 城市怎样变化？ | 结合首尾阶段的不透水面比例 UI、植被指数 VI 和各自的差值，用 K-means 划分四种发展类型。 | `patterns.csv` |
| 降雨变化有多大？ | 计算各城市 2015—2019 年与 2000—2004 年平均 R95p 的差，单位为 mm。 | `changes.csv` |
| 如何考虑不同城市和年份的差异？ | 在完整的模拟面板上同时扣除城市效应和年份效应，估计标准化自变量的系数。 | `fixed_effects.csv` |
| 各变量分担了多少解释量？ | 对窗口差值模型中六项变量的 64 个子集做 Shapley 分解，展示全部城市和各组的贡献率。 | `shares.csv` |

R95p 指一年中日降雨量超过湿日第 95 百分位阈值的降雨总和。示例直接模拟年度指标。四个气候变量表示干湿状况、温度、干旱和水汽压亏缺的变化。图 C、D 展示的贡献率按各自模型的解释量归一化，不能理解为因果比例。

## 在 Windows 上运行

安装 Python 3.12，在项目目录打开 PowerShell，执行以下命令。

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe run_demo.py
.\.venv\Scripts\python.exe -m unittest discover -s tests
```

打开 `results/demo/overview.png` 看总览图。再次运行时可加 `--out results/second`，程序会保留已有文件。

[模拟数据生成脚本](scripts/make_demo.py)固定了随机种子并预设四种城市轨迹。这个示例适合了解分析流程。它不包含原始影像、真实城市表、论文各版稿件或逐表复算。研究细节和论文引用见 [CITATION.cff](CITATION.cff)。

## 许可证

本示例代码采用 [MIT 许可证](LICENSE)。项目仅附模拟样本。论文全文及原始观测数据均不在本软件授权范围内。学术引用见 [CITATION.cff](CITATION.cff)。
