"""Builds Studio Dandan's site (studiodandan.github.io) into docs/, the folder GitHub Pages serves.

    python tools/build.py [--assets D:/dev/nonovariants-assets] [--video] [--no-images]

Writes, under docs/ (only it is served: tools/, src/ and brand/ stay in the repository):
  index.html, assets/         the studio's page: the mark, its games, contact (studio_home below)
  nonovariants/               Nonogram Variants' page in English, ko/ and ja/, with its assets/: fonts cut
                              down to the letters the pages use, screenshots as WebP, and (with --video, or
                              when missing) the trailers' posters; the trailers play from YouTube
  privacy/                    the privacy policy, English, ko/ and ja/ (it covers the game and this site)
  app-ads.txt, .nojekyll      AdMob reads app-ads.txt at the root of the stores' developer website

The game's text lives in STRINGS below; the store copy follows
the game repository's store/store-page.md, including its rule against spoilers: the only rule
named is zones.
"""

import argparse
import html
import json
import shutil
import subprocess
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "src"
OUT = ROOT / "docs"
SITE = "https://studiodandan.github.io"
# Where the game's page and its assets are served, and the privacy policy.
GAME = "/nonovariants/"
GAME_OUT = OUT / "nonovariants"
GAME_ASSETS = GAME + "assets/"
PRIVACY_PATH = "/privacy/"

# Shown in the footer and the privacy pages. Empty: the line is left out.
CONTACT = "hitel00000@gmail.com"
# AdMob publisher ID (the game's app/build.gradle). Google's certification authority ID is fixed.
ADMOB_PUB = "pub-2275249022034306"
UPDATED = "2026-12-11"

LANGS = ("en", "ko", "ja")
SHOTS = ["2-sight", "3-neighbors", "5-arrows", "6-shape", "7-chaos", "4-complete", "9-daily", "10-endless"]

STRINGS = {
    "en": {
        "html_lang": "en",
        "title": "Nonogram Variants",
        "desc": "Nonograms, with rules added. Each chapter adds one more rule to the puzzles you know. About 1,100 puzzles. Coming to Steam and Google Play.",
        "local_name": "",
        "tagline": "Nonograms, with rules added.",
        "status": "Coming to",
        "soon": "Coming soon",
        "nav_trailer": "Trailer",
        "nav_screens": "Screens",
        "nav_privacy": "Privacy",
        "hero_alt": "A zones puzzle, half solved. Lines cut the board into zones, and each zone says how many of its cells are filled.",
        "about_head": "The rules you know, and one more each chapter",
        "about": [
            "The rules of nonograms stay the same: fill cells by the line clues and a picture appears.",
            "But each chapter adds one more rule. Zones, for one: lines are drawn across the board, and each zone says how many of its cells are filled.",
            "The rest is for you to find out.",
        ],
        "features": [
            "About 1,100 puzzles",
            "A short example for every new rule",
            "A new daily puzzle every day",
            "Pencil mode to test a guess and take it back, hints, and undo",
            "English, Korean and Japanese",
        ],
        "trailer_head": "Trailer",
        "video": "NonoVariants-trailer",
        "youtube": "-1tblxOlu3Q",
        "play_trailer": "Play the trailer",
        "yt_note": "Plays from YouTube.",
        "screens_head": "Screens",
        "screen_alt": "Screenshot",
        "lb_prev": "Previous screenshot",
        "lb_next": "Next screenshot",
        "lb_close": "Close",
        "wall_head": "Every puzzle is a picture",
        "wall_body": "Solve one and its colours come back.",
        "privacy": "Privacy policy",
        "contact": "Contact",
        "lang_name": "English",
        "foot": "Studio Dandan. Steam and Google Play are trademarks of their owners.",
    },
    "ko": {
        "html_lang": "ko",
        "title": "변형 노노그램",
        "desc": "노노그램. 규칙이 더해진. 장마다 규칙이 하나씩 더해지는 노노그램, 1100여 판. Steam과 Google Play에 나올 예정입니다.",
        "local_name": "변형 노노그램",
        "tagline": "노노그램. 규칙이 더해진.",
        "status": "출시 예정",
        "soon": "곧 나와요",
        "nav_trailer": "트레일러",
        "nav_screens": "스크린샷",
        "nav_privacy": "개인정보",
        "hero_alt": "절반쯤 푼 구역 판. 판에 선이 그어져 구역으로 나뉘고, 구역마다 칠할 칸의 수가 적혀 있습니다.",
        "about_head": "아는 규칙에, 장마다 하나 더",
        "about": [
            "노노그램의 규칙은 그대로입니다. 줄 숫자대로 칸을 칠하면 그림이 나타납니다.",
            "다만 장마다 규칙이 하나씩 더해집니다. 예를 들면 구역. 판 위에 선이 그어지고, 구역마다 칠할 칸의 수가 적혀 있습니다.",
            "나머지는 직접 확인해 보세요.",
        ],
        "features": [
            "1100여 판",
            "새 규칙마다 짧은 예시 판",
            "매일 바뀌는 오늘의 의뢰",
            "연필(가정해 보고 되돌리기), 힌트, 되돌리기",
            "한국어, 영어, 일본어",
        ],
        "trailer_head": "트레일러",
        "video": "NonoVariants-trailer-ko",
        "youtube": "3Z4p18KXXok",
        "play_trailer": "트레일러 재생",
        "yt_note": "YouTube에서 재생됩니다.",
        "screens_head": "스크린샷",
        "screen_alt": "게임 화면",
        "lb_prev": "이전 스크린샷",
        "lb_next": "다음 스크린샷",
        "lb_close": "닫기",
        "wall_head": "모든 판은 그림입니다",
        "wall_body": "풀면 그림에 색이 돌아옵니다.",
        "privacy": "개인정보처리방침",
        "contact": "문의",
        "lang_name": "한국어",
        "foot": "Studio Dandan. Steam과 Google Play는 각 소유자의 상표입니다.",
    },
    "ja": {
        "html_lang": "ja",
        "title": "変則ノノグラム",
        "desc": "お絵かきロジック。ルールを足して。章ごとにルールがひとつ増えるお絵かきロジック、1100問以上。Steam と Google Play で配信予定。",
        "local_name": "変則ノノグラム",
        "tagline": "お絵かきロジック。ルールを足して。",
        "status": "配信予定",
        "soon": "近日配信",
        "nav_trailer": "トレーラー",
        "nav_screens": "スクリーンショット",
        "nav_privacy": "プライバシー",
        "hero_alt": "半分ほど解いた区画の盤面。盤面に線が引かれて区画に分かれ、区画ごとに塗るマスの数が書かれています。",
        "about_head": "おなじみのルールに、章ごとにひとつ",
        "about": [
            "お絵かきロジックのルールはそのまま。数字どおりにマスを塗ると絵が現れます。",
            "ただし、章ごとにルールがひとつ増えていきます。たとえば区画。盤面に線が引かれ、区画ごとに塗るマスの数が書かれています。",
            "ほかのルールは、ご自分で確かめてください。",
        ],
        "features": [
            "1100問以上",
            "新しいルールごとに短い例題",
            "毎日変わる今日の依頼",
            "鉛筆（仮置きして戻す）、ヒント、取り消し",
            "日本語、英語、韓国語",
        ],
        "trailer_head": "トレーラー",
        "video": "NonoVariants-trailer-ja",
        "youtube": "cwdlqldQ8Wc",
        "play_trailer": "トレーラーを再生",
        "yt_note": "YouTube で再生されます。",
        "screens_head": "スクリーンショット",
        "screen_alt": "ゲーム画面",
        "lb_prev": "前のスクリーンショット",
        "lb_next": "次のスクリーンショット",
        "lb_close": "閉じる",
        "wall_head": "どの問題も一枚の絵",
        "wall_body": "解くと、絵に色が戻ります。",
        "privacy": "プライバシーポリシー",
        "contact": "お問い合わせ",
        "lang_name": "日本語",
        "foot": "Studio Dandan。Steam および Google Play は各所有者の商標です。",
    },
}

# Privacy policy: (heading, [paragraphs]) per language. Facts from the game repository:
# docs/spec/play.md (AdMob, UMP consent, Play Billing, no server), Auto Backup, Steam Cloud.
PRIVACY = {
    "en": {
        "title": "Privacy policy",
        "updated": "Last updated",
        "intro": "This policy covers the game Nonogram Variants on Steam and Google Play, and this website. The developer runs no servers, asks for no account, and does not collect your personal information.",
        "sections": [
            ("Steam version", [
                "The game sends nothing to the developer. Your progress is saved on your computer. If you use Steam Cloud and Steam achievements, Valve stores your saves and achievements under the Steam privacy policy.",
            ]),
            ("Google Play version: ads", [
                "The free version shows ads from Google AdMob. To show and measure ads, Google may collect your device's advertising ID, an approximate location from your IP address, and how you interact with ads. See how Google uses this data at policies.google.com/technologies/partner-sites.",
                "In the EEA, the UK and Switzerland, the game asks for your consent before ads start. You can change your choice at any time from Settings, Privacy options. You can reset or delete your advertising ID in your device's settings.",
                "Ads stop once you buy the full game.",
            ]),
            ("Google Play version: purchases", [
                "The full game is bought through Google Play. Google handles the payment; the developer never sees your payment details. The game only asks Google Play whether the purchase was made, so it can open the chapters.",
            ]),
            ("Your save data", [
                "Progress is kept on your device. Android may back it up to your Google account with its own backup feature, under Google's privacy policy. Uninstalling the game deletes the saves on the device.",
            ]),
            ("Children", [
                "The game is not directed at children under 13, and the developer does not knowingly collect information from them.",
            ]),
            ("This website", [
                "This site uses no cookies and no analytics, and loads nothing from other sites until you play the trailer. The trailer is a YouTube video: when you press play, YouTube's player loads from youtube-nocookie.com, under Google's privacy policy. The site is hosted on GitHub Pages; GitHub may log visitors' IP addresses for security, under the GitHub privacy statement.",
            ]),
            ("Changes", [
                "If this policy changes, the new version is posted on this page with a new date.",
            ]),
        ],
        "contact_line": "Questions about this policy:",
        "back": "Back to the game",
    },
    "ko": {
        "title": "개인정보처리방침",
        "updated": "마지막 수정",
        "intro": "이 방침은 Steam과 Google Play의 게임 「변형 노노그램」(Nonogram Variants)과 이 웹사이트에 적용됩니다. 개발자는 서버를 운영하지 않고, 계정을 요구하지 않으며, 이용자의 개인정보를 수집하지 않습니다.",
        "sections": [
            ("Steam판", [
                "게임은 개발자에게 아무것도 보내지 않습니다. 진행 상황은 컴퓨터에 저장됩니다. Steam 클라우드와 Steam 업적을 쓰면 Valve가 Steam 개인정보 처리방침에 따라 저장 파일과 업적을 보관합니다.",
            ]),
            ("Google Play판: 광고", [
                "무료판에는 Google AdMob 광고가 나옵니다. 광고를 보여 주고 측정하기 위해 Google이 기기의 광고 ID, IP 주소로 추정한 대략적 위치, 광고와의 상호작용 정보를 수집할 수 있습니다. Google이 이 정보를 쓰는 방식은 policies.google.com/technologies/partner-sites에서 볼 수 있습니다.",
                "EEA, 영국, 스위스에서는 광고가 시작되기 전에 동의를 묻습니다. 선택은 언제든 설정의 \u201c개인정보 옵션\u201d에서 바꿀 수 있습니다. 광고 ID는 기기 설정에서 재설정하거나 삭제할 수 있습니다.",
                "전체 해금을 구매하면 광고가 나오지 않습니다.",
            ]),
            ("Google Play판: 구매", [
                "전체 해금은 Google Play로 구매합니다. 결제는 Google이 처리하며 개발자는 결제 정보를 볼 수 없습니다. 게임은 장을 열기 위해 구매했는지만 Google Play에 확인합니다.",
            ]),
            ("저장 데이터", [
                "진행 상황은 기기에 저장됩니다. Android의 백업 기능이 Google의 개인정보처리방침에 따라 Google 계정에 백업할 수 있습니다. 게임을 지우면 기기의 저장 데이터도 지워집니다.",
            ]),
            ("아동", [
                "이 게임은 만 13세 미만 아동을 대상으로 하지 않으며, 개발자는 아동의 정보를 알고서 수집하지 않습니다.",
            ]),
            ("이 웹사이트", [
                "이 사이트는 쿠키와 분석 도구를 쓰지 않고, 트레일러를 재생하기 전에는 다른 사이트에서 아무것도 불러오지 않습니다. 트레일러는 YouTube 영상이라, 재생을 누르면 YouTube 플레이어를 youtube-nocookie.com에서 불러오며 Google의 개인정보처리방침이 적용됩니다. 사이트는 GitHub Pages에서 호스팅되며, GitHub이 보안을 위해 방문자의 IP 주소를 GitHub 개인정보 처리방침에 따라 기록할 수 있습니다.",
            ]),
            ("변경", [
                "방침이 바뀌면 새 날짜와 함께 이 페이지에 올립니다.",
            ]),
        ],
        "contact_line": "이 방침에 대한 문의:",
        "back": "게임 소개로 돌아가기",
    },
    "ja": {
        "title": "プライバシーポリシー",
        "updated": "最終更新日",
        "intro": "このポリシーは、Steam および Google Play のゲーム『変則ノノグラム』（Nonogram Variants）と、このウェブサイトに適用されます。開発者はサーバーを運営せず、アカウントを求めず、利用者の個人情報を収集しません。",
        "sections": [
            ("Steam 版", [
                "ゲームは開発者に何も送信しません。進行状況はお使いのコンピューターに保存されます。Steam クラウドと Steam の実績を使う場合、Valve が Steam のプライバシーポリシーに従ってセーブデータと実績を保管します。",
            ]),
            ("Google Play 版：広告", [
                "無料版には Google AdMob の広告が表示されます。広告の表示と測定のため、Google が端末の広告 ID、IP アドレスから推定したおおよその位置、広告とのやり取りの情報を収集することがあります。Google によるこれらの情報の使い方は policies.google.com/technologies/partner-sites をご覧ください。",
                "EEA、英国、スイスでは、広告が始まる前に同意を確認します。選択は設定の「プライバシー オプション」からいつでも変更できます。広告 ID は端末の設定でリセットまたは削除できます。",
                "フル解放を購入すると広告は表示されません。",
            ]),
            ("Google Play 版：購入", [
                "フル解放は Google Play で購入します。決済は Google が行い、開発者が決済情報を見ることはありません。ゲームは章を開くために、購入済みかどうかだけを Google Play に確認します。",
            ]),
            ("セーブデータ", [
                "進行状況は端末に保存されます。Android のバックアップ機能が、Google のプライバシーポリシーに従って Google アカウントにバックアップすることがあります。ゲームを削除すると端末のセーブデータも削除されます。",
            ]),
            ("お子さま", [
                "このゲームは 13 歳未満のお子さまを対象としておらず、開発者がお子さまの情報を意図して収集することはありません。",
            ]),
            ("このウェブサイト", [
                "このサイトは Cookie や解析ツールを使わず、トレーラーを再生するまでは他のサイトから何も読み込みません。トレーラーは YouTube の動画で、再生を押すと YouTube のプレーヤーを youtube-nocookie.com から読み込み、Google のプライバシーポリシーが適用されます。サイトは GitHub Pages でホストされており、GitHub がセキュリティのために訪問者の IP アドレスを GitHub のプライバシーに関する声明に従って記録することがあります。",
            ]),
            ("変更", [
                "このポリシーを変更した場合は、新しい日付とともにこのページに掲載します。",
            ]),
        ],
        "contact_line": "このポリシーに関するお問い合わせ：",
        "back": "ゲーム紹介に戻る",
    },
}

LINKS = {
    "policies.google.com/technologies/partner-sites": "https://policies.google.com/technologies/partner-sites",
}


def esc(s):
    return html.escape(s, quote=True)


def linkify(s):
    out = esc(s)
    for text, url in LINKS.items():
        out = out.replace(esc(text), f'<a href="{esc(url)}">{esc(text)}</a>')
    return out


def sub(lang):
    return "" if lang == "en" else f"{lang}/"


def home_url(lang):
    """The game's page in `lang`, from the site root."""
    return GAME + sub(lang)


def privacy_url(lang):
    return PRIVACY_PATH + sub(lang)


def lang_menu(lang, url):
    items = []
    for l in LANGS:
        href = url(l)
        name = STRINGS[l]["lang_name"]
        if l == lang:
            items.append(f'<a href="{href}" aria-current="true" lang="{l}">{name}</a>')
        else:
            items.append(f'<a href="{href}" lang="{l}" hreflang="{l}">{name}</a>')
    return '<nav class="langs" aria-label="Language">' + "".join(items) + "</nav>"


def head(lang, title, desc, url):
    t = STRINGS[lang]
    alts = "".join(f'<link rel="alternate" hreflang="{l}" href="{SITE}{url(l)}">' for l in LANGS)
    alts += f'<link rel="alternate" hreflang="x-default" href="{SITE}{url("en")}">'
    a = GAME_ASSETS
    return f"""<!DOCTYPE html>
<html lang="{t['html_lang']}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{SITE}{url(lang)}">
{alts}
<meta property="og:type" content="website">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{SITE}{url(lang)}">
<meta property="og:image" content="{SITE}{a}img/og-{lang}.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#f6f4ef">
<link rel="icon" type="image/png" href="{a}img/icon.png">
<link rel="apple-touch-icon" href="{a}img/icon.png">
<link rel="preload" href="{a}fonts/jost.woff" as="font" type="font/woff" crossorigin>
<link rel="stylesheet" href="{a}site.css">
</head>"""


def logo(lang, tag="h1"):
    local = STRINGS[lang]["local_name"]
    local_html = f'<span class="local">{esc(local)}</span>' if local else ""
    label = "Nonogram Variants" + (f", {local}" if local else "")
    return f"""<{tag} class="logo" aria-label="{esc(label)}">
<span class="clue" aria-hidden="true"><span>5</span><span>1</span><span class="mid">1</span><span>1</span><span>5</span></span>
<span class="name">Nonogram</span>
<span class="variants">variants</span>
{local_html}
</{tag}>"""


def topbar(lang, url, home_links=True):
    t = STRINGS[lang]
    nav = ""
    if home_links:
        nav = f'<a href="#trailer">{esc(t["nav_trailer"])}</a><a href="#screens">{esc(t["nav_screens"])}</a>'
    nav += f'<a href="{privacy_url(lang)}">{esc(t["nav_privacy"])}</a>'
    return f"""<header class="top band">
<a class="mark" href="{home_url(lang)}">Nonogram <span>variants</span></a>
<nav class="sections">{nav}</nav>
{lang_menu(lang, url)}
</header>"""


def footer(lang, url):
    t = STRINGS[lang]
    contact = ""
    if CONTACT:
        contact = f'<p>{esc(t["contact"])}: <a href="mailto:{esc(CONTACT)}">{esc(CONTACT)}</a></p>'
    return f"""<footer class="band foot">
<div class="foot-in">
<div>
<p class="foot-name">Nonogram <span>variants</span></p>
{contact}
<p><a href="{privacy_url(lang)}">{esc(t["privacy"])}</a></p>
<p><a href="/">Studio Dandan</a></p>
</div>
{lang_menu(lang, url)}
<p class="small">© 2026 {esc(t["foot"])}</p>
</div>
</footer>"""


def picture(name, lang, alt, cls="", eager=False, sizes="(min-width: 900px) 50vw, 100vw"):
    src = f"{GAME_ASSETS}img/{lang}/{name}"
    load = 'fetchpriority="high"' if eager else 'loading="lazy"'
    return (f'<img class="{cls}" src="{src}-1920.webp" srcset="{src}-960.webp 960w, {src}-1920.webp 1920w" '
            f'sizes="{sizes}" width="1920" height="1080" alt="{esc(alt)}" {load} decoding="async">')


def home(lang):
    t = STRINGS[lang]
    stores = f"""<div class="stores">
<p class="status">{esc(t['status'])}</p>
<ul>
<li><span class="store">Steam</span><span class="soon">{esc(t['soon'])}</span></li>
<li><span class="store">Google Play</span><span class="soon">{esc(t['soon'])}</span></li>
</ul>
</div>"""
    about = "".join(f"<p>{esc(p)}</p>" for p in t["about"])
    feats = "".join(f"<li>{esc(f)}</li>" for f in t["features"])
    shots = "".join(
        f'<a class="shot" href="{GAME_ASSETS}img/{lang}/{s}-1920.webp">{picture(s, lang, t["screen_alt"], sizes="(min-width: 900px) 33vw, (min-width: 600px) 50vw, 100vw")}</a>'
        for s in SHOTS)
    a = GAME_ASSETS
    body = f"""<body>
{topbar(lang, home_url)}
<main>
<section class="band hero first">
<div class="hero-pic"><img src="{a}img/{lang}/board-1030.webp" srcset="{a}img/{lang}/board-640.webp 640w, {a}img/{lang}/board-1030.webp 1030w" sizes="(min-width: 900px) 46vw, 100vw" width="1030" height="1030" alt="{esc(t['hero_alt'])}" fetchpriority="high" decoding="async"></div>
<div class="hero-text">
{logo(lang)}
<p class="tagline">{esc(t['tagline'])}</p>
{stores}
</div>
</section>
<section class="band about">
<h2>{esc(t['about_head'])}</h2>
<div class="about-body">{about}</div>
<ul class="feats">{feats}</ul>
</section>
<section class="band trailer" id="trailer">
<h2>{esc(t['trailer_head'])}</h2>
{trailer(t, a)}
</section>
<section class="band screens" id="screens">
<h2>{esc(t['screens_head'])}</h2>
<div class="grid">{shots}</div>
{lightbox(t)}
</section>
<section class="wall" style="background-image:url({a}img/{lang}/8-pictures-1920.webp)">
<div class="wall-card"><h2>{esc(t['wall_head'])}</h2><p>{esc(t['wall_body'])}</p></div>
</section>
</main>
{footer(lang, home_url)}
<script src="{a}shots.js" defer></script>
<script src="{a}trailer.js" defer></script>
</body>
</html>
"""
    return head(lang, t["title"] if lang == "en" else f"{t['title']} (Nonogram Variants)", t["desc"], home_url) + "\n" + body


# The trailer is on YouTube (store/youtube.md in the game's repository). Until it is played the page
# shows only its own poster and loads nothing from YouTube; a click puts YouTube's player in its place
# (assets/trailer.js), or, without the script, opens the video on YouTube.
def trailer(t, a):
    vid = t["youtube"]
    return f"""<div class="yt" data-id="{vid}" data-title="{esc(t['trailer_head'])}">
<a class="yt-play" href="https://www.youtube.com/watch?v={vid}" aria-label="{esc(t['play_trailer'])}">
<img src="{a}video/{t['video']}.webp" width="1920" height="1080" alt="" loading="lazy" decoding="async">
<span class="yt-button" aria-hidden="true"><svg viewBox="0 0 24 24"><path d="M8 5.5v13l11-6.5z"/></svg></span>
</a>
</div>
<p class="yt-note">{esc(t['yt_note'])}</p>"""


# The screenshots open large in a dialog and step through one another (assets/shots.js). Without the
# script each one is a plain link to its picture.
ICONS = {
    "prev": '<path d="M15 5l-7 7 7 7"/>',
    "next": '<path d="M9 5l7 7-7 7"/>',
    "close": '<path d="M6 6l12 12M18 6L6 18"/>',
}


def icon_button(cls, label, icon):
    return (f'<button type="button" class="{cls}" aria-label="{esc(label)}">'
            f'<svg viewBox="0 0 24 24" aria-hidden="true">{ICONS[icon]}</svg></button>')


def lightbox(t):
    return f"""<dialog class="lightbox" aria-label="{esc(t['screens_head'])}">
<img class="lb-img" alt="" draggable="false">
{icon_button("lb-prev", t["lb_prev"], "prev")}
{icon_button("lb-next", t["lb_next"], "next")}
{icon_button("lb-close", t["lb_close"], "close")}
<p class="lb-count" aria-live="polite"></p>
</dialog>"""


def privacy(lang):
    t = STRINGS[lang]
    p = PRIVACY[lang]
    secs = "".join(
        f"<section><h2>{esc(h)}</h2>" + "".join(f"<p>{linkify(x)}</p>" for x in paras) + "</section>"
        for h, paras in p["sections"])
    contact = ""
    if CONTACT:
        contact = f'<p class="contact">{esc(p["contact_line"])} <a href="mailto:{esc(CONTACT)}">{esc(CONTACT)}</a></p>'
    body = f"""<body>
{topbar(lang, privacy_url, home_links=False)}
<main class="band doc">
<h1>{esc(p['title'])}</h1>
<p class="meta">{esc(p['updated'])}: <time datetime="{UPDATED}">{UPDATED}</time></p>
<p class="lead">{esc(p['intro'])}</p>
{secs}
{contact}
<p><a href="{home_url(lang)}">{esc(p['back'])}</a></p>
</main>
{footer(lang, privacy_url)}
</body>
</html>
"""
    title = f"{p['title']} | {t['title']}"
    return head(lang, title, p["intro"], privacy_url) + "\n" + body


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8", newline="\n")


def subset_font(src, dest, text, variable_weights=None):
    opts = subset.Options()
    opts.flavor = "woff"
    opts.layout_features = ["*"]
    opts.name_IDs = ["*"]
    opts.notdef_outline = True
    # The source font's timestamp is kept, so a build that changes nothing leaves the fonts alone.
    font = TTFont(src, recalcTimestamp=False)
    sub = subset.Subsetter(opts)
    sub.populate(text=text)
    sub.subset(font)
    dest.parent.mkdir(parents=True, exist_ok=True)
    font.flavor = "woff"
    font.save(dest)
    return dest.stat().st_size


def images(assets):
    for lang in LANGS:
        out = GAME_OUT / "assets/img" / lang
        out.mkdir(parents=True, exist_ok=True)
        for name in ["1-zones", "8-pictures"] + SHOTS:
            src = assets / "steam" / lang / f"{name}.png"
            im = Image.open(src).convert("RGB")
            im.save(out / f"{name}-1920.webp", "WEBP", quality=90, method=6)
            im.resize((960, 540), Image.LANCZOS).save(out / f"{name}-960.webp", "WEBP", quality=88, method=6)
        # The hero: just the board and its clues, cut square from the zones screenshot.
        board = Image.open(assets / "steam" / lang / "1-zones.png").convert("RGB").crop((440, 50, 1470, 1080))
        board.save(out / "board-1030.webp", "WEBP", quality=90, method=6)
        board.resize((640, 640), Image.LANCZOS).save(out / "board-640.webp", "WEBP", quality=88, method=6)
        cap = assets / "steam/capsules/draft-2" / lang / "main_1232x706.png"
        shutil.copyfile(cap, GAME_OUT / "assets/img" / f"og-{lang}.png")
    icon = Image.open(SRC / "icon.png")
    icon.save(GAME_OUT / "assets/img/icon.png")


def videos(assets, force):
    """The trailers' posters: a frame of each, 4 s in. The videos themselves are on YouTube."""
    out = GAME_OUT / "assets/video"
    out.mkdir(parents=True, exist_ok=True)
    for lang in LANGS:
        name = STRINGS[lang]["video"]
        poster = out / f"{name}.webp"
        if force or not poster.exists():
            png = out / f"{name}.png"
            src = assets / "trailer" / f"{name}.mp4"
            subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", "4", "-i", str(src), "-frames:v", "1", str(png)], check=True)
            Image.open(png).convert("RGB").save(poster, "WEBP", quality=85, method=6)
            png.unlink()


# The studio's own page at the root: its mark (brand/), its games and how to reach it. English only.
BRAND = ROOT / "brand"
STUDIO_CSS = """
@font-face{font-family:"Archivo";src:url(/assets/fonts/archivo.woff) format("woff");font-weight:800;font-display:block}
@font-face{font-family:"Jost";src:url(/assets/fonts/jost.woff) format("woff");font-weight:100 900;font-display:swap}
:root{color-scheme:light dark;--bg:light-dark(#f6f4ef,#0f1115);--card:light-dark(#ece9e1,#181b21);--ink:light-dark(#2b2b2b,#eceef2);--sub:light-dark(#57524b,#a9aeb8);--rule:light-dark(#d2cdc3,#2a2e36);--persimmon:light-dark(#e2601f,#ff8a4c)}
*{box-sizing:border-box}
body{margin:0;min-height:100vh;display:flex;flex-direction:column;background:var(--bg);color:var(--ink);font:17px/1.6 "Jost",system-ui,sans-serif}
a{color:inherit;text-underline-offset:.2em}
a:focus-visible{outline:2px solid var(--persimmon);outline-offset:3px;border-radius:4px}
main{flex:1;width:100%;max-width:880px;margin:0 auto;padding:clamp(56px,12vh,120px) max(5vw,20px) 48px}
.lockup{display:grid;justify-items:center;gap:clamp(18px,2.4vw,26px);margin:0 0 clamp(56px,10vh,96px)}
.lockup svg{width:clamp(96px,14vw,132px);height:auto;display:block}
.ink{fill:var(--ink)}.persimmon{fill:var(--persimmon)}
.word{font-family:"Archivo",sans-serif;font-weight:800;font-size:clamp(26px,3.6vw,34px);line-height:.92;letter-spacing:-.01em;text-align:center;margin:0}
.word span{display:block}
h2{font-weight:400;font-size:15px;letter-spacing:.14em;text-transform:uppercase;color:var(--sub);margin:0 0 16px}
.games{list-style:none;margin:0;padding:0;display:grid;gap:14px}
.game{display:flex;gap:20px;align-items:center;padding:18px 20px;border:1px solid var(--rule);border-radius:14px;background:var(--card);text-decoration:none}
.game:hover{border-color:var(--sub)}
.game img{width:72px;height:72px;border-radius:16px;flex:none}
.game b{display:block;font-weight:400;font-size:22px;line-height:1.2}
.game span{display:block;color:var(--sub);font-size:15px}
footer{border-top:1px solid var(--rule);padding:24px max(5vw,20px);display:flex;flex-wrap:wrap;gap:8px 28px;justify-content:center;color:var(--sub);font-size:15px}
footer p{margin:0}
"""

MARK_SVG = ('<svg viewBox="0 0 44 32" role="img" aria-hidden="true">'
            '<path class="ink" d="M0 0H21.4V12H12V20H21.4V32H0Z"/>'
            '<path class="persimmon" d="M22.6 0H44V32H22.6V20H32V12H22.6Z"/></svg>')


def studio_home():
    t = STRINGS["en"]
    desc = "Studio Dandan makes puzzle games. Its first, Nonogram Variants, is coming to Steam and Google Play."
    contact = f'<p><a href="mailto:{esc(CONTACT)}">{esc(CONTACT)}</a></p>' if CONTACT else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Studio Dandan</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{SITE}/">
<meta property="og:type" content="website">
<meta property="og:title" content="Studio Dandan">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{SITE}/">
<meta property="og:image" content="{SITE}/assets/og.png">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#f6f4ef">
<link rel="icon" type="image/png" href="/assets/icon.png">
<link rel="apple-touch-icon" href="/assets/icon.png">
<link rel="preload" href="/assets/fonts/archivo.woff" as="font" type="font/woff" crossorigin>
<link rel="stylesheet" href="/assets/studio.css">
</head>
<body>
<main>
<header class="lockup">
{MARK_SVG}
<h1 class="word" aria-label="Studio Dandan"><span>STUDIO</span><span>DANDAN</span></h1>
</header>
<section aria-labelledby="games">
<h2 id="games">Games</h2>
<ul class="games">
<li><a class="game" href="{home_url('en')}">
<img src="{GAME_ASSETS}img/icon.png" width="72" height="72" alt="">
<div><b>{esc(t['title'])}</b><span>{esc(t['tagline'])}</span><span>{esc(t['status'])} Steam and Google Play</span></div>
</a></li>
</ul>
</section>
</main>
<footer>
{contact}
<p><a href="{privacy_url('en')}">Privacy policy</a></p>
<p>© 2026 Studio Dandan</p>
</footer>
</body>
</html>
"""


def studio_assets(text):
    """The studio page's stylesheet, fonts, icon and link preview, all from brand/."""
    out = OUT / "assets"
    write(out / "studio.css", STUDIO_CSS.lstrip())
    subset_font(BRAND / "source/Archivo-studio.ttf", out / "fonts/archivo.woff", "STUDIODAN")
    latin = "".join(sorted({c for c in text if ord(c) < 0x2000})) + "0123456789"
    subset_font(SRC / "Jost.ttf", out / "fonts/jost.woff", latin)
    shutil.copyfile(SRC / "OFL.txt", out / "fonts/OFL.txt")
    Image.open(BRAND / "avatar-light.png").resize((192, 192), Image.LANCZOS).save(out / "icon.png")
    Image.open(BRAND / "social-preview-light.png").convert("RGB").save(out / "og.png")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--assets", default="D:/dev/nonovariants-assets")
    ap.add_argument("--video", action="store_true", help="remake the trailer posters even if present")
    ap.add_argument("--no-images", action="store_true")
    args = ap.parse_args()
    assets = Path(args.assets)

    # Paths from the site root, without the leading slash.
    pages = {}
    for lang in LANGS:
        pages[home_url(lang).lstrip("/") + "index.html"] = home(lang)
        pages[privacy_url(lang).lstrip("/") + "index.html"] = privacy(lang)
    pages["index.html"] = studio_home()
    for rel, text in pages.items():
        write(OUT / rel, text)

    write(OUT / "app-ads.txt", f"google.com, {ADMOB_PUB}, DIRECT, f08c47fec0942fa0\n")
    write(OUT / ".nojekyll", "")
    # The game's stylesheet names its fonts from the root, so it is pointed at where they are now.
    css = (SRC / "site.css").read_text(encoding="utf-8").replace("url(/assets/", f"url({GAME_ASSETS}")
    write(GAME_OUT / "assets/site.css", css)
    shutil.copyfile(SRC / "shots.js", GAME_OUT / "assets/shots.js")
    shutil.copyfile(SRC / "trailer.js", GAME_OUT / "assets/trailer.js")
    studio_assets(pages["index.html"])

    # Fonts: only the letters the pages use. Jost draws the logo and the Latin of the marks.
    all_text = "".join(pages.values())
    latin = "".join(sorted({c for c in all_text if ord(c) < 0x2000})) + "0123456789"
    ko = "".join(sorted(set(pages["nonovariants/ko/index.html"] + pages["privacy/ko/index.html"])))
    other = "".join(sorted(set(all_text) - set(ko) | set(latin)))
    fonts = GAME_OUT / "assets/fonts"
    sizes = {
        "jost": subset_font(SRC / "Jost.ttf", fonts / "jost.woff", latin),
        "zen": subset_font(SRC / "ZenMaruGothic-Regular.ttf", fonts / "zen.woff", other),
        "gowun": subset_font(SRC / "GowunDodum-subset.ttf", fonts / "gowun.woff", ko + latin),
    }
    shutil.copyfile(SRC / "OFL.txt", fonts / "OFL.txt")

    if not args.no_images:
        images(assets)
        videos(assets, args.video)
    print(json.dumps({"pages": list(pages), "fonts": sizes}, indent=1))


if __name__ == "__main__":
    main()
