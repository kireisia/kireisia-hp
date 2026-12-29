# -*- coding: utf-8 -*-
"""サイトマップ（sitemap.xml）の正式URLと更新日のテスト"""

import glob
import json
import os
import re
import subprocess
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
import build_blog as bb  # noqa: E402

PAGE = '<header>{h}</header><main>{m}</main><link href="css/site.css?v={v}">'


@pytest.fixture
def site(tmp_path, monkeypatch):
    def git(*args):
        subprocess.run(["git", *args], cwd=tmp_path, check=True, capture_output=True)

    def put(name, **kw):
        text = PAGE.format(**{"h": "メニュー", "m": "本文", "v": "1", **kw})
        (tmp_path / name).write_text(text, encoding="utf-8")

    monkeypatch.setattr(bb, "BASE_DIR", str(tmp_path))
    monkeypatch.setattr(bb, "SITEMAP_PATH", str(tmp_path / "sitemap.xml"))
    monkeypatch.setattr(bb, "MAIN_PAGES", [("index.html", "weekly", "1.0"), ("about.html", "monthly", "0.8")])
    (tmp_path / "sitemap.xml").write_text(
        "".join(
            f"<url><loc>{u}</loc>\n<lastmod>2020-01-0{i}</lastmod></url>"
            for i, u in ((1, bb.SITE_BASE + "/"), (2, bb.SITE_BASE + "/about.html"))
        ),
        encoding="utf-8",
    )
    put("index.html")
    put("about.html")
    git("init", "-q")
    git("add", ".")
    git("-c", "user.name=t", "-c", "user.email=t@example.com", "commit", "-qm", "x")
    return put


def dates():
    return re.findall(r"<lastmod>(.*?)</lastmod>", bb.build_sitemap_xml([]))


def test_unchanged_pages_keep_date(site):
    assert dates() == ["2020-01-01", "2020-01-02"]


def test_only_changed_page_becomes_today(site):
    site("about.html", m="直した本文")
    first, second = dates()
    assert first == "2020-01-01" and second > "2026-01-01"


def test_menu_and_css_number_are_not_an_update(site):
    site("about.html", h="新しいメニュー", v="2")
    assert dates() == ["2020-01-01", "2020-01-02"]


def test_new_page_gets_today(site, monkeypatch):
    site("new.html")
    monkeypatch.setattr(bb, "MAIN_PAGES", [("new.html", "monthly", "0.8")])
    assert dates()[0] > "2026-01-01"


def test_top_page_url_has_no_index_html():
    assert bb.page_url("index.html") == "https://www.kireisia.co.jp/"
    for path in ["sitemap.xml", "llms.txt"] + glob.glob(os.path.join(ROOT, "blog", "*.html")):
        with open(os.path.join(ROOT, path), encoding="utf-8") as f:
            assert "index.html" not in f.read(), path


def test_sitemap_has_no_noindex_page():
    for name, _, _ in bb.MAIN_PAGES:
        with open(os.path.join(ROOT, name), encoding="utf-8") as f:
            assert "noindex" not in f.read().split("</head>")[0], name


@pytest.mark.parametrize("name", ["index.html", "service.html"])
def test_faq_data_matches_the_screen(name):
    """検索向けの「よくある質問」は、画面にある文だけにする"""
    with open(os.path.join(ROOT, name), encoding="utf-8") as f:
        source = f.read()
    body = re.sub(r"<script.*?</script>", "", source, flags=re.S)
    screen = re.sub(r"<[^>]+>|\s", "", body)
    found = 0
    for block in re.findall(r'<script type="application/ld\+json">(.*?)</script>', source, re.S):
        data = json.loads(block)
        for item in data.get("@graph", [data]):
            if item.get("@type") != "FAQPage":
                continue
            for q in item["mainEntity"]:
                found += 1
                assert re.sub(r"\s", "", q["name"]) in screen
                assert re.sub(r"\s", "", q["acceptedAnswer"]["text"]) in screen
    assert found
