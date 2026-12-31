#!/usr/bin/env python3
"""AI 뉴스·사건 모음 페이지 생성기.

사용법: 이 폴더의 items.json에 소식을 더한 뒤 `python3 news/build.py`를 실행하면
news/index.html이 새로 만들어집니다. 표준 라이브러리만 씁니다.
"""
import json, os, html, zlib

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
        det = f'<details class="more"><summary>한글로 자세히 보기</summary><h4>무슨 일이 있었나</h4><ul class="facts">{facts}</ul>{why}{think}</details>'
    aid = "n-" + it["date"].replace("-", "") + "-" + str(zlib.crc32(it["title"].encode()) % 9973)
    return (f'<article class="item {extra}" id="{aid}" data-cat="{" ".join(it["cat"])}">'
            f'<div class="meta"><time datetime="{E(it["date"])}">{fmt_date(it["date"])}</time>{tags}{ch}</div>'
            f'<h3>{E(it["title"])}</h3>{img}<p>{E(it["summary"])}</p>{det}<div class="links">{links(it.get("links",[]))}</div></article>')


def feature(f):
    facts = "".join(f"<li>{E(x)}</li>" for x in f["facts"])
    listen = "".join(
        f'<li><a class="play" href="{E(m["url"])}" target="_blank" rel="noopener">♪ {E(m["title"])}</a>'
        f'<span class="by">{E(m["by"])}</span><span class="how">{E(m["how"])}</span></li>' for m in f["listen"])
    tr = "".join(
        f'<li><a class="btn" href="{E(t["url"])}" target="_blank" rel="noopener">🧪 {E(t["label"])}</a><span class="how">{E(t["note"])}</span></li>' for t in f["try"])
    src = " · ".join(f'<a href="{E(s["url"])}" target="_blank" rel="noopener">{E(s["label"])}</a>' for s in f["sources"])
    return f'''<section class="feature" id="{E(f["id"])}">
<span class="kind">이달의 사건 · 책 {E(f["chapter"])}과 함께 읽기</span>
<h2>{E(f["title"])}</h2><p class="lead">{E(f["lead"])}</p>
<h3>무슨 일이 있었나</h3><ul class="facts">{facts}</ul>
<h3>에이전트들이 만든 음악 듣기</h3>
<p class="hint">OpenAI 보고서에 실린 음원입니다. 누르면 새 창에서 재생됩니다. 음을 '기다림'과 '쉼'으로 주고받은 방식에 귀 기울여 들어 보세요.</p>
<ul class="listen">{listen}</ul>
<h3>직접 해 보기</h3><ul class="listen">{tr}</ul>
<div class="think"><b>생각해 볼 질문</b> {E(f["think"])}</div>
<p class="src">출처: {src}</p></section>'''


def main():
    d = json.load(open(os.path.join(HERE, "items.json"), encoding="utf-8"))
    items = sorted(d["items"], key=lambda x: x["date"], reverse=True)
    chips = '<button class="chip on" data-f="all">전체</button>' + "".join(
        f'<button class="chip {c[1]}" data-f="{k}">{c[0]}</button>' for k, c in CATS.items())
    feats = "".join(feature(f) for f in d.get("features", []))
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
<p class="lead">책이 나온 뒤에도 AI 이야기는 계속됩니다. 새로 나온 사건, 피지컬 AI 로봇의 발전, CES 소식, 공개된 영상을 한곳에 모아 계속 더합니다. 영화가 던진 질문이 현실에서 어떻게 이어지는지 함께 살펴보세요.</p>
<p class="upd">마지막 업데이트: {upd}</p>
<nav class="jump"><a href="#eim1">이달의 사건</a><a href="#news">소식 모아 보기</a><a href="#upcoming">다가오는 일</a><a href="#videos">영상 채널</a></nav></header>
<main>{feats}
<section id="news"><h2 class="part">소식 모아 보기</h2>
<div class="chips" role="group" aria-label="분류 고르기">{chips}<button class="chip all-open" type="button">모두 펼치기</button></div>
<p class="hint">카드의 「한글로 자세히 보기」를 누르면 소식마다 자세한 한글 요약이 열립니다.</p>
<div class="list">{"".join(card(i) for i in items)}</div></section>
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
const ao=document.querySelector('.all-open');ao.addEventListener('click',()=>{{const open=ao.textContent==='모두 펼치기';document.querySelectorAll('details.more').forEach(d=>d.open=open);ao.textContent=open?'모두 접기':'모두 펼치기';}});
</script></body></html>'''
    open(os.path.join(HERE, "index.html"), "w", encoding="utf-8").write(page)
    print("news/index.html:", len(items), "items")


if __name__ == "__main__":
    main()
