---
title: 关于本书
hide:
  - toc
---

# 关于本书

<div class="chap-en">About This Book</div>

《计算机网络：自顶向下方法》（*Computer Networking: A Top-Down Approach*，第 8 版，James F. Kurose、Keith W. Ross 著）的中文译注。全书 8 章，按原书自顶向下的顺序编排：从应用层出发，经运输层、网络层、链路层，最后到无线网络与网络安全。

## 体例

- 逐段翻译，不删减、不概述；数值、条件与限制照录原文。
- 术语首次出现写作「中文（English）」，其后只用中文；协议名、缩写、标识符保留原文。
- 图号、表号沿用原书；示意图与截图取自原书 PDF 裁切，图中英文标注保留，便于与正文术语对照。
- 每章开头的「本章导读」交代该章的问题线索；每章末尾不附术语表，全书术语集中在[术语表](glossary.md)。
- 不译章末习题、Wireshark 实验与编程作业，正文止于各章小结。

## 来源与质量

- 译文以早期译稿为基础，按项目体例规范逐条返工；审阅过程、问题清单与统计见[原翻译审阅报告](review.md)。
- 英文原文由 <code>scripts/extract_pdf.py</code> 按章抽取，裁图由 <code>scripts/crop_figures.py</code> 完成，成品经 <code>mkdocs build --strict</code> 与 <code>scripts/check_links.py</code> 校验。

## 技术实现

- 源文件：根目录下的 <code>cN.md</code> 与 <code>images/</code> 插图目录。
- 构建：<code>scripts/build_site.py</code> 生成章节页、目录、术语表与导航，MkDocs + Material 渲染。
- 部署：GitHub Actions 构建并发布到 GitHub Pages（见 <code>.github/workflows/deploy.yml</code>）。

本书译文仅供学习交流，不得用于商业用途；原书版权归原作者与 Pearson 所有。
