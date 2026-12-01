#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MkDocs 钩子：构建/预览前自动补齐 docs/ 下的生成物。

全新克隆时 docs/chapters、docs/images、contents.md、glossary.md 都不在仓库里，
直接运行 mkdocs build / serve 会因 nav 引用了不存在的页面而报警告（--strict 下直接失败）。
本钩子在配置加载阶段调用 scripts/build_site.py 的生成逻辑，把缺的页面与插图补齐；
重复构建时内容不变则不写盘，避免 mkdocs serve 的监听反复触发。
"""
import importlib.util
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD_SCRIPT = ROOT / "scripts" / "build_site.py"


def _load_build_site():
    spec = importlib.util.spec_from_file_location("_book_build_site", BUILD_SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def on_config(config):
    build_site = _load_build_site()
    build_site.generate(update_config=False, only_missing_images=True)
    return config
