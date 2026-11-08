# HemoPLM 中文说明

HemoPLM 用于溶血肽二分类和 HC50 回归。模型融合冻结的 ESM2-t33、ProtT5-XL 和 ESM2-t12 表示：对每条序列的有效残基做均值池化，各分支分别完成标准化、PCA256 和 RMS 缩放，再通过独立 MLP；三路分类概率或回归输出等权平均。

本仓库面向论文审稿复现，包含固定的 HemoPI2-2025 训练/测试划分、三种预计算特征、完整训练与推理代码、五个随机种子的最终模型、逐样本预测、汇总表、图和自动测试。审稿人不下载大型 PLM，也能在 CPU 上复算最终结果。

## 快速核验

```bash
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -e .

hemoplm evaluate --task classification --data-dir data \
  --checkpoint checkpoints/hemoplm_classification_seed42.pt

hemoplm evaluate --task regression --data-dir data \
  --checkpoint checkpoints/hemoplm_regression_seed42.pt

python scripts/replay_all_seeds.py
python scripts/verify_repository.py
```

seed42 分类测试集应得到 ACC=0.8342、MCC=0.6667、AUROC=0.8939；回归应得到 R=0.7546、R²=0.5678、MSE=0.9288。CPU 与原 GPU 运行的逐样本浮点结果可能有约 `1e-6` 的差异，但不会改变已报告类别。

## 五种子主结果

| 任务 | 数据范围 | 主要结果（均值 ± 样本 SD） |
|---|---|---|
| 分类 | 五折验证 | ACC 0.8148 ± 0.0023；MCC 0.6284 ± 0.0041；AUROC 0.8721 ± 0.0037 |
| 分类 | 固定测试集 | ACC 0.8306 ± 0.0051；MCC 0.6591 ± 0.0103；AUROC 0.8891 ± 0.0043 |
| 回归 | 五折验证 | R 0.7387 ± 0.0027；R² 0.5437 ± 0.0043；MSE 1.0469 ± 0.0085 |
| 回归 | 固定测试集 | R 0.7528 ± 0.0044；R² 0.5654 ± 0.0073；MSE 0.9339 ± 0.0157 |

分类阈值固定为 0.5；回归目标为 `−ln(HC50/µM)`。完整消融、融合策略、低相似度、跨数据集和显著性检验见 [results/README.md](results/README.md)。

## 从头训练

```bash
hemoplm train --data-dir data --config configs/classification.json \
  --seed 42 --output runs/classification_seed42 --device auto

hemoplm train --data-dir data --config configs/regression.json \
  --seed 42 --output runs/regression_seed42 --device auto
```

正式五种子结果使用 40、41、42、43、44。程序拒绝覆盖已有输出目录，避免误覆盖实验。

## 新序列预测

```bash
python -m pip install -e ".[features]"
hemoplm extract --fasta query.fasta --output-dir query_features \
  --prefix query --device cuda
hemoplm predict --task classification --feature-dir query_features \
  --prefix query --checkpoint checkpoints/hemoplm_classification_seed42.pt \
  --output query_classification.csv
```

提取三种 PLM 特征需要下载大型预训练权重，建议使用 GPU。具体方法、数据边界、局限和审稿核验映射见 `docs/`。

## 重要解释边界

- 1540 条训练序列和 386 条固定测试序列无规范化后重复。
- 所有标准化、PCA、RMS 和回归目标缩放只在对应训练分区拟合。
- 阴性表示 `HC50 > 100 µM`，不能写成“完全不溶血”。
- 固定公开测试集已有历史查看记录，结果应表述为公开基准比较，不能等同于前瞻性外部验证。
- 五种子共用同一测试集，不能当作五个独立测试集。

## 数据来源与使用授权

项目名已确认为 **HemoPLM**。所有八套发布数据的原始论文、DOI、官方来源、实际分发快照、再分发依据、处理步骤、风险说明和 SHA-256 校验值，见 [data/SOURCES.md](data/SOURCES.md)；机器可读版本见 [data/dataset_sources.tsv](data/dataset_sources.tsv)。第三方材料与许可证的对应关系见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)。

HemoPLM 原创材料仅授权用于保密期刊同行评审，以及非商业学术核验或结果复现；不授权商业使用、公开再分发或发布衍生版本。完整条件见 [LICENSE](LICENSE)。该窄授权不限制第三方已独立授予的权利，第三方数据仍按其上游条款执行。

GitHub 公开仓库本身不要求论文 DOI，也不能虚构 DOI。论文正式发表并由出版社分配 DOI 后再补充；如将版本化 GitHub Release 归档到 Zenodo，还可另行获得软件 DOI。
