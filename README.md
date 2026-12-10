# CODEGRAIN v3 — 개발자의 기술 노트

[블로그](https://kim-lockgeun.github.io/devtech-daily/) · [자동 발행 실행 기록](https://github.com/Kim-LockGeun/devtech-daily/actions)

## 운영

- 한국 시간 오전 8:07 기본 실행, 오전 8:37과 9:07 보완 실행. GitHub Actions 스케줄은 지연되거나 누락될 수 있습니다.
- 한국 날짜별로 AI, Git, Backend, Frontend에 한 편씩 초안을 생성합니다. FinDev는 실무 경험 소재를 바탕으로 편집 검수 과정에서 하루 한 편 추가합니다. 재실행하면 비어 있는 분야만 채웁니다. 기존 Markdown 원본과 이전 URL은 유지합니다.
- 공개 RSS 자료와 Git 공식 매뉴얼을 바탕으로 Ollama의 Qwen3 4B 모델을 GitHub-hosted 표준 러너에서 실행합니다. 별도 유료 AI API 키가 필요하지 않습니다.
- 생성 또는 품질 검사 실패 시 준비된 미사용 글을 발행합니다. 해당 분야의 대체 글이 소진되면 경고를 남기고 나머지 분야를 발행합니다.
- AI 자동 작성임을 표시합니다. 형식 검사는 기술 사실 검증을 대신하지 않습니다.
- Pages Source는 GitHub Actions로 유지합니다.

## 개발 및 검증

Python 3.12 이상 권장. 테스트: python -m unittest discover -s tests -v
기존 글만 렌더링: python scripts/daily_blog.py --render-only
네트워크 없이 준비된 글 발행: python scripts/daily_blog.py --seed-only (실제 원본에 추가되므로 테스트는 임시 복사본에서 진행하세요.)

main의 코드 변경은 자동 배포를 시작합니다. Actions의 Daily blog에서 Run workflow를 눌러 수동 재실행할 수도 있습니다. 모델 스모크 테스트는 운영 글을 발행하지 않고, 별도 작업에서 수행합니다.

## 구조

- scripts: 글 생성 엔진, CSS, JS, favicon
- content/posts: 기존 Markdown 및 신규 JSON 글
- content/queue: 미리 준비한 기술 노트 5편
- config/sources.json: 공개 RSS 출처
- public: 생성된 웹 사이트
- tests: 중복 발행, 기존 원본 보존, 대체 글, 큐 소진 회귀 검사

GitHub 공개 저장소 표준 러너와 무료 Pages를 사용하는 구성입니다. 정책/서비스 제한에 따라 운영이 지연되거나 실패할 수 있으며 유료 서비스로 자동 전환하지 않습니다.

## Vercel 연결

`vercel.json`은 프로젝트 루트에서 기존 `public` 폴더를 정적 웹 사이트로 배포하도록 설정합니다. Vercel에서 이 공개 GitHub 저장소를 가져와 무료 Hobby 플랜의 프로젝트를 생성하고 도메인을 지정해야 합니다. 주소가 실제로 연결되기 전에는 기존 GitHub Pages와 RSS 주소를 유지합니다. 최초 배포 후 GitHub Actions가 생성한 커밋의 Vercel 자동 배포 여부를 별도로 확인합니다.
