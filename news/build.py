#!/usr/bin/env python3
"""AI 뉴스·사건 모음 페이지 생성기.

사용법: 이 폴더의 items.json에 소식을 더한 뒤 `python3 news/build.py`를 실행하면
news/index.html이 새로 만들어집니다. 표준 라이브러리만 씁니다.
"""
import json, re, os, html, zlib

HERE = os.path.dirname(os.path.abspath(__file__))
E = lambda s: html.escape(str(s), quote=True)

CATS = {
    "incident": ("AI 사건·사고", "rose"),
    "physical": ("피지컬 AI·로봇", "teal"),
    "ces": ("CES", "amber"),
    "model": ("새 모델·서비스", "blue"),
    "policy": ("정책·사회", "green"),
}
KIND = {"news": "📰 기사", "video": "▶ 영상", "try": "🧪 체험", "image": "🖼 사진", "audio": "♪ 듣기"}


def fmt_date(d):
    p = d.split("-")
    if len(p) == 3:
        return f"{int(p[0])}년 {int(p[1])}월 {int(p[2])}일"
    if len(p) == 2:
        return f"{int(p[0])}년 {int(p[1])}월"
    return d


def links(ls):
    return "".join(
        f'<a class="lk {E(l.get("kind","news"))}" href="{E(l["url"])}" target="_blank" rel="noopener">{KIND.get(l.get("kind","news"),"")} {E(l["label"])}</a>'
        for l in ls)


def item_id(it):
    return "n-" + it["date"].replace("-", "") + "-" + str(zlib.crc32(it["title"].encode()) % 9973)


def sec_id(no):
    return "s" + re.sub(r"[^0-9]+", "-", no).strip("-")


def book_html(it):
    bk = it.get("book", [])
    wd = it.get("words", [])
    out = ""
    if bk:
        li = "".join(
            f'<li><a class="bk" href="#{sec_id(b["sec"])}">{E(b["sec"])}</a> <b>{E(b["title"])}</b> {E(b["note"])}</li>' if b["sec"].startswith("16")
            else f'<li><span class="bk">{E(b["sec"])}</span> <b>{E(b["title"])}</b> {E(b["note"])}</li>' for b in bk)
        out += f'<h4>📘 책과 연결</h4><ul class="book">{li}</ul>'
    if wd:
        out += '<h4>🔤 용어 풀이</h4><dl class="words">' + "".join(f'<dt>{E(w["t"])}</dt><dd>{E(w["d"])}</dd>' for w in wd) + '</dl>'
    return out


def card(it, extra=""):
    tags = "".join(f'<span class="tag {CATS[c][1]}">{CATS[c][0]}</span>' for c in it["cat"])
    ch = f'<span class="tag ch">책 {E(it["chapter"])}</span>' if it.get("chapter") else ""
    img = ""
    if it.get("image"):
        im = it["image"]
        img = f'<figure><img src="{E(im["src"])}" alt="{E(im.get("alt",""))}" loading="lazy"><figcaption>{E(im.get("credit",""))}</figcaption></figure>'
    det = ""
    if it.get("detail"):
        dt = it["detail"]
        facts = "".join(f"<li>{E(x)}</li>" for x in dt.get("facts", []))
        why = f'<p class="why"><b>왜 중요할까</b> {E(dt["why"])}</p>' if dt.get("why") else ""
        think = f'<p class="think"><b>생각해 볼 질문</b> {E(dt["think"])}</p>' if dt.get("think") else ""
        det = f'<details class="more"><summary>한글로 자세히 보기 · 책과 연결 · 용어 풀이</summary><h4>무슨 일이 있었나</h4><ul class="facts">{facts}</ul>{why}{book_html(it)}{think}</details>'
    easy = f'<p class="easy"><b>쉽게 말하면</b> {E(it["easy"])}</p>' if it.get("easy") else ""
    aid = item_id(it)
    return (f'<article class="item {extra}" id="{aid}" data-cat="{" ".join(it["cat"])}">'
            f'<div class="meta"><time datetime="{E(it["date"])}">{fmt_date(it["date"])}</time>{tags}{ch}</div>'
            f'<h3>{E(it["title"])}</h3>{img}{easy}<p>{E(it["summary"])}</p>{det}<div class="links">{links(it.get("links",[]))}</div></article>')


def feature(f):
    facts = "".join(f"<li>{E(x)}</li>" for x in f.get("facts", []))
    out = [f'<section class="feature" id="{E(f["id"])}">',
           f'<span class="kind">{E(f.get("label", "이달의 사건"))} · 책 {E(f["chapter"])}과 함께 읽기</span>',
           f'<h2>{E(f["title"])}</h2><p class="lead">{E(f["lead"])}</p>']
    if f.get("steps"):
        st = "".join(f'<li><b>{E(a)}</b><span>{E(b)}</span></li>' for a, b in f["steps"])
        out.append(f'<h3>{E(f.get("steps_title", "한눈에 보기"))}</h3><ol class="loop">{st}</ol>')
    if facts:
        out.append(f'<h3>{E(f.get("facts_title", "무슨 일이 있었나"))}</h3><ul class="facts">{facts}</ul>')
    for sec in f.get("sections", []):
        items = "".join(f"<li>{E(x)}</li>" for x in sec["items"])
        out.append(f'<h3>{E(sec["title"])}</h3><ul class="facts">{items}</ul>')
    if f.get("listen"):
        listen = "".join(
            f'<li><a class="play" href="{E(m["url"])}" target="_blank" rel="noopener">♪ {E(m["title"])}</a>'
            f'<span class="by">{E(m["by"])}</span><span class="how">{E(m["how"])}</span></li>' for m in f["listen"])
        out.append('<h3>에이전트들이 만든 음악 듣기</h3><p class="hint">OpenAI 보고서에 실린 음원입니다. 누르면 새 창에서 재생됩니다. 음을 \'기다림\'과 \'쉼\'으로 주고받은 방식에 귀 기울여 들어 보세요.</p>'
                   f'<ul class="listen">{listen}</ul>')
    if f.get("try"):
        tr = "".join(
            f'<li><a class="btn" href="{E(t["url"])}" target="_blank" rel="noopener">🧪 {E(t["label"])}</a><span class="how">{E(t["note"])}</span></li>' for t in f["try"])
        out.append(f'<h3>{E(f.get("try_title", "직접 해 보기"))}</h3><ul class="listen">{tr}</ul>')
    if f.get("film"):
        out.append(f'<div class="why"><b>영화관에서</b> {E(f["film"])}</div>')
    out.append(f'<div class="think"><b>생각해 볼 질문</b> {E(f["think"])}</div>')
    src = " · ".join(f'<a href="{E(x["url"])}" target="_blank" rel="noopener">{E(x["label"])}</a>' for x in f["sources"])
    out.append(f'<p class="src">출처: {src}</p></section>')
    return "\n".join(out)


def rel(t, byt, fby):
    out = [f'<li class="bookref">📘 책 {E(b["sec"])} 「{E(b["title"])}」: {E(b["note"])}</li>' for b in t.get("book", [])]
    out += [f'<li><a href="#{E(f)}">★ 이 페이지 특집: {E(fby[f]["title"])}</a></li>' for f in t.get("feat", []) if f in fby]
    out += [f'<li><a href="#{item_id(byt[r])}">📌 이 페이지 소식: {E(r)}</a></li>' for r in t.get("rel", []) if r in byt]
    out += [f'<li><a href="{E(l["url"])}" target="_blank" rel="noopener">📰 {E(l["label"])}</a></li>' for l in t.get("links", [])]
    return "".join(out)


def terms_html(terms, items, feats):
    byt = {i["title"]: i for i in items}
    fby = {f["id"]: f for f in feats}
    eras, out = [], []
    for t in terms:
        if not eras or eras[-1][0] != t["era"]:
            eras.append((t["era"], []))
        eras[-1][1].append(t)
    ruler = "".join(f'<a href="#era-{i}"><b>{E(e)}</b><span>{E(ts[0]["when"][:4])}{"–" + E(ts[-1]["when"][:4]) if ts[-1]["when"][:4] != ts[0]["when"][:4] else ""}</span></a>' for i, (e, ts) in enumerate(eras))
    for i, (e, ts) in enumerate(eras):
        rows = "".join(
            f'<li><time>{E(fmt_date(t["when"]) if "-" in t["when"] else t["when"] + "년")}</time>'
            f'<details class="tc"><summary><b>{E(t["term"])}</b> <span class="en">{E(t["en"])}</span>'
            f'<p>{E(t["def"])}</p><span class="tag ch">책 {E(t["chapter"])}</span>{"<span class=\"open\">" + ("책과 연결 보기" if t.get("book") else "관련 기사 보기") + "</span>" if rel(t, byt, fby) else ""}</summary>'
            f'<ul class="rel">{rel(t, byt, fby)}</ul></details></li>' for t in ts)
        pre = ts[0].get("pre")
        note = '<p class="pre-note">ChatGPT 이전의 큰 줄기만 골랐습니다. 자세한 이야기는 책의 해당 장에 있습니다.</p>' if pre and (i == 0) else ""
        out.append(f'<div class="era{" pre" if pre else ""}" id="era-{i}"><h3 class="era-h">{"🕰️ " if pre else ""}{E(e)}</h3>{note}<ol class="tl">{rows}</ol></div>')
        if pre and (i + 1 < len(eras)) and not eras[i + 1][1][0].get("pre"):
            out.append('<p class="era-split">▼ 2022년 11월 ChatGPT 이후, 뉴스에 새로 나온 말</p>')
    return f'<nav class="ruler" aria-label="시대 고르기">{ruler}</nav>' + "".join(out)


def book16_html(b, items):
    if not b:
        return ""
    bysec = {}
    for it in items:
        for x in it.get("book", []):
            bysec.setdefault(x["sec"], []).append(it)
    parts = []
    for p in b["parts"]:
        li = []
        for x in p["sec"]:
            rel_items = bysec.get(x["no"], [])
            r = "".join(f'<a href="#{item_id(i)}">{E(i["title"])}</a>' for i in rel_items)
            go = f' <a class="go" href="{E(x["go"])}">더 보기 →</a>' if x.get("go") else ""
            li.append(f'<li id="{sec_id(x["no"])}"><span class="no">{E(x["no"])}</span><b>{E(x["title"])}</b><p>{E(x["easy"])}{go}</p>'
                      + (f'<details class="srel"><summary>이 절과 이어지는 소식 {len(rel_items)}개</summary><div class="rel">{r}</div></details>' if rel_items else "") + '</li>')
        parts.append(f'<div class="b16part"><h3>{E(p["title"])}</h3><ol class="b16">{"".join(li)}</ol></div>')
    web = "".join(f'<a href="{E(w["url"])}">{E(w["label"])}</a>' for w in b.get("web", []))
    return (f'<section id="book16"><h2 class="part">📘 {E(b["title"])}</h2><p class="lead2">{E(b["lead"])}</p>'
            f'<div class="b16grid">{"".join(parts)}</div><div class="links b16web">{web}</div></section>')


def weeks_html(ws, items):
    if not ws:
        return ""
    byt = {i["title"]: i for i in items}
    out = []
    for k, w in enumerate(ws):
        pts = "".join("<li>" + re.sub(r"\((16\.[0-9.~]+)\)", lambda m: "(" + " · ".join(f'<a class="bk" href="#{sec_id(n)}">{n}</a>' for n in m.group(1).split("~")) + ")", E(x)) + "</li>" for x in w["points"])
        r = "".join(f'<a href="#{item_id(byt[t])}">{E(t)}</a>' for t in w.get("rel", []) if t in byt)
        out.append(f'<details class="week" id="{E(w["id"])}"{" open" if k == 0 else ""}><summary><span class="range">{E(w["range"])}</span> <b>{E(w["title"])}</b></summary>'
                   f'<p>{E(w["lead"])}</p><ol class="pts">{pts}</ol><div class="rel">{r}</div></details>')
    return f'<section id="weekly"><h2 class="part">🗞️ 이번 주 AI, 쉽게 읽기</h2><p class="hint">괄호 안 숫자는 책 16장의 관련 절입니다. 누르면 위의 「16장 한눈에」로 갑니다.</p>{"".join(out)}</section>'


def main():
    d = json.load(open(os.path.join(HERE, "items.json"), encoding="utf-8"))
    items = sorted(d["items"], key=lambda x: x["date"], reverse=True)
    chips = '<button class="chip on" data-f="all">전체</button>' + "".join(
        f'<button class="chip {c[1]}" data-f="{k}">{c[0]}</button>' for k, c in CATS.items())
    feats = "".join(feature(f) for f in d.get("features", []))
    fj = "".join(f'<a href="#{E(f["id"])}">{E(f.get("nav", f.get("label", "이달의 사건")))}</a>' for f in d.get("features", []))
    up = "".join(card(i, "up") for i in d.get("upcoming", []))
    ch = "".join(
        f'<li><a href="{E(c["url"])}" target="_blank" rel="noopener"><b>{E(c["title"])}</b><span>{E(c["note"])}</span></a></li>' for c in d.get("channels", []))
    css = open(os.path.join(HERE, "news.css"), encoding="utf-8").read()
    upd = fmt_date(d["updated"])
    page = f'''<!doctype html>
<html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>AI 뉴스·사건 모음 · 영화관으로 간 AI 리터러시</title>
<meta name="description" content="영화관으로 간 AI 리터러시 웹부록: 계속 업데이트하는 AI 뉴스, 사건, 피지컬 AI 로봇 영상, CES 소식">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Gaegu:wght@400;700&family=Gowun+Dodum&display=swap">
<style>{css}</style></head><body><div class="wrap">
<header class="top"><span class="eyebrow">영화관으로 간 AI 리터러시 · 웹부록 · 16장과 함께 보기</span>
<h1>AI 뉴스·사건 모음</h1>
<p class="lead">이 페이지는 책 16장 「AI와 함께 설계하는 미래」의 살아 있는 연장판입니다. 책이 나온 뒤에도 AI 이야기는 계속됩니다. 새로 나온 사건, 피지컬 AI 로봇의 발전, CES 소식, 공개된 영상을 한곳에 모아 계속 더합니다. 영화가 던진 질문이 현실에서 어떻게 이어지는지 함께 살펴보세요.</p>
<p class="upd">마지막 업데이트: {upd}</p>
</header>
<nav class="jump topnav" aria-label="페이지 메뉴"><a class="hot" href="#terms">📅 AI 용어 연대기</a><a class="hot2" href="#weekly">🗞️ 이번 주 AI</a><a href="#book16">📘 16장 한눈에</a>{fj}<a href="#news">소식 모아 보기</a><a href="#photos">로봇 사진</a><a href="#upcoming">다가오는 일</a><a href="#videos">영상 채널</a></nav>
<main>{weeks_html(d.get("weeks", []), items)}{book16_html(d.get("book16"), items)}{feats}
<section id="news"><h2 class="part">소식 모아 보기</h2>
<div class="chips" role="group" aria-label="분류 고르기">{chips}<button class="chip all-open" type="button">모두 펼치기</button></div>
<p class="hint">카드의 「한글로 자세히 보기」를 누르면 소식마다 자세한 한글 요약이 열립니다.</p>
<div class="list">{"".join(card(i) for i in items)}</div></section>
<section id="terms"><h2 class="part">AI 용어 연대기</h2>
<p class="hint">앞부분 🕰️ 두 칸은 앨런 튜링(1950)부터 ChatGPT 직전까지의 굵직한 사건과 용어만 골랐습니다. 그 뒤는 ChatGPT가 나온 2022년 11월부터 뉴스에 새로 나온 말을 나온 때 순서로 모았습니다. 위의 띠에서 시대를 누르면 그 자리로 가고, 용어를 누르면 관련 기사가 열립니다. 기본 용어는 책 부록의 용어 사전을 함께 보세요.</p>
{terms_html(d.get("terms", []), d["items"], d.get("features", []))}</section>
<section id="photos"><h2 class="part">책 속 로봇, 사진으로 보기</h2>
<p class="hint">책에는 로봇 사진 대신 이 주소를 실었습니다. 회사 공식 페이지와 뉴스에서 실제 사진과 영상을 보세요.</p>
<ul class="photos">{"".join(f'<li id="{E(x["id"])}"><span class="tag ch">{E(x["no"])}</span><b>{E(x["title"])}</b>' + "".join(f'<a href="{E(l["url"])}" target="_blank" rel="noopener">📷 {E(l["label"])}</a>' for l in x["links"]) + '</li>' for x in d.get("photos", []))}</ul></section>
<section id="upcoming"><h2 class="part">다가오는 일</h2><div class="list">{up}</div></section>
<section id="videos"><h2 class="part">로봇·AI 영상 채널</h2>
<p class="hint">피지컬 AI 로봇은 글보다 영상으로 보는 편이 훨씬 잘 와닿습니다. 회사 공식 채널의 영상을 골라 보세요.</p>
<ul class="chan">{ch}</ul></section></main>
<footer><p>영화 장면 사진은 싣지 않습니다. 기사·영상·사진은 원래 게시한 곳으로 이어 둡니다. 날짜가 적힌 내용은 그 시점 기준이며, 새 소식이 나오면 고칩니다.</p>
<div class="links"><a href="../">웹부록 첫 화면</a><a href="../story/16/">16장 숨은 이야기</a><a href="../m/ai-risk-report/">16장 리스크 보고서 읽기</a><a href="../m/ai-industry/">12장 숫자로 보는 AI 산업</a></div></footer>
</div>
<script>
document.querySelectorAll('.chip[data-f]').forEach(b=>b.addEventListener('click',()=>{{
  document.querySelectorAll('.chip[data-f]').forEach(x=>x.classList.toggle('on',x===b));
  const f=b.dataset.f;
  document.querySelectorAll('#news .item').forEach(a=>{{a.hidden=!(f==='all'||a.dataset.cat.split(' ').includes(f));}});
}}));
document.querySelectorAll('.rel a[href^="#"]').forEach(a=>a.addEventListener('click',()=>{{const t=document.querySelector(a.getAttribute('href'));if(t){{document.querySelectorAll('.chip[data-f]').forEach(x=>x.classList.toggle('on',x.dataset.f==='all'));document.querySelectorAll('#news .item').forEach(x=>x.hidden=false);const dd=t.querySelector('details.more');if(dd)dd.open=true;}}}}));
const ao=document.querySelector('.all-open');ao.addEventListener('click',()=>{{const open=ao.textContent==='모두 펼치기';document.querySelectorAll('details.more').forEach(d=>d.open=open);ao.textContent=open?'모두 접기':'모두 펼치기';}});
</script></body></html>'''
    open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(page)
    print("news/index.html:", len(items), "items")


if __name__ == "__main__":
    main()
