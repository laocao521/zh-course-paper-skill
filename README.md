# zh-course-paper-skill

面向**中文结课大作业 / 课程论文 / 学术报告**的开源 AI Agent Skill：一站式提供**标准中文 XeLaTeX 论文模板（`ctexart` + `GB/T 7714-2015` + 三线表）** 与 **高辨识度、零 AI 味、支持二次手动微调的出版级科研绘图体系**。

兼容遵循开放 **Agent Skills (`SKILL.md`)** 标准的编程与研究 Agent：**Antigravity**、**Claude Code**、**Cursor**、**Codex** 等。

---

## 核心特性

1. **规范准确的中文结课论文模板（XeLaTeX）**
   * `ctexart` A4 单栏标准版心（宋体正文 + 黑体各级标题 + 西文 Times New Roman）、中英文摘要、页眉页脚、`booktabs` 标准三线表。
   * 内置 `GB/T 7714-2015` 顺序编码制（`gbt7714-numeric`）参考文献与一键编译审计脚本 `build_paper.py`（自动跑通 `xelatex → bibtex → xelatex × 2` 并排查未定义引用/缺图）。
2. **有辨识度、无 AI 味的统一视觉体系**
   * 默认主题 **`ocean_dusk`（高辨识度专著组合）**：`0.55pt` 极细坐标轴、零背景网格、450 DPI、宋体/STIX 衬线与正文同源；4 个核心色（陶土珊瑚红 `#C84B31`、深青灰 `#264653`、深黛绿 `#1E7B70`、板岩灰 `#5C6773`）全部通过 **WCAG-AA ≥ 4.5 对比度审计**，且强制颜色 + 线型 + 空实心符号冗余编码（黑白打印依然清晰）。
   * 备选预设 **`nature_clean`（顶刊极致清爽组合）**：`0.5pt` *Nature* 无衬线极简骨架 + Okabe-Ito 色板。
   * 拒绝 AI 生图乱码与渐变阴影：方法架构图走 **原生 XeLaTeX/TikZ 矢量编译** 或 **同色系扁平 draw.io 源文件**，全篇数据图与架构图 100% 同色系。
3. **支持生成后手动微调排版与字体**
   * **数据图**：自动导出 `.pdf`（直插 LaTeX）+ **可编辑 `.svg`**（`svg.fonttype='none'`，文字不转曲，**Inkscape** 打开直接双击改字、拖排版）+ 450 DPI `.png`，并内置 **Pylustrator** 交互 GUI 钩子（鼠标拖完自动把排版写回 Python 代码）。
   * **架构图**：TikZ 自动导出 `.pdf` + `dvisvgm` `.svg` + `.png`，同时提供同色系 `.drawio` 模板方便随时在 draw.io 中拖拽微调。
4. **三重自动化质检（QA）闭环**
   * 配色对比度审计（`palette_audit.py`） + 缺字/裁切/刻度重叠/DPI 检查（`visual_qa.py` & `check_figure.py`） + TikZ 静态安全与 PDF 文本框碰撞检查（`tikz_qa.py`）。

---

## 实测成图展示

### 1. 默认主题 `ocean_dusk`：实验曲线 + 实证效应双子图（450 DPI）
![Ocean Dusk 数据与实证效应双子图](docs/images/showcase_ocean_dusk.png)

### 2. 配套同色系原生 XeLaTeX/TikZ 方法架构图
![同色系原生 XeLaTeX TikZ 架构图](docs/images/showcase_tikz_arch.png)

### 3. 全篇视觉一致性：箱线散点分布 + 相关性热力图
![箱线散点分布与相关性热力图](docs/images/showcase_dist_heatmap.png)

### 4. 一键可切换预设 `nature_clean`（*Nature* 无衬线清爽风）
![Nature Clean 预设](docs/images/showcase_nature_clean.png)

### 5. 端到端 XeLaTeX + GB/T 7714-2015 编译样例（3 页实拍）
![中文结课论文编译样例](docs/images/showcase_paper_pages.png)

---

## 安装方式

### 方式 A：使用 Agent Skills CLI 一键安装（推荐）
```bash
npx skills add laocao521/zh-course-paper-skill
```

### 方式 B：手动复制到对应 Agent 的全局 Skills 目录
将本仓库中的 `skills/zh-course-paper` 目录复制到：
* **Antigravity / 通用 `.agents`**：`~/.agents/skills/zh-course-paper`
* **Claude Code**：`~/.claude/skills/zh-course-paper`
* **Cursor**：`~/.cursor/skills/zh-course-paper`

---

## 环境依赖

* **Python 3.11+**：`matplotlib`, `numpy`, `pillow`, `pymupdf`（可选：`seaborn`, `scipy`, `pylustrator`）
* **TeX 发行版**（TeX Live 或 MiKTeX）：`xelatex`, `bibtex`, `pdftoppm`, `dvisvgm`，以及常见宏包 `ctex`, `gbt7714`, `tikz`, `booktabs`, `subcaption`, `siunitx`, `fancyhdr`, `hyperref`

---

## 快速用法示例

安装后，直接向你的 AI Agent 提问即可自动触发本 Skill：

> 「用 `zh-course-paper` skill 帮我新建一篇《XXX》结课论文，按 Ocean Dusk 风格把这组 CSV 实验数据画成双子图（保留可编辑 SVG），再用 TikZ 画一张同色系方法架构图并编译出完整 PDF。」

手动运行内置脚本：
```bash
# 编译单张 TikZ 架构图（输出 .pdf / .svg / .png 并自动做安全与碰撞 QA）
python skills/zh-course-paper/scripts/build_tikz.py figures/fig_arch.tex --out-dir figures --mode research

# 编译中文结课论文（XeLaTeX + GB/T 7714 BibTeX + 渲染每页 PNG 预览）
python skills/zh-course-paper/scripts/build_paper.py main.tex --render-pages

# 审计自定义配色 WCAG 对比度与灰度可分性
python skills/zh-course-paper/scripts/palette_audit.py --color "#264653" --color "#C84B31" --color "#1E7B70" --color "#5C6773"
```

---

## 仓库目录结构

```text
zh-course-paper-skill/
├── README.md
├── LICENSE                                  # MIT License
├── THIRD_PARTY_NOTICES.md                   # 上游开源协议与致谢说明
├── docs/images/                             # README 实测成图展示
└── skills/zh-course-paper/
    ├── SKILL.md                             # Agent 主运行规范
    ├── scripts/
    │   ├── paper_plot_style.py              # 融合绘图引擎（Ocean Dusk / Nature Clean + SVG/PDF/Pylustrator）
    │   ├── build_tikz.py                    # TikZ 一键编译 + dvisvgm SVG + QA
    │   ├── build_paper.py                   # XeLaTeX + GB/T 7714 一键编译与日志审计
    │   ├── tikz_qa.py                       # 原创 MIT TikZ 静态安全与 PDF 碰撞 QA
    │   ├── palette_audit.py / nature.mplstyle / color_palettes.py / _common.py
    │   └── visual_qa.py / check_figure.py
    ├── resources/
    │   ├── latex_template/                  # ctexart + GB/T 7714 论文模板与 refs.bib
    │   ├── tikz_template/                   # Ocean Dusk 原生 TikZ 架构图模板
    │   └── drawio_template/                 # Ocean Dusk 可拖拽 draw.io XML 模板
    └── references/                          # 绘图配方、LaTeX/GB7714 指南与去 AI 味自检清单
```

---

## 开源协议与致谢

本项目原创部分采用 **MIT License**，内置的第三方质检脚本完整保留其原始开源协议（详见 [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)）：
* [K-Dense-AI/scientific-agent-skills](https://github.com/K-Dense-AI/scientific-agent-skills)（MIT）
* [cjh-solver/MathModeling-Skills-Arsenal](https://github.com/cjh-solver/MathModeling-Skills-Arsenal)（Apache-2.0）
* 视觉配色与 TikZ Research Mode 理念受 [Orchestra-Research/AI-Research-SKILLs](https://github.com/Orchestra-Research/AI-Research-SKILLs)（MIT）与 [Patrick-Healy/tikz-diagrams-skill](https://github.com/Patrick-Healy/tikz-diagrams-skill) 启发。
