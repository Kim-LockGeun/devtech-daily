# FinDev 공개용 기술 소재

금융권 개발 경험에서 일반화한 주제 목록. 원본 업무 자료, 내부 명칭, 사내 수치, 구체적인 보안 구조는 포함하지 않는다.
발행한 글의 topic_id와 제목을 확인해 아직 사용하지 않은 주제를 우선 고른다. 아래 예시는 모두 독립적인 가상 서비스로 재현한다.

- response-map: 요청과 응답 Map 분리
- pagination-repeat: 더보기에서 첫 페이지가 반복되는 원인과 회귀 테스트
- polling-stop: 상태가 바뀌는 비동기 작업의 폴링 종료 시점
- double-submit: 빠른 연속 클릭과 API 멱등성
- group-by-filter: 원본 데이터의 GROUP BY로 검색 필터 만들기
- lazy-filter: 계층형 검색 필터의 단계별 조회와 응답 경합
- numeric-sort: 문자열·숫자 정렬과 음수, 소수 처리
- structured-address: 구분자 문자열 대신 구조화된 주소 필드 사용
- fallback-strategy: 가상 외부 API의 안전한 대체 경로와 중복 처리 방지
- dynamic-terms: 버전이 있는 문서 콘텐츠의 DB 관리
- webview-bridge: WebView와 앱 간 공개 JavaScript bridge 계약
- shared-ui: 레거시와 신규 템플릿에서 공통 JSP 설계
- form-focus: 모바일 입력 필드 포커스와 표시 상태
- step-recovery: 다단계 입력 흐름에서 오류와 새로고침 복구
- paired-params: 함께 전달해야 하는 URL 파라미터 검증
- empty-list: 빈 리스트, null, 첫 요소 선택의 차이
- async-popup: 비동기 팝업 순서 조정
- feature-flags: 설정값 기반 기능 활성화
- ajax-contract: Ajax 요청 필드 누락의 진단
- validation-messages: 입력 오류를 사용자에게 설명하는 방법
- page-progress: 더보기 버튼에 현재 위치 표시
- service-rules: 복잡한 신청 조건을 서버에서 판단하는 이유
- query-range: 대량 조회의 기간 제한 및 인덱스 고려
- response-adapter: API 응답 변경에 대한 화면 어댑터
- zero-negative-null: 0, 음수, null의 비즈니스 의미 분리
- webview-migration: 앱 기능 웹 전환의 배포와 UX 고려
- map-public-api: 지도 API 공개 속성으로 마커 상태 관리
- oauth-client: OAuth 2.0 API 호출 모듈의 공개 표준 기반 전환
- schema-migration: DB 스키마 변경과 하위 호환
- workflow-docs: 레거시 다단계 흐름 문서화
- pagination-mixed: 서버 페이징과 클라이언트 페이징이 섞인 화면
- query-metrics: 시간 단위 집계와 실시간 지표의 차이
- request-validation: 브라우저와 서버의 입력 검증
- common-module: 공통 모듈 전환 시 기능별 테스트
- channel-parity: PC와 모바일 간 정책 일관성
- api-contract-test: API 명세와 실제 응답 비교
- data-normalization: 주소 표기의 정규화와 원본 유지
- user-state: 사용자 상태별 페이지 연결
- incident-root: 증상 완화와 원인 분석을 가상 예제로 비교
- key-management: 공개 표준에 기반한 암호화 키 관리 원칙
