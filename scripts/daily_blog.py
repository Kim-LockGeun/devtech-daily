#!/usr/bin/env python3
"""Collect public developer sources and generate one source-attributed daily briefing."""
from __future__ import annotations
import datetime as dt
import email.utils
import html
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONFIG = json.loads((ROOT / "config/sources.json").read_text(encoding="utf-8"))
KST = dt.timezone(dt.timedelta(hours=9))
TODAY = dt.datetime.now(KST).date()
DATE = TODAY.isoformat()
USER_AGENT = "DevTechDailyBot/1.0 (GitHub Pages editorial digest)"
MAX_ITEMS = int(CONFIG.get("max_items", 18))
TIMEOUT = int(CONFIG.get("request_timeout_seconds", 20))

def get(url: str, headers: dict | None = None) -> bytes:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, **(headers or {})})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as response:
        return response.read()

def clean_text(value: str, limit: int = 650) -> str:
    value = re.sub(r"(?is)<(script|style).*?>.*?</\1>", " ", value or "")
    value = re.sub(r"(?s)<[^>]+>", " ", value)
    value = html.unescape(value)
    value = re.sub(r"\s+", " ", value).strip()
    if len(value) > limit:
        value = value[:limit].rsplit(" ", 1)[0] + "…"
    return value

def parse_date(value: str | None) -> dt.datetime | None:
    if not value:
        return None
    try:
        parsed = email.utils.parsedate_to_datetime(value)
        if parsed.tzinfo is None:
            parsed = parsed.replace(tzinfo=dt.timezone.utc)
        return parsed
    except Exception:
        try:
            return dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
        except Exception:
            return None

def collect_rss(source: dict) -> list[dict]:
    data = get(source["url"])
    root = ET.fromstring(data)
    entries = []
    # RSS 2.0 and Atom support
    for node in root.findall(".//item") + root.findall(".//{http://www.w3.org/2005/Atom}entry"):
        def child_text(names):
            for name in names:
                found = node.find(name)
                if found is not None and found.text:
                    return found.text.strip()
            return ""
        title = child_text(["title", "{http://www.w3.org/2005/Atom}title"])
        link = child_text(["link"])
        if not link:
            link_node = node.find("{http://www.w3.org/2005/Atom}link")
            if link_node is not None:
                link = link_node.attrib.get("href", "")
        summary = child_text(["description", "summary", "{http://www.w3.org/2005/Atom}summary",
                              "content:encoded", "{http://purl.org/rss/1.0/modules/content/}encoded"])
        published = child_text(["pubDate", "published", "updated",
                                "{http://www.w3.org/2005/Atom}published",
                                "{http://www.w3.org/2005/Atom}updated"])
        if title and link:
            entries.append({
                "title": clean_text(title, 180), "url": link,
                "summary": clean_text(summary), "source": source["name"],
                "category": source["category"], "published": published,
                "kind": "article", "score": 2
            })
    return entries

def collect_github(query: dict) -> list[dict]:
    params = urllib.parse.urlencode({"q": query["q"], "sort": "stars", "order": "desc", "per_page": 5})
    url = "https://api.github.com/search/repositories?" + params
    data = json.loads(get(url, {"Accept":"application/vnd.github+json"}).decode("utf-8"))
    result = []
    for repo in data.get("items", []):
        result.append({
            "title": repo.get("full_name", "GitHub repository"),
            "url": repo.get("html_url", ""),
            "summary": clean_text(repo.get("description") or "저장소 설명이 제공되지 않았습니다."),
            "source": "GitHub", "category": query["category"],
            "published": repo.get("pushed_at", ""),
            "kind": "repository",
            "stars": int(repo.get("stargazers_count", 0)),
            "language": repo.get("language") or "미지정",
            "score": 1
        })
    return result

def unique_items(items: list[dict]) -> list[dict]:
    seen, output = set(), []
    for item in items:
        key = item["url"].rstrip("/").lower()
        if key and key not in seen:
            seen.add(key)
            output.append(item)
    output.sort(key=lambda x: (x.get("published", ""), x.get("score", 0)), reverse=True)
    return output[:MAX_ITEMS]

def md_escape(value: str) -> str:
    return value.replace("|", r"\|").replace("[", r"\[").replace("]", r"\]")

def build_post(items: list[dict]) -> str:
    if not items:
        raise RuntimeError("수집된 자료가 없습니다. 빈 콘텐츠를 발행하지 않습니다.")
    categories = {}
    for item in items:
        categories.setdefault(item["category"], []).append(item)
    lines = [
        "---", f'title: "{DATE} 개발 기술 브리핑: Java · 백엔드 · AI · GitHub"',
        f'date: {DATE}T08:00:00+09:00', "draft: false",
        'description: "공개 기술 뉴스와 GitHub 프로젝트를 출처 링크와 함께 정리한 오늘의 개발 브리핑입니다."',
        'tags: ["개발 브리핑", "Java", "Backend", "AI", "GitHub"]',
        "---", "",
        f"# {DATE} 개발 기술 브리핑", "",
        "> 이 글은 공개 RSS 피드와 GitHub 공개 API에서 수집한 자료를 편집한 데일리 브리핑입니다. 각 항목의 원문 링크에서 세부 내용과 최신 상태를 확인하세요.", "",
        "## 오늘의 수집 요약", "",
        f"- 수집·중복 제거 후 선정한 자료: **{len(items)}건**",
        f"- 포함 분야: **{', '.join(categories.keys())}**", "",
        "## 주요 자료", ""
    ]
    for category, group in categories.items():
        lines += [f"### {category}", ""]
        for item in group:
            lines += [f"#### [{md_escape(item['title'])}]({item['url']})"]
            if item["kind"] == "repository":
                lines.append(f"- GitHub 저장소 · 언어: {item['language']} · 별: {item['stars']:,}")
            else:
                lines.append(f"- 출처: {item['source']}")
            if item.get("summary"):
                lines.append(f"- 요약: {item['summary']}")
            if item.get("published"):
                lines.append(f"- 원문 게시/수정 시각: {item['published']}")
            lines.append("")
    lines += [
        "## 편집자 메모", "",
        "오늘의 자료는 제목, 제공된 설명, 공개 저장소 메타데이터를 기준으로 정리했습니다. 이는 독립적인 기술 검증이나 성능 비교를 의미하지 않습니다. 실제 적용 전에는 공식 문서, 릴리스 노트, 라이선스와 보안 공지를 확인하세요.", "",
        "## 출처 및 이용 안내", "",
        "- 각 제목은 원문으로 연결됩니다. 본문에는 원문 전체를 복제하지 않고 짧은 설명만 포함했습니다.",
        "- 원문 저작권과 이용 조건은 각 제공자의 정책을 따릅니다.",
        "- 자동 수집 결과에는 오류나 오래된 정보가 포함될 수 있습니다.", ""
    ]
    return "\n".join(lines)

def render_html(posts: list[tuple[str, str]]) -> None:
    out = ROOT / "public"
    out.mkdir(exist_ok=True)
    cards = []
    for slug, title in posts:
        cards.append(f'<article><h2><a href="./posts/{slug}/index.html">{html.escape(title)}</a></h2><p>{slug}</p></article>')
    page = """<!doctype html><html lang="ko"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>DevTech Daily</title><style>
:root{color-scheme:light dark}body{font-family:system-ui,-apple-system,sans-serif;max-width:850px;margin:48px auto;padding:0 20px;line-height:1.7}a{color:#3987ff;text-decoration:none}header{border-bottom:1px solid #8885;margin-bottom:28px}article{padding:18px 0;border-bottom:1px solid #8885}.muted{opacity:.7}code{background:#8882;padding:2px 5px;border-radius:4px}</style></head><body>
<header><h1><a href="./index.html">DevTech Daily</a></h1><p class="muted">매일 한 편, 개발 기술 자료를 출처와 함께 정리합니다.</p></header><main>""" + "\n".join(cards) + """</main><footer class="muted"><p>자동 수집 콘텐츠입니다. 적용 전 원문과 공식 문서를 확인하세요.</p></footer></body></html>"""
    (out / "index.html").write_text(page, encoding="utf-8")
    for slug, title in posts:
        md = (ROOT / "content" / "posts" / f"{slug}.md").read_text(encoding="utf-8")
        body = []
        in_code = False
        for line in md.splitlines():
            if line.strip() == "---":
                continue
            if line.startswith("# "):
                body.append("<h1>" + html.escape(line[2:]) + "</h1>")
            elif line.startswith("## "):
                body.append("<h2>" + html.escape(line[3:]) + "</h2>")
            elif line.startswith("### "):
                body.append("<h3>" + html.escape(line[4:]) + "</h3>")
            elif line.startswith("#### "):
                m = re.match(r"#### \[(.*?)\]\((.*?)\)", line)
                if m: body.append(f'<h4><a href="{html.escape(m.group(2), quote=True)}">{html.escape(m.group(1))}</a></h4>')
                else: body.append("<h4>"+html.escape(line[5:])+"</h4>")
            elif line.startswith("> "):
                body.append("<blockquote>"+html.escape(line[2:])+"</blockquote>")
            elif line.startswith("- "):
                body.append("<p>• "+html.escape(line[2:])+"</p>")
            elif line.strip():
                body.append("<p>"+html.escape(line)+"</p>")
        target = out / "posts" / slug
        target.mkdir(parents=True, exist_ok=True)
        article = page.replace("<main>" + "\n".join(cards) + "</main>", "<main>" + "\n".join(body) + "</main>")
        (target / "index.html").write_text(article, encoding="utf-8")

def main() -> int:
    all_items = []
    errors = []
    for source in CONFIG.get("rss", []):
        try:
            found = collect_rss(source)
            all_items.extend(found)
            print(f"[OK] RSS {source['name']}: {len(found)} items")
        except Exception as exc:
            errors.append(f"RSS {source['name']}: {exc}")
            print(f"[WARN] RSS {source['name']}: {exc}", file=sys.stderr)
    for query in CONFIG.get("github_queries", []):
        try:
            found = collect_github(query)
            all_items.extend(found)
            print(f"[OK] GitHub {query['name']}: {len(found)} items")
            time.sleep(1)
        except Exception as exc:
            errors.append(f"GitHub {query['name']}: {exc}")
            print(f"[WARN] GitHub {query['name']}: {exc}", file=sys.stderr)
    items = unique_items(all_items)
    if not items:
        print("No source items collected; refusing to publish.", file=sys.stderr)
        return 1
    slug = f"{DATE}-daily-devtech-briefing"
    post_dir = ROOT / "content" / "posts"
    post_dir.mkdir(parents=True, exist_ok=True)
    post_path = post_dir / f"{slug}.md"
    if not post_path.exists():
        post_path.write_text(build_post(items), encoding="utf-8")
    else:
        print(f"[INFO] Post already exists; preserving it: {post_path}")
    title = f"{DATE} 개발 기술 브리핑"
    existing = []
    for path in sorted(post_dir.glob("*.md"), reverse=True):
        existing.append((path.stem, path.stem))
    render_html(existing)
    report = {"date": DATE, "collected": len(all_items), "selected": len(items),
              "errors": errors, "post": str(post_path.relative_to(ROOT))}
    (ROOT / "data").mkdir(exist_ok=True)
    (ROOT / "data" / "latest-run.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
