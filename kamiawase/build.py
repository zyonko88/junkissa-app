#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
「入れ歯が合わない」原因は咬み合わせ 専門サイト
（香川県高松市の咬み合わせ専門 吉本歯科医院）ビルドスクリプト

    python3 build.py

pages.py の PAGES / INDEX を読み込み、このディレクトリに静的HTMLを書き出します。
デザインの調整は assets/style.css、原稿の調整は pages.py、
図解の調整は figures.py で行ってください。
"""

from __future__ import annotations

import html
import json
import pathlib
import re

from pages import INDEX, PAGES

HERE = pathlib.Path(__file__).resolve().parent

# ---------------------------------------------------------------------------
# 医院情報 ── ここを直すと全ページに反映されます
# ---------------------------------------------------------------------------
SITE = {
    # 公開先URL。canonical / OGP / sitemap.xml に使われます。
    # 医院の独自ドメイン配下へ移す際は、ここを書き換えて python3 build.py を再実行してください。
    "url": "https://zyonko88.github.io/junkissa-app/kamiawase/",
    "site_name": "入れ歯が合わない・噛めない｜原因は咬み合わせ｜香川県高松市の咬み合わせ専門 吉本歯科医院",
    "short_name": "入れ歯が合わない・噛めない 専門サイト",
    "corp": "医療法人社団吉翔会",
    "clinic": "吉本歯科医院",
    "director": "吉本彰夫",
    "postal": "761-0113",
    "address": "香川県高松市屋島西町1968-9",
    "address_note": "パワーシティ屋島 西側",
    "tel": "087-818-1118",
    "tel_link": "tel:0878181118",
    "reserve": "https://www.cieasyapo2.ci-medical.com/1967/step1",
    "official": "https://www.8181118.com/",
    "hours_short": "平日 9:15-18:00／水・土は午前のみ",
    "quals": [
        "（一社）日本歯科専門医機構認定　補綴歯科専門医",
        "（公社）日本補綴歯科学会認定　補綴歯科指導医",
    ],
    "catch": "香川県高松市の咬み合わせ専門 吉本歯科医院",
}

HOURS_ROWS = [
    ("9:15 - 12:30", ["●", "●", "●", "●", "●", "●", "-"]),
    ("14:00 - 18:00", ["●", "●", "/", "●", "●", "/", "-"]),
]
HOURS_HEAD = ["月", "火", "水", "木", "金", "土", "日祝"]
HOURS_NOTE = "「/」は休診（水曜・土曜の午後）、「-」は終日休診です。最終受付は各診療時間の30分前となります。"

GNAV = [
    ("index", "トップ"),
    ("why", "合わない理由"),
    ("bone", "顎の骨"),
    ("joint", "顎の関節"),
    ("exam", "検査で分かること"),
]

PAGES_BY_SLUG = {p["slug"]: p for p in PAGES}


def url_of(slug: str) -> str:
    return "index.html" if slug == "index" else f"{slug}.html"


def title_short(slug: str) -> str:
    p = PAGES_BY_SLUG[slug]
    return p.get("nav") or p["tag"]


# ---------------------------------------------------------------------------
# 部品
# ---------------------------------------------------------------------------
def head(title: str, desc: str, canonical: str, jsonld: list) -> str:
    blocks = "\n".join(
        '  <script type="application/ld+json">\n'
        + json.dumps(o, ensure_ascii=False, indent=2)
        + "\n  </script>"
        for o in jsonld
    )
    return f"""<!DOCTYPE html>
<html lang="ja">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{html.escape(title)}</title>
  <meta name="description" content="{html.escape(desc)}">
  <meta name="author" content="{SITE['clinic']}　院長 {SITE['director']}">
  <link rel="canonical" href="{canonical}">
  <meta property="og:type" content="{'website' if canonical == SITE['url'] else 'article'}">
  <meta property="og:site_name" content="{html.escape(SITE['site_name'])}">
  <meta property="og:title" content="{html.escape(title)}">
  <meta property="og:description" content="{html.escape(desc)}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:locale" content="ja_JP">
  <meta name="twitter:card" content="summary_large_image">
  <link rel="icon" href="assets/logo.svg" type="image/svg+xml">
  <link rel="stylesheet" href="assets/style.css">
{blocks}
</head>
<body>
"""


def header(current: str) -> str:
    cur = ' aria-current="page"'
    nav = "\n".join(
        f'        <li><a href="{url_of(s)}"{cur if s == current else ""}>{lbl}</a></li>'
        for s, lbl in GNAV
    )
    return f"""<header class="site-header">
  <div class="wrap site-header__inner">
    <a class="brand" href="index.html">
      <img class="brand__logo" src="assets/logo.svg" alt="{SITE['clinic']}のロゴ" width="46" height="46">
      <span class="brand__text">
        <span class="brand__name">{SITE['clinic']}</span>
        <span class="brand__sub">入れ歯が合わない・噛めない｜{SITE['catch']}</span>
      </span>
    </a>
    <div class="header-actions">
      <a class="header-tel" href="{SITE['tel_link']}">
        <span class="header-tel__label">お電話でのご相談</span>
        <span class="header-tel__num">{SITE['tel']}</span>
        <span class="header-tel__hours">{SITE['hours_short']}</span>
      </a>
      <a class="btn btn--primary" href="{SITE['reserve']}" target="_blank" rel="noopener">WEB予約</a>
    </div>
  </div>
  <nav class="gnav" aria-label="テーマ別ナビゲーション">
    <div class="wrap">
      <ul class="gnav__list">
{nav}
      </ul>
    </div>
  </nav>
</header>
"""


def consult_block(voices: list[str], intro: str) -> str:
    lis = "\n".join(f"      <li>「{html.escape(v)}」</li>" for v in voices)
    return f"""<section class="consult" aria-labelledby="consult-h">
  <h2 id="consult-h">「合わない」の原因から確かめたい方へ</h2>
  <ul class="consult__voice">
{lis}
  </ul>
  <p>{intro}</p>
  <p>{SITE['clinic']}では、装置の表面を見るところからは始めません。
     <strong>3DデジタルCTによる立体的な診査</strong>と、
     <strong>咬み合わせ（噛む力のかかり方）と顎の位置の検査</strong>を組み合わせて、
     いま口の中で何が起きているかを確かめます。検査の結果は画像をお見せしながらご説明します。
     応急の対応が必要な場合を除き、その日のうちに削ったり型を採ったりすることはありません。</p>
  <div class="consult__actions">
    <a class="consult__tel" href="{SITE['tel_link']}">
      <span>お電話でのご相談・ご予約</span>
      <strong>{SITE['tel']}</strong>
      <span>{SITE['hours_short']}</span>
    </a>
    <a class="btn btn--primary btn--lg" href="{SITE['reserve']}" target="_blank" rel="noopener">24時間WEB予約はこちら</a>
  </div>
</section>
"""


BANNER = f"""<a class="banner" href="{SITE['reserve']}" target="_blank" rel="noopener">
  <strong>ネット予約はこちら</strong>
  <span>{SITE['clinic']}へのネット予約は24時間受け付けています</span>
</a>
"""


def doctor_block() -> str:
    quals = "\n".join(f"        <li>{q}</li>" for q in SITE["quals"])
    return f"""<section class="doctor" aria-labelledby="doctor-h">
  <div class="doctor__figure" aria-hidden="true">
    <svg viewBox="0 0 64 64" width="56" height="56" fill="currentColor">
      <path d="M32 33c7.7 0 14-6.3 14-14S39.7 5 32 5 18 11.3 18 19s6.3 14 14 14zm0 5c-9.6 0-24 4.8-24 14.4V60h48v-7.6C56 42.8 41.6 38 32 38z"/>
    </svg>
  </div>
  <div class="doctor__body">
    <p class="doctor__label" id="doctor-h">院長プロフィール</p>
    <p class="doctor__name"><small>{SITE['clinic']}　院長</small>{SITE['director']}</p>
      <ul class="doctor__quals">
{quals}
      </ul>
    <p>咬み合わせと補綴（入れ歯・被せ物など）を専門分野として、日々の診療にあたっております。
       「何度作り直しても噛めない」「原因が分からない」というご相談を、四国各地からお受けしています。</p>
  </div>
</section>
"""


def clinic_info_block() -> str:
    thead = "".join(f'<th scope="col">{d}</th>' for d in HOURS_HEAD)
    rows = ""
    for label, marks in HOURS_ROWS:
        tds = "".join(f"<td>{m}</td>" for m in marks)
        rows += f'        <tr><th scope="row">{label}</th>{tds}</tr>\n'
    return f"""<div class="clinic-info">
  <div>
    <table class="info-table">
      <tbody>
        <tr><th scope="row">医院名</th><td>{SITE['corp']}　{SITE['clinic']}</td></tr>
        <tr><th scope="row">院長</th><td>{SITE['director']}（補綴歯科専門医・補綴歯科指導医）</td></tr>
        <tr><th scope="row">所在地</th><td>〒{SITE['postal']}　{SITE['address']}<br>{SITE['address_note']}</td></tr>
        <tr><th scope="row">電話</th><td><a href="{SITE['tel_link']}">{SITE['tel']}</a></td></tr>
        <tr><th scope="row">診療内容</th><td>咬み合わせ治療、補綴（被せ物・ブリッジ）、歯周病治療、インプラント、顎関節症のご相談</td></tr>
        <tr><th scope="row">公式サイト</th><td><a href="{SITE['official']}" target="_blank" rel="noopener">{SITE['official']}</a></td></tr>
      </tbody>
    </table>
  </div>
  <div>
    <div class="table-scroll">
      <table class="hours-table">
        <thead><tr><th scope="col">診療時間</th>{thead}</tr></thead>
        <tbody>
{rows}        </tbody>
      </table>
    </div>
    <p class="hours-note">{HOURS_NOTE}</p>
    <p class="hours-note">痛みや傷が強い場合は、その旨をお電話でお伝えください。状況をうかがったうえでご案内します。</p>
  </div>
</div>
"""


def footer() -> str:
    slugs = [p["slug"] for p in PAGES]
    items = "\n".join(f'        <li><a href="{url_of(s)}">{title_short(s)}</a></li>' for s in slugs)
    return f"""<footer class="site-footer">
  <div class="wrap">
    <div class="footer-grid">
      <div class="footer-brand">
        <img class="footer-brand__logo" src="assets/logo-lockup.svg"
             alt="{SITE['clinic']}（YOSHIMOTO DENTAL CLINIC）のロゴ" width="150" height="114">
        <p class="footer-brand__name">{SITE['corp']}　{SITE['clinic']}</p>
        <p>〒{SITE['postal']}　{SITE['address']}<br>TEL <a href="{SITE['tel_link']}">{SITE['tel']}</a></p>
        <p>{SITE['hours_short']}<br>休診：水曜午後・土曜午後・日曜・祝日</p>
      </div>
      <div class="footer-nav">
        <h3>テーマから探す</h3>
        <ul>
{items}
        </ul>
      </div>
      <div class="footer-nav">
        <h3>ご案内</h3>
        <ul>
          <li><a href="index.html">{SITE['short_name']} トップ</a></li>
          <li><a href="index.html#flow">初診の流れ</a></li>
          <li><a href="index.html#clinic">医院情報・診療時間</a></li>
          <li><a href="{SITE['official']}" target="_blank" rel="noopener">{SITE['clinic']} 公式サイト</a></li>
          <li><a href="{SITE['reserve']}" target="_blank" rel="noopener">WEB予約</a></li>
        </ul>
      </div>
    </div>
    <p class="footer-bottom">
      本サイトは{SITE['corp']} {SITE['clinic']}が、入れ歯が合わずお困りの方に向けて情報提供を行うものです。
      掲載内容は一般的な説明であり、診断は個々の状態を検査したうえで行います。
      図版はいずれも仕組みを説明するための模式図で、実際の状態を示すものではありません。<br>
      © {SITE['clinic']}
    </p>
  </div>
</footer>

<div class="sticky-cta">
  <a class="btn btn--brand" href="{SITE['tel_link']}">電話で相談</a>
  <a class="btn btn--primary" href="{SITE['reserve']}" target="_blank" rel="noopener">WEB予約</a>
</div>
</body>
</html>
"""


# ---------------------------------------------------------------------------
# 構造化データ
# ---------------------------------------------------------------------------
def dentist_ld() -> dict:
    return {
        "@context": "https://schema.org",
        "@type": "Dentist",
        "@id": SITE["url"] + "#clinic",
        "name": f"{SITE['corp']} {SITE['clinic']}",
        "alternateName": "吉本歯科医院",
        "url": SITE["official"],
        "telephone": SITE["tel"],
        "medicalSpecialty": "Dentistry",
        "address": {
            "@type": "PostalAddress",
            "postalCode": SITE["postal"],
            "addressRegion": "香川県",
            "addressLocality": "高松市",
            "streetAddress": "屋島西町1968-9",
            "addressCountry": "JP",
        },
        "areaServed": ["高松市", "香川県", "四国"],
        "employee": {
            "@type": "Person",
            "name": SITE["director"],
            "jobTitle": "院長",
            "hasCredential": SITE["quals"],
        },
        "openingHoursSpecification": [
            {"@type": "OpeningHoursSpecification",
             "dayOfWeek": ["Monday", "Tuesday", "Thursday", "Friday"],
             "opens": "09:15", "closes": "12:30"},
            {"@type": "OpeningHoursSpecification",
             "dayOfWeek": ["Monday", "Tuesday", "Thursday", "Friday"],
             "opens": "14:00", "closes": "18:00"},
            {"@type": "OpeningHoursSpecification",
             "dayOfWeek": ["Wednesday", "Saturday"],
             "opens": "09:15", "closes": "12:30"},
        ],
        "knowsAbout": ["咬み合わせ", "補綴歯科", "顎の位置（顎位）", "歯槽骨の吸収",
                       "顎関節症", "入れ歯が合わない原因"],
    }


def faq_ld(faq: list) -> dict:
    return {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {"@type": "Question", "name": q,
             "acceptedAnswer": {"@type": "Answer", "text": strip_tags(a)}}
            for q, a in faq
        ],
    }


def strip_tags(s: str) -> str:
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", s)).strip()


# ---------------------------------------------------------------------------
# 下層ページ
# ---------------------------------------------------------------------------
def render_page(p: dict) -> str:
    slug = p["slug"]
    canonical = SITE["url"] + url_of(slug)
    full_title = f"{p['h1']}｜{SITE['catch']}"

    ld = [
        {
            "@context": "https://schema.org",
            "@type": "MedicalWebPage",
            "@id": canonical,
            "name": p["h1"],
            "description": p["desc"],
            "url": canonical,
            "inLanguage": "ja",
            "about": {"@type": "MedicalCondition", "name": p.get("condition", "咬合異常")},
            "audience": {"@type": "Patient"},
            "publisher": {"@id": SITE["url"] + "#clinic"},
            "author": {"@type": "Person", "name": SITE["director"], "jobTitle": "院長",
                       "hasCredential": SITE["quals"]},
            "isPartOf": {"@type": "WebSite", "name": SITE["site_name"], "url": SITE["url"]},
        },
        {
            "@context": "https://schema.org",
            "@type": "BreadcrumbList",
            "itemListElement": [
                {"@type": "ListItem", "position": 1, "name": SITE["short_name"], "item": SITE["url"]},
                {"@type": "ListItem", "position": 2, "name": p["h1"], "item": canonical},
            ],
        },
        faq_ld(p["faq"]),
        dentist_ld(),
    ]

    out = [head(full_title, p["desc"], canonical, ld), header(slug)]

    out.append(f"""<div class="wrap-narrow">
  <nav class="breadcrumb" aria-label="パンくずリスト">
    <ol>
      <li><a href="index.html">{SITE['short_name']}</a></li>
      <li>{html.escape(p['nav'] or p['tag'])}</li>
    </ol>
  </nav>
  <div class="page-head">
    <p class="page-head__tag">{html.escape(p['tag'])}</p>
    <h1>{p['h1']}</h1>
  </div>
""")

    # リード
    voices = "\n".join(f"      <li>「{html.escape(v)}」</li>" for v in p["voices"])
    out.append(f"""  <div class="lead-box">
    <p>こんにちは。香川県高松市で咬み合わせを専門とする「{SITE['clinic']}」院長の{SITE['director']}です。</p>
    <ul class="voice">
{voices}
    </ul>
{p['lead']}
  </div>
""")

    # 目次
    toc = "\n".join(
        f'      <li><a href="#sec{i}">{html.escape(strip_tags(h2))}</a></li>'
        for i, (h2, _) in enumerate(p["sections"], 1)
    )
    out.append(f"""  <nav class="toc" aria-labelledby="toc-h">
    <p class="toc__title" id="toc-h">この記事の目次</p>
    <ol>
{toc}
      <li><a href="#check">こんな方は一度ご相談ください</a></li>
      <li><a href="#summary">この記事のまとめ</a></li>
      <li><a href="#faq">よくあるご質問</a></li>
    </ol>
  </nav>

  <article class="article">
""")

    for i, (h2, body) in enumerate(p["sections"], 1):
        out.append(f'    <h2 id="sec{i}">{h2}</h2>\n{body}\n')

    out.append("  </article>\n")

    # チェックリスト
    items = "\n".join(f"      <li>{v}</li>" for v in p["checklist"])
    out.append(f"""  <section class="checklist" id="check">
    <h2>こんな方は一度ご相談ください</h2>
    <ul>
{items}
    </ul>
    <p class="checklist__close">{p['checklist_close']}</p>
  </section>
""")

    # まとめ
    items = "\n".join(f"      <li>{v}</li>" for v in p["summary"])
    out.append(f"""  <section class="summary" id="summary">
    <h2>この記事のまとめ</h2>
    <ul>
{items}
    </ul>
  </section>
""")

    # FAQ
    faq = "\n".join(
        f"""    <div class="faq__item">
      <h3 class="faq__q">{html.escape(q)}</h3>
      <div class="faq__a">{a}</div>
    </div>"""
        for q, a in p["faq"]
    )
    out.append(f"""  <section class="faq" id="faq" aria-labelledby="faq-h">
    <h2 id="faq-h" class="sec-h">よくあるご質問</h2>
{faq}
  </section>
""")

    # 相談導線
    out.append(consult_block(p["consult_voices"], p["consult_intro"]))
    out.append(BANNER)
    out.append(doctor_block())

    # 関連ページ
    rel = "\n".join(
        f'      <li><a href="{url_of(s)}">{PAGES_BY_SLUG[s]["h1"]}</a></li>' for s in p["related"]
    )
    out.append(f"""  <section class="related" aria-labelledby="rel-h">
    <h2 id="rel-h" class="sec-h">関連するページ</h2>
    <ul>
{rel}
      <li><a href="index.html">{SITE['short_name']} トップ</a></li>
    </ul>
  </section>
</div>
""")

    out.append(f"""<section class="section section--tint" id="clinic">
  <div class="wrap">
    <div class="section__head">
      <span class="section__label">CLINIC INFORMATION</span>
      <h2>医院情報・診療時間</h2>
    </div>
{clinic_info_block()}
  </div>
</section>
""")

    out.append(footer())
    return "".join(out)


# ---------------------------------------------------------------------------
# トップページ
# ---------------------------------------------------------------------------
def render_index() -> str:
    canonical = SITE["url"]
    ld = [
        {
            "@context": "https://schema.org",
            "@type": "WebSite",
            "@id": SITE["url"] + "#website",
            "name": SITE["site_name"],
            "url": SITE["url"],
            "inLanguage": "ja",
            "publisher": {"@id": SITE["url"] + "#clinic"},
        },
        dentist_ld(),
        {
            "@context": "https://schema.org",
            "@type": "ItemList",
            "name": "「入れ歯が合わない」原因を考えるためのページ一覧",
            "itemListElement": [
                {"@type": "ListItem", "position": i, "name": p["h1"], "url": SITE["url"] + url_of(p["slug"])}
                for i, p in enumerate(PAGES, 1)
            ],
        },
        faq_ld(INDEX["faq"]),
    ]

    out = [head(INDEX["title"], INDEX["desc"], canonical, ld), header("index")]

    facts = "\n".join(f"        <li>{f}</li>" for f in INDEX["hero_facts"])
    out.append(f"""<section class="hero">
  <div class="wrap hero__inner">
    <p class="hero__eyebrow">{SITE['short_name']}</p>
    <h1>{INDEX['h1']}</h1>
    <p class="hero__lead">{INDEX['hero_lead']}</p>
    <div class="hero__cta">
      <a class="btn btn--primary btn--lg" href="#topics">原因を順に読む</a>
      <a class="btn btn--ghost btn--lg" href="{SITE['tel_link']}">電話で相談する（{SITE['tel']}）</a>
    </div>
    <ul class="hero__facts">
{facts}
    </ul>
  </div>
</section>
""")

    # 装置の構造
    out.append(f"""<section class="section" id="structure">
  <div class="wrap wrap-narrow" style="width:min(100% - 40px, 860px);">
    <div class="section__head">
      <span class="section__label">FIRST OF ALL</span>
      <h2>入れ歯は、何の上に乗っているのか</h2>
      <p class="section__desc">{INDEX['structure_lead']}</p>
    </div>
    <div class="article">
{INDEX['structure_body']}
    </div>
  </div>
</section>
""")

    # よくある説明と、確かめておきたいこと
    myths = "\n".join(
        f"""      <div class="myth">
        <p class="myth__q">{html.escape(q)}</p>
        <p class="myth__a">{a}</p>
      </div>"""
        for q, a in INDEX["myths"]
    )
    out.append(f"""<section class="section section--tint" id="myths">
  <div class="wrap wrap-narrow" style="width:min(100% - 40px, 860px);">
    <div class="section__head">
      <span class="section__label">COMMON EXPLANATIONS</span>
      <h2>これまでに受けた説明を、もう一度見てみます</h2>
      <p class="section__desc">{INDEX['myths_desc']}</p>
    </div>
    <div class="myth-list">
{myths}
    </div>
  </div>
</section>
""")

    # テーマ別カード
    cards = "\n".join(
        f"""      <li><a class="symptom-card" href="{url_of(p['slug'])}">
        <span class="symptom-card__tag">{html.escape(p['tag'])}</span>
        <span class="symptom-card__title">{html.escape(p['card_title'])}</span>
        <p class="symptom-card__desc">{html.escape(p['card_desc'])}</p>
        <span class="symptom-card__more">くわしく見る</span>
      </a></li>"""
        for p in PAGES
    )
    out.append(f"""<section class="section" id="topics">
  <div class="wrap">
    <div class="section__head">
      <span class="section__label">TOPICS</span>
      <h2>原因を、順に見ていきます</h2>
      <p class="section__desc">上から順にお読みいただくと、話がつながるようにしています。
         気になるところだけをお読みいただいても構いません。</p>
    </div>
    <ul class="symptom-grid">
{cards}
    </ul>
  </div>
</section>
""")

    # いまお困りの方へ（できること／避けたいこと）
    do = "\n".join(f"        <li>{v}</li>" for v in INDEX["dos"])
    dont = "\n".join(f"        <li>{v}</li>" for v in INDEX["donts"])
    out.append(f"""<section class="section section--tint" id="care">
  <div class="wrap">
    <div class="section__head">
      <span class="section__label">BEFORE YOUR VISIT</span>
      <h2>受診までのあいだに、していただけること</h2>
      <p class="section__desc">{INDEX['care_desc']}</p>
    </div>
    <div class="dos-grid">
      <div class="dos dos--do">
        <h3>していただけること</h3>
        <ul>
{do}
        </ul>
      </div>
      <div class="dos dos--dont">
        <h3>避けていただきたいこと</h3>
        <ul>
{dont}
        </ul>
      </div>
    </div>
    <div class="callout callout--warn" style="margin-top:26px;">
      <p class="callout__title">⚠ 我慢して使い続けないでください</p>
      <p>{INDEX['care_note']}</p>
    </div>
  </div>
</section>
""")

    # 原因の全体像
    rows = ""
    for name, sign, note in INDEX["causes"]:
        rows += f'        <tr><th scope="row">{name}</th><td>{sign}</td><td>{note}</td></tr>\n'
    out.append(f"""<section class="section" id="causes">
  <div class="wrap">
    <div class="section__head">
      <span class="section__label">CAUSES</span>
      <h2>「合わない」の下に隠れているもの</h2>
      <p class="section__desc">{INDEX['causes_desc']}</p>
    </div>
    <div class="table-scroll">
      <table class="tbl">
        <thead><tr><th scope="col">主な要因</th><th scope="col">現れ方の特徴</th><th scope="col">見落とされやすい点</th></tr></thead>
        <tbody>
{rows}        </tbody>
      </table>
    </div>
    <div class="callout callout--note" style="margin-top:26px;">
      <p class="callout__title">◆ 原因はひとつとは限りません</p>
      <p>{INDEX['causes_note']}</p>
    </div>
  </div>
</section>
""")

    # 当院の考え方
    pillars = "\n".join(
        f"""      <div class="pillar">
        <div class="pillar__icon" aria-hidden="true">{icon}</div>
        <h3>{title}</h3>
        <p>{body}</p>
      </div>"""
        for icon, title, body in INDEX["pillars"]
    )
    out.append(f"""<section class="section section--tint" id="approach">
  <div class="wrap">
    <div class="section__head">
      <span class="section__label">OUR APPROACH</span>
      <h2>{SITE['clinic']}が、まず確かめること</h2>
      <p class="section__desc">{INDEX['approach_desc']}</p>
    </div>
    <div class="pillar-grid">
{pillars}
    </div>
  </div>
</section>
""")

    # 初診の流れ
    flow = "\n".join(
        f"""      <li>
        <h3>{title}</h3>
        <p>{body}</p>
      </li>"""
        for title, body in INDEX["flow"]
    )
    out.append(f"""<section class="section" id="flow">
  <div class="wrap wrap-narrow" style="width:min(100% - 40px, 860px);">
    <div class="section__head">
      <span class="section__label">FLOW</span>
      <h2>初診の流れ</h2>
      <p class="section__desc">{INDEX['flow_desc']}</p>
    </div>
    <ol class="flow">
{flow}
    </ol>
  </div>
</section>
""")

    # 医院について
    trust = "\n".join(
        f"""      <li class="trust-card">
        <span class="trust-card__num">{num}</span>
        <span class="trust-card__label">{label}</span>
      </li>"""
        for num, label in INDEX["trust"]
    )
    out.append(f"""<section class="section section--warm" id="about">
  <div class="wrap">
    <div class="section__head">
      <span class="section__label">ABOUT US</span>
      <h2>咬み合わせを専門にしてきた歯科医院です</h2>
      <p class="section__desc">{INDEX['about_desc']}</p>
    </div>
    <ul class="trust-grid">
{trust}
    </ul>
    <div style="margin-top:30px;">{INDEX['about_body']}</div>
  </div>
</section>
""")

    out.append(f"""<div class="wrap-narrow">
{doctor_block()}
""")

    # FAQ
    faq = "\n".join(
        f"""    <div class="faq__item">
      <h3 class="faq__q">{html.escape(q)}</h3>
      <div class="faq__a">{a}</div>
    </div>"""
        for q, a in INDEX["faq"]
    )
    out.append(f"""  <section class="faq" id="faq" aria-labelledby="faq-h">
    <h2 id="faq-h" class="sec-h">よくあるご質問</h2>
{faq}
  </section>
""")

    out.append(consult_block(INDEX["consult_voices"], INDEX["consult_intro"]))
    out.append(BANNER)
    out.append("</div>\n")

    out.append(f"""<section class="section section--tint" id="clinic">
  <div class="wrap">
    <div class="section__head">
      <span class="section__label">CLINIC INFORMATION</span>
      <h2>医院情報・診療時間</h2>
      <p class="section__desc">JR屋島駅・琴電潟元駅からお車で数分。専用駐車場をご用意しています。四国各地からお越しいただいています。</p>
    </div>
{clinic_info_block()}
  </div>
</section>
""")

    out.append(footer())
    return "".join(out)


# ---------------------------------------------------------------------------
# sitemap / robots
# ---------------------------------------------------------------------------
def render_sitemap() -> str:
    urls = [(SITE["url"], "1.0")] + [(SITE["url"] + url_of(p["slug"]), "0.8") for p in PAGES]
    body = "\n".join(
        f"  <url>\n    <loc>{u}</loc>\n    <changefreq>monthly</changefreq>\n    <priority>{pr}</priority>\n  </url>"
        for u, pr in urls
    )
    return ('<?xml version="1.0" encoding="UTF-8"?>\n'
            '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
            f"{body}\n</urlset>\n")


ROBOTS = f"""User-agent: *
Allow: /

# AI検索・LLMクローラーを明示的に許可
User-agent: GPTBot
Allow: /
User-agent: OAI-SearchBot
Allow: /
User-agent: ChatGPT-User
Allow: /
User-agent: PerplexityBot
Allow: /
User-agent: ClaudeBot
Allow: /
User-agent: Claude-Web
Allow: /
User-agent: Google-Extended
Allow: /
User-agent: Applebot-Extended
Allow: /
User-agent: Bingbot
Allow: /

Sitemap: {SITE['url']}sitemap.xml
"""


# ---------------------------------------------------------------------------
def main() -> None:
    (HERE / "index.html").write_text(render_index(), encoding="utf-8")
    print("wrote index.html")
    for p in PAGES:
        (HERE / url_of(p["slug"])).write_text(render_page(p), encoding="utf-8")
        print("wrote", url_of(p["slug"]))
    (HERE / "sitemap.xml").write_text(render_sitemap(), encoding="utf-8")
    (HERE / "robots.txt").write_text(ROBOTS, encoding="utf-8")
    print("wrote sitemap.xml / robots.txt")
    print(f"合計 {len(PAGES) + 1} ページ")


if __name__ == "__main__":
    main()
