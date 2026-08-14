# -*- coding: utf-8 -*-
"""漢文ヤマのヤマ対応 週次テストプリント生成 (第1週〜第8週, 問題+解答)"""
import os
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib import colors
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, Table,
                                TableStyle, PageBreak, HRFlowable)
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

pdfmetrics.registerFont(TTFont("IPAG", "/usr/share/fonts/opentype/ipafont-gothic/ipag.ttf"))
pdfmetrics.registerFont(TTFont("IPAPG", "/usr/share/fonts/opentype/ipafont-gothic/ipagp.ttf"))

OUT = os.environ.get("OUT_DIR", ".")

st_title = ParagraphStyle("title", fontName="IPAG", fontSize=15, leading=20,
                          spaceAfter=2)
st_sub = ParagraphStyle("sub", fontName="IPAPG", fontSize=9.5, leading=13,
                        textColor=colors.HexColor("#444444"))
st_sec = ParagraphStyle("sec", fontName="IPAG", fontSize=11.5, leading=16,
                        spaceBefore=10, spaceAfter=4,
                        backColor=colors.HexColor("#eeeeee"),
                        borderPadding=(3, 4, 3, 4))
st_q = ParagraphStyle("q", fontName="IPAPG", fontSize=10.5, leading=17,
                      spaceBefore=3, spaceAfter=1, leftIndent=4)
st_blank = ParagraphStyle("blank", fontName="IPAPG", fontSize=10.5, leading=20,
                          leftIndent=18, textColor=colors.HexColor("#333333"))
st_a = ParagraphStyle("a", fontName="IPAPG", fontSize=10, leading=16,
                      spaceBefore=2, leftIndent=4)
st_note = ParagraphStyle("note", fontName="IPAPG", fontSize=9, leading=13,
                         textColor=colors.HexColor("#555555"), spaceBefore=6)

L = "＿" * 22          # 解答欄(長)
S = "＿" * 12          # 解答欄(短)


def header(story, week, theme, goukei):
    story.append(Paragraph(f"漢文 句法チェックテスト　第{week}週　【{theme}】", st_title))
    t = Table([[Paragraph("『漢文ヤマのヤマ』対応　週末確認テスト", st_sub),
                Paragraph(f"名前：＿＿＿＿＿＿＿＿　　点数：　　　　／{goukei}点", st_sub)]],
              colWidths=[85 * mm, 85 * mm])
    t.setStyle(TableStyle([("VALIGN", (0, 0), (-1, -1), "MIDDLE")]))
    story.append(t)
    story.append(HRFlowable(width="100%", thickness=1.2,
                            color=colors.black, spaceBefore=3, spaceAfter=4))


def section(story, label):
    story.append(Paragraph(label, st_sec))


def q_kuhou(story, i, form, per):
    story.append(Paragraph(f"問{i}　句形「<b>{form}</b>」（各{per}点）", st_q))
    story.append(Paragraph(f"読み：{L}　　意味：{L}", st_blank))


def q_kakikudashi(story, i, hakubun, per):
    story.append(Paragraph(f"問{i}　「<b>{hakubun}</b>」（{per}点）", st_q))
    story.append(Paragraph(f"書き下し文：{'＿' * 34}", st_blank))


def q_yaku(story, i, bun, per):
    story.append(Paragraph(f"問{i}　「<b>{bun}</b>」（{per}点）", st_q))
    story.append(Paragraph(f"現代語訳：{'＿' * 34}", st_blank))
    story.append(Paragraph(f"　　　　　{'＿' * 34}", st_blank))


def ans_line(story, i, text):
    story.append(Paragraph(f"問{i}　{text}", st_a))


# ---------------------------------------------------------------- 各週データ
# 形式: 週番号, テーマ, 学習範囲メモ,
#   kuhou:  [(句形, 読み, 意味)]
#   kaki:   [(白文, 書き下し)]
#   yaku:   [(文, 書き下し, 訳)]
#   fukushu: [("種別", 問題文, 解答)]  種別: kuhou/kaki/other
WEEKS = [
    dict(
        week=1, theme="再読文字・訓読の基礎",
        hani="今週の学習範囲：再読文字（未・将・且・当・応・宜・須・猶・盍）と返り点のルール",
        kuhou=[
            ("未だ〜ず（未）", "いまだ〜ず", "まだ〜ない"),
            ("将に〜んとす（将・且）", "まさに〜んとす", "今にも〜しようとする"),
            ("当に〜べし（当）", "まさに〜べし", "当然〜すべきだ"),
            ("宜しく〜べし（宜）", "よろしく〜べし", "〜するのがよい"),
            ("盍ぞ〜ざる（盍）", "なんぞ〜ざる", "どうして〜しないのか"),
        ],
        kaki=[
            ("未知其人", "未（いま）だ其（そ）の人を知らず。"),
            ("日将暮", "日将（まさ）に暮れんとす。"),
            ("宜見之", "宜（よろ）しく之（これ）を見るべし。"),
        ],
        yaku=[
            ("猶魚之有水也", "猶（な）ほ魚の水有るがごときなり。",
             "ちょうど魚に水があるようなものだ。"),
            ("盍各言爾志", "盍（なん）ぞ各（おのおの）爾（なんぢ）の志を言はざる。",
             "どうしてそれぞれお前たちの志を言わないのか。"),
        ],
        fukushu=None,  # 第1週はウォーミングアップ(返り点)に差し替え
        warmup=[
            ("読<sub><font size=7>レ</font></sub>書", "書を読む。"),
            ("登<sub><font size=7>二</font></sub>高山<sub><font size=7>一</font></sub>", "高山に登る。"),
            ("不<sub><font size=7>レ</font></sub>知<sub><font size=7>レ</font></sub>人", "人を知らず。"),
        ],
    ),
    dict(
        week=2, theme="否定（単純否定・禁止・二重否定・部分否定）",
        hani="今週の学習範囲：不・弗・無・莫・非／勿・毋（禁止）／不可不・無不・未嘗不（二重否定）／部分否定と全部否定",
        kuhou=[
            ("〜に非ず（非）", "〜にあらず", "〜ではない"),
            ("〜勿かれ（勿・毋）", "〜（する）なかれ", "〜するな（禁止）"),
            ("不可不〜", "〜（せ）ざるべからず", "〜しなければならない"),
            ("無不〜", "〜（せ）ざる（は）なし", "〜しないものはない"),
            ("不常〜（部分否定）", "つねには〜ず", "いつも〜するとは限らない"),
        ],
        kaki=[
            ("己所不欲、勿施於人", "己（おのれ）の欲せざる所は、人に施すこと勿（な）かれ。"),
            ("城非不高也", "城高からざるに非（あら）ざるなり。"),
            ("千里馬常有、而伯楽不常有",
             "千里の馬は常に有れども、伯楽は常には有らず。"),
        ],
        yaku=[
            ("吾未嘗見之", "吾（われ）未（いま）だ嘗（かつ）て之を見ず。",
             "私はまだ一度もこれを見たことがない。"),
            ("人無遠慮、必有近憂",
             "人遠き慮（おもんぱか）り無ければ、必ず近き憂（うれ）ひ有り。",
             "人は遠い先々への配慮がなければ、必ず身近な心配事が起こる。"),
        ],
        fukushu=[
            ("kuhou", "再読文字「応」の読みと意味", "読み：まさに〜べし　意味：きっと〜だろう／〜すべきだ"),
            ("kaki", "白文「日将暮」を書き下し文にせよ", "日将（まさ）に暮れんとす。"),
            ("kuhou", "再読文字「須」の読みと意味", "読み：すべからく〜べし　意味：ぜひ〜する必要がある"),
        ],
    ),
    dict(
        week=3, theme="疑問（疑問詞・文末の助字）",
        hani="今週の学習範囲：何・誰・孰・安・悪・焉／何如・如何・何以・幾何／文末の乎・耶・邪・与・哉",
        kuhou=[
            ("何如", "いかん", "どうであるか（状態・結果を問う）"),
            ("如何", "いかん（せん）", "どうしたらよいか（手段・方法を問う）"),
            ("何を以て（何以）", "なにをもつて（か）", "どうやって／どうして"),
            ("安くにか（安）", "いづくにか", "どこに（場所を問う）"),
            ("幾何", "いくばく", "どれほど（数量・程度を問う）"),
        ],
        kaki=[
            ("子将安之", "子（し）将（まさ）に安（いづ）くにか之（ゆ）かんとする。"),
            ("何以知之", "何を以（もつ）て之を知る。"),
            ("客何好", "客何をか好む。"),
        ],
        yaku=[
            ("以五十歩笑百歩、則何如",
             "五十歩を以て百歩を笑はば、則（すなは）ち何如（いかん）。",
             "五十歩（逃げた者）が百歩（逃げた者）を笑ったとしたら、どうですか。"),
            ("何為泣乎", "何為（なんす）れぞ泣くや。", "どうして泣くのか。"),
        ],
        fukushu=[
            ("kuhou", "「勿」の読みと意味", "読み：〜（する）なかれ　意味：〜するな（禁止）"),
            ("kaki", "白文「不可不学」を書き下し文にせよ", "学ばざるべからず。"),
            ("kuhou", "再読文字「将」の読みと意味", "読み：まさに〜んとす　意味：今にも〜しようとする"),
        ],
    ),
    dict(
        week=4, theme="反語・詠嘆",
        hani="今週の学習範囲：豈〜乎／安・焉・寧〜乎（んや）／何〜之有／不亦〜乎／敢へて〜ざらんや／嗚呼・豈に〜ずや（詠嘆）",
        kuhou=[
            ("豈に〜んや（豈〜乎）", "あに〜んや", "どうして〜だろうか、いや〜ない"),
            ("不亦〜乎", "また〜ずや", "なんと〜ではないか（詠嘆）"),
            ("安くんぞ〜んや（反語）", "いづくんぞ〜んや", "どうして〜だろうか、いや〜ない"),
            ("何の〜か之れ有らん（何〜之有）", "なんの〜かこれあらん", "どうして〜があろうか、いや〜ない"),
            ("嗚呼", "ああ", "ああ（詠嘆）"),
        ],
        kaki=[
            ("燕雀安知鴻鵠之志哉",
             "燕雀（えんじやく）安（いづ）くんぞ鴻鵠（こうこく）の志を知らんや。"),
            ("学而時習之、不亦説乎",
             "学びて時に之を習ふ、亦（また）説（よろこ）ばしからずや。"),
            ("王侯将相寧有種乎",
             "王侯将相（おうこうしやうしやう）寧（いづ）くんぞ種有らんや。"),
        ],
        yaku=[
            ("割鶏焉用牛刀", "鶏（にはとり）を割（さ）くに焉（いづ）くんぞ牛刀を用ゐん。",
             "鶏をさばくのに、どうして牛刀を使う必要があろうか、いや必要ない。"),
            ("豈不哀哉", "豈（あ）に哀しからずや。", "なんと悲しいことではないか。"),
        ],
        fukushu=[
            ("kuhou", "「何以」の読みと意味", "読み：なにをもつて（か）　意味：どうやって／どうして"),
            ("kuhou", "「非」の読みと意味", "読み：〜にあらず　意味：〜ではない"),
            ("kaki", "白文「吾未嘗見之」を書き下し文にせよ", "吾未だ嘗て之を見ず。"),
        ],
    ),
    dict(
        week=5, theme="使役・受身",
        hani="今週の学習範囲：使・令・教・遣（使役）／命じて〜しむ／見・被（受身）／為A所B／於による受身",
        kuhou=[
            ("使AB（使役）", "AをしてB（せ）しむ", "AにBさせる"),
            ("令〜（使役）", "〜しむ", "〜させる"),
            ("見る・被る（受身）", "〜る／〜らる", "〜される"),
            ("為A所B（受身）", "AのB（する）ところとなる", "AにBされる"),
            ("〜於A（受身）", "Aに〜る／〜らる", "Aに〜される"),
        ],
        kaki=[
            ("天帝使我長百獣",
             "天帝我（われ）をして百獣に長たらしむ。"),
            ("後則為人所制", "後（おく）るれば則ち人の制する所と為（な）る。"),
            ("信而見疑", "信にして疑はる。"),
        ],
        yaku=[
            ("令人守門", "人をして門を守らしむ。", "人に門を守らせる。"),
            ("労力者治於人", "力を労する者は人に治めらる。",
             "肉体労働をする者は、人に治められる。"),
        ],
        fukushu=[
            ("kuhou", "「豈〜乎」の読みと意味", "読み：あに〜んや　意味：どうして〜だろうか、いや〜ない"),
            ("other", "「何如」と「如何」の意味の違いを説明せよ",
             "何如＝どうであるか（状態を問う）／如何＝どうしたらよいか（手段・方法を問う）"),
            ("kaki", "白文「己所不欲、勿施於人」を書き下し文にせよ",
             "己の欲せざる所は、人に施すこと勿かれ。"),
        ],
    ),
    dict(
        week=6, theme="比較・仮定・限定・累加・抑揚・願望",
        hani="今週の学習範囲：不如・莫如・孰与（比較）／若・苟・雖・縦（仮定）／唯〜のみ・耳・而已（限定）／豈唯（累加）／且つ〜況んや（抑揚）／願・請（願望）",
        kuhou=[
            ("〜に如くは莫し（莫如）", "〜にしくはなし", "〜に及ぶものはない、〜が一番だ"),
            ("A孰与B", "AはBにいづれぞ", "AとBとでは、どちらが〜か"),
            ("〜と雖も（雖）", "〜（と）いへども", "たとえ〜でも／〜ではあるが"),
            ("唯だ〜のみ（唯〜耳）", "ただ〜のみ", "ただ〜だけだ（限定）"),
            ("況んや〜をや（況〜乎）", "いはんや〜をや", "まして〜はなおさらだ（抑揚）"),
        ],
        kaki=[
            ("百聞不如一見", "百聞は一見に如（し）かず。"),
            ("雖千万人、吾往矣", "千万人と雖（いへど）も、吾往かん。"),
            ("直不百歩耳", "直（た）だ百歩ならざるのみ。"),
        ],
        yaku=[
            ("死馬且買之、況生者乎",
             "死馬すら且（か）つ之を買ふ、況（いは）んや生ける者をや。",
             "死んだ馬でさえ買うのだ、まして生きている馬ならなおさら（買う）だ。"),
            ("苟有過、人必知之", "苟（いや）しくも過ち有れば、人必ず之を知る。",
             "もし過ちがあれば、人は必ずそれに気づく。"),
        ],
        fukushu=[
            ("kuhou", "「為A所B」の読みと意味", "読み：AのB（する）ところとなる　意味：AにBされる"),
            ("kuhou", "「不亦〜乎」の読みと意味", "読み：また〜ずや　意味：なんと〜ではないか（詠嘆）"),
            ("kaki", "白文「令人守門」を書き下し文にせよ", "人をして門を守らしむ。"),
        ],
    ),
]

# 第7週(総復習)・第8週(直前final)は形式が違うので別データ
WEEK7 = dict(
    kuhou=[
        ("未だ〜ず（再読文字）", "いまだ〜ず", "まだ〜ない"),
        ("不可不〜（二重否定）", "〜（せ）ざるべからず", "〜しなければならない"),
        ("如何", "いかん（せん）", "どうしたらよいか（手段を問う）"),
        ("豈に〜んや（反語）", "あに〜んや", "どうして〜だろうか、いや〜ない"),
        ("使AB（使役）", "AをしてB（せ）しむ", "AにBさせる"),
        ("為A所B（受身）", "AのB（する）ところとなる", "AにBされる"),
        ("〜に如かず（比較）", "〜にしかず", "〜には及ばない"),
        ("況んや〜をや（抑揚）", "いはんや〜をや", "まして〜はなおさらだ"),
    ],
    kaki=[
        ("未知生、焉知死", "未だ生を知らず、焉（いづ）くんぞ死を知らん。"),
        ("己所不欲、勿施於人", "己の欲せざる所は、人に施すこと勿かれ。"),
        ("天帝使我長百獣", "天帝我をして百獣に長たらしむ。"),
        ("燕雀安知鴻鵠之志哉", "燕雀安くんぞ鴻鵠の志を知らんや。"),
        ("百聞不如一見", "百聞は一見に如かず。"),
    ],
    yaku=[
        ("千里馬常有、而伯楽不常有",
         "千里の馬は常に有れども、伯楽は常には有らず。",
         "千里の馬はいつの世にもいるが、（それを見抜く）伯楽はいつもいるとは限らない。"),
        ("死馬且買之、況生者乎",
         "死馬すら且つ之を買ふ、況んや生ける者をや。",
         "死んだ馬でさえ買うのだ、まして生きている馬ならなおさらだ。"),
        ("学而時習之、不亦説乎",
         "学びて時に之を習ふ、亦説ばしからずや。",
         "学んでは折にふれて復習する、なんとうれしいことではないか。"),
    ],
)

WEEK8 = dict(
    kanshi=[
        ("五言絶句とは、一句が何字で全部で何句の詩か。", "一句が五字、全四句の詩。"),
        ("七言律詩とは、一句が何字で全部で何句の詩か。", "一句が七字、全八句の詩。"),
        ("五言詩で押韻するのは原則としてどの句の末尾か。", "偶数句の末尾（七言詩では第一句の末尾にも押韻する）。"),
        ("律詩で対句になるのは原則としてどの部分か。", "第三句・第四句（頷聯）と第五句・第六句（頸聯）。"),
    ],
    kaki=[
        ("温故而知新", "故（ふる）きを温（たづ）ねて新しきを知る。"),
        ("過而不改、是謂過矣", "過ちて改めざる、是（これ）を過ちと謂（い）ふ。"),
        ("良薬苦於口、而利於病", "良薬は口に苦けれども、病に利あり。"),
        ("少年易老、学難成", "少年老い易（やす）く、学成り難（がた）し。"),
        ("先従隗始", "先（ま）づ隗（くわい）より始めよ。"),
    ],
    goi=[
        ("所以", "ゆゑん", "理由・わけ／手段"),
        ("是以", "ここをもつて", "こういうわけで・だから"),
        ("於是", "ここにおいて", "そこで"),
        ("以為", "おもへらく（〜と）", "〜と思う・考える"),
        ("与", "と／ともに／あたふ／か・や", "〜と／一緒に／与える／（文末で）疑問・反語"),
    ],
    yaku=[
        ("良薬苦於口、而利於病",
         "良薬は口に苦けれども、病に利あり。",
         "よく効く薬は口には苦いが、病気には効きめがある。（忠告は聞きづらいがためになる）"),
        ("先従隗始", "先づ隗より始めよ。",
         "まず（言い出した）この隗から始めなさい。（大事業はまず身近なことから／言い出した者から始めよ）"),
    ],
)


def build_week_1to6(d):
    story = []
    header(story, d["week"], d["theme"], 100)
    story.append(Paragraph(d["hani"], st_note))

    if d["week"] == 1:
        section(story, "① 返り点の練習 ― 次の文を書き下し文にしなさい。（各5点）")
        for i, (hakubun, _) in enumerate(d["warmup"], 1):
            q_kakikudashi(story, i, hakubun, 5)
        base = len(d["warmup"])
    else:
        base = 0

    n = 1 if d["week"] == 1 else 1
    off = base
    section(story, f"{'②' if d['week']==1 else '①'} 句形の知識 ― 次の句形の「読み」と「意味」を書きなさい。（各8点）")
    for i, (form, _, _) in enumerate(d["kuhou"], 1):
        q_kuhou(story, off + i, form, 8)
    off += len(d["kuhou"])

    section(story, f"{'③' if d['week']==1 else '②'} 白文 → 書き下し文 ― 送り仮名・返り点を補って書き下しなさい。（各9点）")
    for i, (hakubun, _) in enumerate(d["kaki"], 1):
        q_kakikudashi(story, off + i, hakubun, 9)
    off += len(d["kaki"])

    section(story, f"{'④' if d['week']==1 else '③'} 現代語訳 ― 次の文を現代語訳しなさい。（各9点）")
    for i, (bun, _, _) in enumerate(d["yaku"], 1):
        q_yaku(story, off + i, bun, 9)
    off += len(d["yaku"])

    if d["fukushu"]:
        section(story, "④ 復習問題（先週までの範囲） ― （各5点）")
        for i, (kind, prob, _) in enumerate(d["fukushu"], 1):
            if kind == "kuhou":
                story.append(Paragraph(f"問{off+i}　{prob}（5点）", st_q))
                story.append(Paragraph(f"読み：{L}　　意味：{L}", st_blank))
            elif kind == "kaki":
                story.append(Paragraph(f"問{off+i}　{prob}（5点）", st_q))
                story.append(Paragraph(f"答え：{'＿' * 34}", st_blank))
            else:
                story.append(Paragraph(f"問{off+i}　{prob}（5点）", st_q))
                story.append(Paragraph(f"答え：{'＿' * 34}", st_blank))
                story.append(Paragraph(f"　　　{'＿' * 34}", st_blank))

    story.append(Paragraph(
        "採点のルール：80点未満だった大問の句形は、来週のテストにもう一度出ます。"
        "まちがえた句形は本の該当ページに付箋を貼っておくこと。", st_note))

    # ------- 解答ページ
    story.append(PageBreak())
    story.append(Paragraph(f"第{d['week']}週　解答", st_title))
    story.append(HRFlowable(width="100%", thickness=1.2, color=colors.black,
                            spaceBefore=2, spaceAfter=4))
    qn = 1
    if d["week"] == 1:
        section(story, "① 返り点の練習")
        for hakubun, ans in d["warmup"]:
            ans_line(story, qn, f"{ans}")
            qn += 1
    section(story, ("②" if d["week"] == 1 else "①") + " 句形の知識")
    for form, yomi, imi in d["kuhou"]:
        ans_line(story, qn, f"「{form}」　読み：{yomi}　／　意味：{imi}")
        qn += 1
    section(story, ("③" if d["week"] == 1 else "②") + " 白文 → 書き下し文")
    for hakubun, ans in d["kaki"]:
        ans_line(story, qn, f"「{hakubun}」　→　{ans}")
        qn += 1
    section(story, ("④" if d["week"] == 1 else "③") + " 現代語訳")
    for bun, kaki, yakubun in d["yaku"]:
        ans_line(story, qn, f"「{bun}」（{kaki}）　→　{yakubun}")
        qn += 1
    if d["fukushu"]:
        section(story, "④ 復習問題")
        for kind, prob, ans in d["fukushu"]:
            ans_line(story, qn, f"{ans}")
            qn += 1
    return story


def build_week7():
    story = []
    header(story, 7, "総復習（第1〜6週の全範囲）", 100)
    story.append(Paragraph(
        "今週の学習範囲：付箋の貼ってある句形の復習＋本書の演習問題。このテストは全範囲から出題します。", st_note))
    off = 0
    section(story, "① 句形の知識 ― 次の句形の「読み」と「意味」を書きなさい。（各6点）")
    for i, (form, _, _) in enumerate(WEEK7["kuhou"], 1):
        q_kuhou(story, i, form, 6)
    off = len(WEEK7["kuhou"])
    section(story, "② 白文 → 書き下し文（各6点）")
    for i, (hakubun, _) in enumerate(WEEK7["kaki"], 1):
        q_kakikudashi(story, off + i, hakubun, 6)
    off += len(WEEK7["kaki"])
    section(story, "③ 現代語訳 ― 書き下し文にしたうえで現代語訳しなさい。（書き下し4点＋訳3点＝各7点強、計22点）")
    for i, (bun, _, _) in enumerate(WEEK7["yaku"], 1):
        story.append(Paragraph(f"問{off+i}　「<b>{bun}</b>」", st_q))
        story.append(Paragraph(f"書き下し文：{'＿' * 32}", st_blank))
        story.append(Paragraph(f"現代語訳　：{'＿' * 32}", st_blank))
    story.append(Paragraph(
        "80点以上で合格。合格したら来週は共通テスト形式の演習（本書巻末＋過去問）に進みます。", st_note))

    story.append(PageBreak())
    story.append(Paragraph("第7週　解答", st_title))
    story.append(HRFlowable(width="100%", thickness=1.2, color=colors.black,
                            spaceBefore=2, spaceAfter=4))
    qn = 1
    section(story, "① 句形の知識")
    for form, yomi, imi in WEEK7["kuhou"]:
        ans_line(story, qn, f"「{form}」　読み：{yomi}　／　意味：{imi}")
        qn += 1
    section(story, "② 白文 → 書き下し文")
    for hakubun, ans in WEEK7["kaki"]:
        ans_line(story, qn, f"「{hakubun}」　→　{ans}")
        qn += 1
    section(story, "③ 現代語訳")
    for bun, kaki, yakubun in WEEK7["yaku"]:
        ans_line(story, qn, f"「{bun}」　書き下し：{kaki}　／　訳：{yakubun}")
        qn += 1
    return story


def build_week8():
    story = []
    header(story, 8, "最終確認（漢詩の知識・頻出句・重要語）", 100)
    story.append(Paragraph(
        "今週の学習範囲：本書の共通テスト型演習＋共通テスト過去問（18〜20分計測）。このテストは仕上げの知識確認です。", st_note))
    off = 0
    section(story, "① 漢詩の知識（各7点）")
    for i, (prob, _) in enumerate(WEEK8["kanshi"], 1):
        story.append(Paragraph(f"問{i}　{prob}（7点）", st_q))
        story.append(Paragraph(f"答え：{'＿' * 32}", st_blank))
    off = len(WEEK8["kanshi"])
    section(story, "② 白文 → 書き下し文 ― 入試頻出の名句（各7点）")
    for i, (hakubun, _) in enumerate(WEEK8["kaki"], 1):
        q_kakikudashi(story, off + i, hakubun, 7)
    off += len(WEEK8["kaki"])
    section(story, "③ 重要語 ― 次の語の「読み」と「意味」を書きなさい。（各5点）")
    for i, (go, _, _) in enumerate(WEEK8["goi"], 1):
        story.append(Paragraph(f"問{off+i}　「<b>{go}</b>」（5点）", st_q))
        story.append(Paragraph(f"読み：{L}　　意味：{L}", st_blank))
    off += len(WEEK8["goi"])
    section(story, "④ 現代語訳（各6点）")
    for i, (bun, _, _) in enumerate(WEEK8["yaku"], 1):
        q_yaku(story, off + i, bun, 6)

    story.append(PageBreak())
    story.append(Paragraph("第8週　解答", st_title))
    story.append(HRFlowable(width="100%", thickness=1.2, color=colors.black,
                            spaceBefore=2, spaceAfter=4))
    qn = 1
    section(story, "① 漢詩の知識")
    for prob, ans in WEEK8["kanshi"]:
        ans_line(story, qn, ans)
        qn += 1
    section(story, "② 白文 → 書き下し文")
    for hakubun, ans in WEEK8["kaki"]:
        ans_line(story, qn, f"「{hakubun}」　→　{ans}")
        qn += 1
    section(story, "③ 重要語")
    for go, yomi, imi in WEEK8["goi"]:
        ans_line(story, qn, f"「{go}」　読み：{yomi}　／　意味：{imi}")
        qn += 1
    section(story, "④ 現代語訳")
    for bun, kaki, yakubun in WEEK8["yaku"]:
        ans_line(story, qn, f"「{bun}」（{kaki}）　→　{yakubun}")
        qn += 1
    return story


def build_plan():
    story = []
    story.append(Paragraph("『漢文ヤマのヤマ パーフェクト版』 8週間 学習計画表", st_title))
    story.append(HRFlowable(width="100%", thickness=1.2, color=colors.black,
                            spaceBefore=2, spaceAfter=6))
    rows = [["週", "学習範囲", "1日のノルマ", "週末テスト"]]
    plan = [
        ("第1週", "再読文字・訓読の基礎（返り点／書き下しのルール）", "見開き2項目＋ドリル（約30分）", "テスト①"),
        ("第2週", "否定（単純否定・禁止・二重否定・部分否定）", "同上", "テスト②"),
        ("第3週", "疑問（疑問詞・文末の助字）", "同上", "テスト③"),
        ("第4週", "反語・詠嘆", "同上", "テスト④"),
        ("第5週", "使役・受身", "同上", "テスト⑤"),
        ("第6週", "比較・仮定・限定・累加・抑揚・願望", "同上", "テスト⑥"),
        ("第7週", "弱点の2周目（付箋の項目のみ）＋漢詩・重要語", "付箋項目の復習（約30分）", "テスト⑦（総復習）"),
        ("第8週", "本書巻末の共通テスト型演習＋過去問2〜3年分（18〜20分計測）", "演習1回分＋やり直し", "テスト⑧（最終確認）"),
    ]
    rows += [[Paragraph(c, ParagraphStyle("cell", fontName="IPAPG", fontSize=9.5, leading=13)) for c in r] for r in plan]
    t = Table(rows, colWidths=[16 * mm, 78 * mm, 48 * mm, 30 * mm], repeatRows=1)
    t.setStyle(TableStyle([
        ("FONTNAME", (0, 0), (-1, 0), "IPAG"),
        ("FONTSIZE", (0, 0), (-1, 0), 10),
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dddddd")),
        ("GRID", (0, 0), (-1, -1), 0.6, colors.HexColor("#888888")),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("TOPPADDING", (0, 0), (-1, -1), 4),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    story.append(t)
    story.append(Spacer(1, 8))
    rules = [
        "<b>毎日のルール（本人）</b>",
        "・例文は白文→書き下し→訳の順で、すらすら言えるまで音読する（音で覚える）。",
        "・ドリルは本に書き込まず、ノートに解く（2周目で使うため）。",
        "・まちがえた項目には付箋を貼る。",
        "<b>週末テストの運用（保護者）</b>",
        "・週1回・15〜20分。80点以上で合格。",
        "・80点未満だった句形は翌週のテストに再出題する（各テストの④復習問題と差し替えてもOK）。",
        "・満点になった項目の付箋は外す → 第7週は付箋の残った項目だけを復習する。",
        "<b>仕上げ（第8週）</b>",
        "・共通テスト過去問（本試験）を2〜3年分、1回18〜20分の時間制限つきで解く。",
        "・まちがえた設問は、本書の該当する「ヤマ」に戻って確認する。",
    ]
    for r in rules:
        story.append(Paragraph(r, ParagraphStyle("rule", fontName="IPAPG",
                                                 fontSize=10, leading=16, spaceBefore=2)))
    return story


def make_pdf(fname, story):
    doc = SimpleDocTemplate(os.path.join(OUT, fname), pagesize=A4,
                            leftMargin=16 * mm, rightMargin=16 * mm,
                            topMargin=14 * mm, bottomMargin=14 * mm,
                            title=fname.replace(".pdf", ""))
    doc.build(story)
    print("OK", fname)


make_pdf("漢文_学習計画表.pdf", build_plan())
for d in WEEKS:
    make_pdf(f"漢文テスト_第{d['week']}週_{d['theme'].split('（')[0].split('・')[0]}.pdf",
             build_week_1to6(d))
make_pdf("漢文テスト_第7週_総復習.pdf", build_week7())
make_pdf("漢文テスト_第8週_最終確認.pdf", build_week8())
