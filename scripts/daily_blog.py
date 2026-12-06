import json, re, html, urllib.request, urllib.parse, xml.etree.ElementTree as ET
from pathlib import Path
from datetime import datetime, timezone, timedelta

ROOT = Path(__file__).resolve().parents[1]
KST = timezone(timedelta(hours=9))
TODAY = datetime.now(KST).date()
CFG = json.loads((ROOT / "config/sources.json").read_text(encoding="utf-8"))

def get(url, headers=None):
    req = urllib.request.Request(url, headers={"User-Agent":"DEVLOG-Daily/2.0", **(headers or {})})
    with urllib.request.urlopen(req, timeout=20) as r:
        return r.read()

def clean(s):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", s or ""))).strip()

def rss(source):
    root = ET.fromstring(get(source["url"]))
    found = []
    for node in root.iter():
        if node.tag.split("}")[-1].lower() not in ("item", "entry"):
            continue
        vals = {}
        for child in list(node):
            k = child.tag.split("}")[-1].lower()
            vals[k] = child
        title = clean("".join(vals["title"].itertext())) if "title" in vals else ""
        link = ""
        if "link" in vals:
            link = vals["link"].attrib.get("href") or (vals["link"].text or "")
        descnode = vals.get("description") or vals.get("summary") or vals.get("content")
        desc = clean("".join(descnode.itertext()))[:450] if descnode is not None else ""
        if title and link:
            found.append({"title":title, "url":link.strip(), "summary":desc,
                          "source":source["name"], "category":source["category"], "kind":"article"})
    return found

def github(search):
    q = urllib.parse.urlencode({"q":search["query"],"sort":"updated","order":"desc","per_page":4})
    data = json.loads(get("https://api.github.com/search/repositories?"+q,
                         {"Accept":"application/vnd.github+json"}))
    return [{"title":x["full_name"],"url":x["html_url"],
             "summary":clean(x.get("description") or "소개가 등록되지 않은 공개 저장소입니다."),
             "source":"GitHub","category":"GITHUB","kind":"repo",
             "stars":x.get("stargazers_count",0),"language":x.get("language") or "미지정"}
            for x in data.get("items",[])]

def esc(s): return html.escape(str(s or ""))

def inline(s):
    s = esc(s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    s = re.sub(r"\[(.+?)\]\((https?://[^)]+)\)", r'<a href="\2" target="_blank" rel="noopener">\1</a>', s)
    return s

def render_markdown(md):
    out=[]
    for line in md.splitlines():
        if line.startswith("---") or re.match(r"^(title|date|description):",line): continue
        if line.startswith("# "): out.append("<h1>"+esc(line[2:])+"</h1>")
        elif line.startswith("## "): out.append("<h2>"+esc(line[3:])+"</h2>")
        elif line.startswith("### "): out.append("<h3>"+esc(line[4:])+"</h3>")
        elif line.startswith("> "): out.append("<blockquote>"+esc(line[2:])+"</blockquote>")
        elif line.strip(): out.append("<p>"+inline(line)+"</p>")
    return "\n".join(out)

CSS = """
:root{--bg:#f6f4ef;--paper:#fffefa;--ink:#202a35;--muted:#77818a;--line:#e7e3da;--accent:#d66a43;--navy:#23364a}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--ink);font-family:'Noto Sans KR',sans-serif;line-height:1.85}
a{color:inherit;text-decoration:none}a:hover{color:var(--accent)}.wrap{max-width:1080px;margin:auto;padding:0 25px}
header{border-bottom:1px solid var(--line)}.top{height:76px;display:flex;align-items:center;justify-content:space-between}
.brand{font-weight:800;font-size:23px;letter-spacing:-1px}.brand span{color:var(--accent)}nav{display:flex;gap:24px;color:var(--muted);font-size:14px}
.hero{padding:76px 0 58px;border-bottom:1px solid var(--line)}.eyebrow,.tag{font:500 11px 'DM Mono',monospace;letter-spacing:1.5px;color:var(--accent)}
h1{font-size:clamp(35px,6vw,62px);line-height:1.2;letter-spacing:-2.5px;margin:18px 0;max-width:800px}.hero p{color:var(--muted);max-width:650px}
.feature{background:var(--navy);color:white;border-radius:18px;padding:30px;margin:26px 0 42px;display:flex;justify-content:space-between;gap:20px;align-items:end}.feature p{color:#c4d0dc}.feature .tag{color:#f1a17f}
.pill{border:1px solid #627487;border-radius:99px;padding:7px 13px;white-space:nowrap;font-size:12px}
.section{margin:42px 0 18px}.section h2{font-size:24px;letter-spacing:-1px}.cards{display:grid;grid-template-columns:repeat(2,1fr);gap:16px}
.card{background:var(--paper);border:1px solid var(--line);border-radius:15px;padding:23px;transition:.2s}.card:hover{transform:translateY(-3px);border-color:#d5b6a7}
.card h3{font-size:19px;line-height:1.5;margin:12px 0 8px}.card p{font-size:14px;color:var(--muted)}.meta{font:11px 'DM Mono',monospace;color:var(--muted)}
.article{max-width:780px;margin:55px auto;background:var(--paper);border:1px solid var(--line);border-radius:18px;padding:clamp(25px,6vw,62px)}
.article h1{font-size:clamp(32px,5vw,48px)}.article h2{margin:42px 0 12px;padding-top:15px;border-top:1px solid var(--line);font-size:25px}
.article h3{margin:30px 0 8px;font-size:20px}.article p{color:#45515c;font-size:16px}.article blockquote{border-left:3px solid var(--accent);padding:8px 18px;background:#faf5f0;color:var(--muted)}
.article a{color:#b85432;text-decoration:underline;text-underline-offset:3px}
footer{margin-top:75px;border-top:1px solid var(--line);padding:30px 0 45px;color:var(--muted);font-size:13px}
@media(max-width:650px){.wrap{padding:0 18px}.hero{padding:50px 0 38px}.feature{display:block;padding:23px}.cards{grid-template-columns:1fr}.article{margin:25px 12px;padding:25px 20px}nav{gap:12px;font-size:12px}}
"""

def shell(title, body):
    return """<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>"""+esc(title)+""" | DEVLOG</title><meta name="description" content="개발자의 시선으로 정리하는 기술 노트">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=DM+Mono:wght@400;500&family=Noto+Sans+KR:wght@400;500;700;800&display=swap" rel="stylesheet">
<style>"""+CSS+"""</style></head><body><header><div class="wrap top"><a class="brand" href="index.html">DEV<span>LOG</span></a><nav><a href="index.html">홈</a><a href="archive.html">아카이브</a><a href="about.html">소개</a></nav></div></header>"""+body+"""<footer><div class="wrap">DEVLOG · 기술을 읽고, 경험을 기록하다.<br>공개 자료를 출처와 함께 정리하는 개발 노트</div></footer></body></html>"""

def main():
    items=[]; errors=[]
    for s in CFG["rss"]:
        try: items += rss(s)
        except Exception as e: errors.append(s["name"]+": "+str(e))
    for s in CFG["github_searches"]:
        try: items += github(s)
        except Exception as e: errors.append("GitHub "+s["name"]+": "+str(e))
    unique=[]; seen=set()
    for x in items:
        key=x["url"].split("?")[0]
        if key not in seen: seen.add(key); unique.append(x)
    items=unique[:CFG.get("max_items",10)]
    if not items:
        (ROOT/"data/latest-run.json").write_text(json.dumps({"status":"no_sources","errors":errors},ensure_ascii=False,indent=2),encoding="utf-8")
        raise SystemExit("No source items found; skipped publishing.")
    date=TODAY.isoformat(); slug=TODAY.strftime("%Y-%m-%d")
    title=f"{TODAY:%Y년 %m월 %d일}, 개발자가 챙겨볼 기술 소식"
    intro="오늘은 Java와 Backend, AI 생태계에서 눈여겨볼 만한 업데이트를 모았습니다. 제목만 나열하기보다 어떤 자료인지, 개발자가 어디를 살펴보면 좋을지 중심으로 정리했습니다."
    md=["---",f"title: {title}",f"date: {date}","---","",f"# {title}","",
        "> DEVLOG는 매일의 기술 변화를 놓치지 않도록 출처를 확인하고 핵심을 정리합니다.","",
        "## 오늘의 한 줄","",intro,"","## 오늘 살펴볼 이야기",""]
    for i,x in enumerate(items,1):
        md += [f"### {i}. {x['title']}","",f"**분야** {x['category']} · **출처** {x['source']}",""]
        if x["kind"]=="repo":
            md += [f"GitHub 공개 저장소입니다. 주요 언어는 **{x['language']}**, 현재 공개된 스타는 **{x['stars']:,}개**입니다.",""]
        if x["summary"]: md += [x["summary"],""]
        md += ["**실무에서 살펴볼 점**","",
               "프로젝트에 적용할지 판단하려면 현재 사용 중인 버전과 운영 환경에 어떤 영향을 주는지 먼저 확인하는 편이 좋겠습니다. 특히 공식 문서와 변경 내역을 함께 살펴보세요.","",
               f"[원문 확인하기]({x['url']})",""]
    md += ["## 마무리하며","","기술 소식은 많이 읽는 것보다 내 프로젝트와 연결해 보는 일이 중요합니다. 관심 있는 항목은 원문과 공식 문서를 확인하고, 실제 적용 전에는 작은 테스트 환경에서 검증해 보세요.","",
           "---","","<small>이 글은 공개 RSS 및 GitHub 자료를 바탕으로 자동 편집한 큐레이션입니다. 원문이 최종 기준이며, 확인되지 않은 개인 경험이나 사실을 덧붙이지 않습니다.</small>"]
    mdtext="\n".join(md)
    (ROOT/"content/posts"/(slug+".md")).write_text(mdtext,encoding="utf-8")
    PUBLIC=ROOT/"public"; PUBLIC.mkdir(exist_ok=True)
    article=shell(title,'<main class="article"><article><div class="eyebrow">DAILY BRIEFING · '+date+'</div>'+render_markdown(mdtext)+'</article><p><a href="index.html">← 홈으로 돌아가기</a></p></main>')
    (PUBLIC/(slug+".html")).write_text(article,encoding="utf-8")
    cards="".join('<a class="card" href="'+slug+'.html"><div class="tag">'+esc(x["category"])+'</div><h3>'+esc(x["title"])+'</h3><p>'+esc(x["summary"][:150])+'</p><div class="meta">'+esc(x["source"])+' · 원문 보기 ↗</div></a>' for x in items[:8])
    home='<section class="hero"><div class="wrap"><div class="eyebrow">A DAILY NOTE FOR DEVELOPERS</div><h1>기술을 읽고,<br>경험을 기록하다.</h1><p>빠르게 변하는 개발 기술을 그냥 지나치지 않고, 오늘의 변화와 실무에서 살펴볼 지점을 차분하게 정리합니다.</p></div></section><div class="wrap"><section class="feature"><div><div class="tag">TODAY’S EDITION · '+date+'</div><h2>'+esc(title)+'</h2><p>'+esc(intro)+'</p></div><a class="pill" href="'+slug+'.html">오늘의 글 읽기 →</a></section><div class="section"><div class="eyebrow">LATEST NOTES</div><h2>오늘 살펴볼 이야기</h2></div><div class="cards">'+cards+'</div><div class="section"><div class="eyebrow">EDITOR’S NOTE</div><h2>이 블로그에 대하여</h2><p style="color:var(--muted);max-width:700px">DEVLOG는 Java, Backend, AI, GitHub 생태계의 공개 자료를 모아 출처와 함께 소개하는 개발 노트입니다. 중요한 기술적 판단은 원문과 공식 문서에서 확인할 수 있도록 링크를 제공합니다.</p></div></div>'
    (PUBLIC/"index.html").write_text(shell("개발자의 기술 노트",home),encoding="utf-8")
    about='<main class="article"><div class="eyebrow">ABOUT DEVLOG</div><h1>기술을 읽고,<br>경험을 기록합니다.</h1><p>DEVLOG는 개발자가 매일 마주하는 기술 변화 중 다시 살펴볼 만한 내용을 모아두는 개인 기술 노트입니다.</p><h2>어떻게 만들어지나요?</h2><p>공개 RSS와 GitHub 자료를 수집하고 출처를 보존한 채 읽기 쉬운 브리핑으로 편집합니다. 유료 AI API를 사용하지 않기 때문에 원문에 없는 사실이나 가상의 경험을 만들어 넣지 않습니다.</p></main>'
    (PUBLIC/"about.html").write_text(shell("소개",about),encoding="utf-8")
    (ROOT/"data/latest-run.json").write_text(json.dumps({"date":date,"status":"published","items":len(items),"errors":errors},ensure_ascii=False,indent=2),encoding="utf-8")
    print(f"Published {date}: {len(items)} items")

if __name__=="__main__": main()
