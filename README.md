# 计算机网络：自顶向下方法 · 中文译注

*Computer Networking: A Top-Down Approach*（第 8 版，James F. Kurose、Keith W. Ross 著）的逐章中文译注，用 MkDocs + Material 构建成可在线阅读的站点。

- **8 章 · 65 节 · 约 32 万字**
- **264 幅插图**（截自原书 PDF，保留英文标注）
- **496 条术语**，集中收录于附录术语表
- 译文以早期译稿为底稿，按体例逐条返工；审阅记录见 [原翻译审阅报告](docs/review.md)

> 译文仅供学习交流，原书版权归作者与 Pearson 所有。仓库不包含原书 PDF。

## 目录结构

```text
c1.md … c8.md        各章译文源文件（MkDocs 章节页由脚本生成）
book.yml             卷与章的注册表（章节标题、卷归属）
mkdocs.yml           站点配置（nav 由 scripts/build_site.py 写入）
images/chNN/         各章插图（fig-N-M.png）
data/glossary.tsv    全书术语表（en / zh / note / chapter）
docs/
  index.md           首页
  about.md           关于本书
  review.md          原翻译审阅报告
  assets/            样式、脚本、字体
  chapters/          构建时生成：章节页
  images/            构建时生成：插图副本
overrides/           Material 主题覆写
scripts/
  build_site.py      生成章节页、目录、术语表、导航
  check_links.py     校验站内链接与锚点
  extract_pdf.py     按章抽取英文原文（需自备 PDF）
  crop_figures.py    从 PDF 裁切插图（需自备 PDF）
.github/workflows/   构建并发布到 GitHub Pages
```

## 本地预览

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt

.venv/bin/mkdocs build --strict            # 构建（钩子会自动生成章节页与插图）
.venv/bin/python scripts/check_links.py    # 0 缺失链接、0 缺失锚点
.venv/bin/mkdocs serve                     # http://127.0.0.1:8000/
```

> `docs/chapters/`、`docs/images/`、`docs/contents.md`、`docs/glossary.md` 是生成物，不入库。`mkdocs.yml` 注册了 `scripts/mkdocs_generate.py` 钩子，构建/预览前会自动补齐，所以全新克隆直接跑 `mkdocs` 即可。
>
> 改动 `book.yml` 的卷章结构或首页统计后，运行 `python scripts/build_site.py` 同步导航与数字。

## 章节

| 卷 | 章 | 标题 |
| --- | --- | --- |
| 第一卷 网络基础 | 1 | 计算机网络与因特网 |
| | 2 | 应用层 |
| | 3 | 运输层 |
| 第二卷 网络核心、链路与安全 | 4 | 网络层：数据平面 |
| | 5 | 网络层：控制平面 |
| | 6 | 链路层与局域网 |
| | 7 | 无线与移动网络 |
| | 8 | 计算机网络中的安全 |

## 发布到 GitHub Pages

1. 把仓库推送到 GitHub 的 `main` 分支；
2. 修改 `mkdocs.yml` 的 `site_url`（以及 `extra.repo`）为本仓库地址；
3. 仓库 Settings → Pages → Source 选择 **GitHub Actions**；
4. 推送后 `.github/workflows/deploy.yml` 会自动构建并发布。

## 说明

- 正文止于各章小结，不译习题、Wireshark 实验与编程作业。
- 图、表编号沿用原书；公式使用 LaTeX，由页面中的 MathJax 渲染（依赖 CDN）。
- 如需重新抽取原文或裁图，请自备原书 PDF，运行 `scripts/extract_pdf.py`、`scripts/crop_figures.py`。
