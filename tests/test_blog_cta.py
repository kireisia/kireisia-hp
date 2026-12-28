"""
ブログ記事の一番下の見積もり案内が、カテゴリに合わせて切り替わることのテスト。
対象: build_blog.py の article_cta / render_article_page
作成: 2026-12-27
"""

import os
import sys

import pytest

DEPLOY_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
sys.path.insert(0, os.path.abspath(DEPLOY_DIR))

import build_blog  # noqa: E402

LINE_URL = 'href="https://page.line.me/?accountId=235yilws"'
CONTACT_URL = 'href="../contact.html"'


def page_cta(category):
    """記事ページを作り、見積もり案内の部分（本文の後〜フッターの前）だけを返す"""
    article = {
        "title": "テスト",
        "slug": "test",
        "type": "article",
        "category": category,
        "date": "2026-12-27",
        "description": "説明",
        "lead": "リード",
        "body": "本文",
    }
    page = build_blog.render_article_page(article)
    return page.split("</article>")[1].split("</main>")[0]


@pytest.mark.parametrize(
    "category, service, link",
    [
        ("洗濯機", "洗濯機クリーニング", "washing-machine-cleaning.html"),
        ("浴室・水回り", "水回りクリーニング", "water-cleaning.html"),
        ("エアコン", "エアコンクリーニング", "aircon-cleaning.html"),
    ],
)
def test_カテゴリに合う案内とリンクになる(category, service, link):
    cta = page_cta(category)
    assert f"{service}のご相談・お見積り</h2>" in cta
    assert f'href="../{link}"' in cta
    assert cta.count("cleaning.html") == 1  # 別のサービスのリンクが混ざらない
    assert os.path.exists(os.path.join(DEPLOY_DIR, link))
    assert LINE_URL in cta
    assert CONTACT_URL in cta


def test_決めていないカテゴリは今までの案内のまま():
    cta = page_cta("料金・相場")
    assert "エアコンクリーニングのご相談・お見積り</h2>" in cta
    assert "cleaning.html" not in cta
    assert LINE_URL in cta
    assert CONTACT_URL in cta
