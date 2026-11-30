# Effective Bethe Ansatz — 中文使用说明

本项目整理了赵文龙的 Effective Bethe Ansatz 研究代码、结果图及论文，并增加统一运行入口。

论文：**The Roaming Bethe Roots: An Effective Bethe Ansatz Beyond Integrability**，Wenlong Zhao、Yunfeng Jiang、Rui-Dong Zhu，*Chinese Physics Letters* **43**, 100001 (2026)。[论文 DOI](https://doi.org/10.1088/0256-307X/43/10/100001)

## 从这里开始

1. 打开项目文件夹，在该文件夹中启动终端。
2. 使用已有的科学计算 Python 环境，安装依赖：

```powershell
python -m pip install -r requirements.txt
```

3. 运行最小示例：

```powershell
python scripts/run_demo.py --config configs/demo_weak_l4.json --output results/runs/my_first_run
```

结果应接近：EBA 能量 −7.6，目标子空间保真度 1。结果写入 `results/runs/my_first_run/`。每次请使用新的结果文件夹，程序不会覆盖已有结果。

如果使用 Anaconda Prompt，请先激活你安装了 PyTorch 的环境。此次验证使用 Windows、Python 3.13.9、CPU；具体库版本见 `requirements-tested.txt`。不需要显卡。

新建隔离环境的方法及可编辑安装方式见 [英文首页](README.md)。

## 项目里的三类内容

| 类别 | 位置 | 含义 |
|---|---|---|
| 原始研究资料 | `notebooks/original/`、`figures/original/`、`paper/` | 54 个 Notebook、21 个图文件、1 份论文 PDF，原样保留 |
| 整理后的程序 | `src/eba/`、`scripts/`、`configs/` | 可以设置参数、固定随机种子并保存完整结果的新入口 |
| 本次重新计算 | `results/reference/` | 5 个小示例和两组 L=6 扫描；不是原论文全部图的重新生成 |

## 如何改模型和参数

复制一个 JSON 配置，或直接在命令行覆盖其中的参数：

```powershell
python scripts/run_demo.py --config configs/demo_weak_l4.json --length 6 --magnons 3 --strength 0.3 --attempts 5 --maxiter 1000 --seed 123 --output results/runs/weak_l6_lambda03
```

| 参数 | 意义 |
|---|---|
| `model` | `weak` 弱破缺、`strong` 交错场强破缺、`xxz` 各向异性模型 |
| `length` | 链长 L；新程序支持 4、6、8、10 |
| `strength` | 弱破缺的 λ 或强破缺的 h；XXZ 使用 0 |
| `delta` | XXZ 的 Δ，其他模型固定为 1 |
| `ansatz` | `xxx` 原始形式、`extended` 共享 α/β/γ、`inhomogeneous` 再加入格点 θ |
| `magnons` | B 算符作用次数 M；XXX 中也是向下自旋数 |
| `level` | 所选对称性扇区中按能量排序的索引，从 0 开始，包含简并计数 |
| `attempts` | 独立随机初值次数 |
| `maxiter` | 每次优化的最大迭代数 |
| `seed` | 随机种子 |

改变 L 时请同时检查 M。默认 M=L/2，但如果配置文件已经明确写了 M，命令行只改 L 不会自动改变该值。

`extended` 与 `inhomogeneous` 一般只固定向下自旋数的奇偶性。程序据此选择 ED 比较扇区。高于扇区最低能量的目标使用 ED 已知低能子空间做惩罚，因此这是小系统基准程序。

## 批量扫描并画图

```powershell
python scripts/run_sweep.py --config configs/sweep_weak_l6.json --values "0.0,0.1,0.3" --output results/runs/weak_scan
python scripts/run_sweep.py --config configs/sweep_strong_l6.json --values "0.0,0.1,0.3" --output results/runs/strong_scan
```

每组扫描会生成 `sweep.csv`、`sweep.png`、参数清单，以及每个点的状态和优化记录。第 i 个点使用 `seed+i`，没有沿用上一点的最优参数。

## 查看 Notebook 和结果图

```powershell
python -m pip install jupyterlab
python -m jupyterlab notebooks/01_quickstart.ipynb
```

- [全部原 Notebook 的目录和参数](docs/NOTEBOOK_CATALOG.md)
- [全部原始结果图](docs/FIGURE_GALLERY.md)
- [复现范围与限制](docs/REPRODUCIBILITY.md)
- [数值约定和旧代码审查](docs/NUMERICAL_NOTES.md)
- [测试和数值验证记录](docs/VALIDATION.md)
- [GitHub 上传步骤](docs/GITHUB_UPLOAD.zh-CN.md)

本次固定种子运行得到了 L=6、扰动 0.1 时弱破缺 EBA 能量 −10.71189838、强破缺 −11.22264693，与所提供论文稿的表 I、II 四位小数一致。原图的逐点随机种子、原始扫描表和完整生成关系尚无法从现有资料确定，所以项目没有声称已复现论文全部图。

论文 PDF 是标题为 *An Effective Bethe Ansatz for Non-integrable Models* 的 9 页研究稿，保留原文件名；首页引用的是正式发表标题。项目尚未上传 GitHub，也未替作者指定开源许可证。

