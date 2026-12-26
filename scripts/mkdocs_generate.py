#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""MkDocs 钩子：构建/预览前自动补齐 docs/ 下的生成物。

全新克隆时 docs/chapters、docs/images、contents.md、glossary.md 都不在仓库里，
直接运行 mkdocs build / serve 会因 nav 引用了不存在的页面而报警告（--strict 下直接失败）。
本钩子在配置加载阶段调用 scripts/build_site.py 的生成逻辑，把缺的页面与插图补齐；
重复构建时内容不变则不写盘，避免 mkdocs serve 的监听反复触发。
"""
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BUILD_SCRIPT = ROOT / "scripts" / "build_site.py"


def _load_build_site():
    spec = importlib.util.spec_from_file_location("_book_build_site", BUILD_SCRIPT)
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def on_config(config):
    chapters = ROOT / "docs" / "chapters"
    # build_site.py 会先写整章 Markdown，再由 split_sections.py 改成分节页。
    # 已拆分时不再调用 generate：否则每次加载配置都会重新生成整章文件、再拆分，
    # 让 mkdocs serve 监听到文件变化而反复重建。
    build_site = _load_build_site()
    if (
        chapters.is_dir()
        and not list(chapters.glob("*.md"))
        and (ROOT / "docs" / "contents.md").exists()
    ):
        generated = list(chapters.rglob("*.md"))
        if generated:
            book = build_site.load_book()
            sources = [ROOT / "book.yml"] + [ROOT / ch["src"] for ch in book["chapters"]]
            if all(path.exists() for path in sources) and (
                max(path.stat().st_mtime for path in sources)
                <= max(path.stat().st_mtime for path in generated)
            ):
                return config
    build_site.generate(update_config=False, only_missing_images=True)
    scripts = str(ROOT / "scripts")
    if scripts not in sys.path:
        sys.path.insert(0, scripts)
    from split_sections import split_long_chapters
    split_long_chapters()
    return config
