# DevTech Daily

매일 오전 8시(KST)에 개발 기술 자료를 수집하고, 하루 한 편의 출처 중심 기술 브리핑을 생성해 GitHub Pages에 게시하는 무료 자동화 블로그입니다.

## 비용 및 동작 방식
- Python 표준 라이브러리만 사용합니다(외부 Python 패키지 불필요).
- RSS와 GitHub 공개 API에서 자료를 수집합니다.
- 유료 AI API는 사용하지 않습니다.
- 따라서 초기 버전은 AI가 새로 창작한 장문 글이 아니라, 여러 출처를 선별·정리한 편집형 기술 브리핑을 만듭니다.
- GitHub Actions 무료 사용량 및 GitHub Pages 이용 조건은 계정/저장소 설정에 따라 달라질 수 있습니다.
- 외부 사이트의 원문 전체를 복제하지 않고 제목, 짧은 발췌, 링크만 게시합니다.

## 시작하기
1. GitHub에서 `devtech-daily`라는 **Public** 저장소를 만듭니다.
2. 이 프로젝트의 파일을 저장소 루트에 업로드합니다.
3. 저장소 `Settings > Pages`에서 `Build and deployment`의 Source를 **GitHub Actions**로 선택합니다.
4. `Actions` 탭에서 워크플로 실행 권한을 허용하고 `Daily blog` 워크플로를 수동 실행합니다.
5. 성공하면 `https://<github-username>.github.io/devtech-daily/`에서 확인합니다.

## 로컬 실행
Python 3.11 이상 권장:
```bash
python scripts/daily_blog.py
```
생성물:
- `content/posts/YYYY-MM-DD-daily-devtech-briefing.md`
- `public/index.html`
- `public/posts/YYYY-MM-DD-daily-devtech-briefing/index.html`

## 자동 실행 시간 변경
`.github/workflows/daily-blog.yml`의 cron은 UTC 기준입니다.
`0 23 * * *` = 한국 시간 매일 오전 8시.

## 콘텐츠 품질 관련
- RSS 설명은 원문 제공자가 공개한 요약일 수 있으며 정확성·최신성을 보증하지 않습니다.
- GitHub 인기 저장소는 별도의 기술적 검증을 거친 추천 목록이 아닙니다.
- 글은 자동 생성되므로 공개 전 사실관계, 코드, 라이선스, 출처를 검토하는 것이 안전합니다.
- 수집 실패 시 빈 글을 게시하지 않고 워크플로를 실패 처리합니다.
