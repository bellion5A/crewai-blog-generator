# CrewAI 블로그 자동 생성기 Pro

## 구성

- `crewai_blog_generator_pro.html`: Netlify/Vercel/로컬에서 바로 열 수 있는 프론트엔드 단일 HTML
- `crewai_backend_example.py`: 실제 CrewAI를 서버에서 실행하는 FastAPI 예시

## 핵심 개선점

1. 브라우저에 API 키를 넣지 않도록 변경
2. Research → SEO → Writer → Fact Check → Editor → Publisher 흐름 구현
3. Markdown / HTML 미리보기 / 복사 / 다운로드 기능 추가
4. DOMPurify를 통한 렌더링 HTML 정화
5. SEO 메타 설명, FAQ, 발행 전 체크리스트, 품질 검수 리포트 추가

## 프론트엔드만 사용하는 방법

`crewai_blog_generator_pro.html`을 브라우저로 열면 시뮬레이션 모드로 실행됩니다.
Netlify에는 HTML 파일 하나만 업로드해도 됩니다.

## 실제 CrewAI 서버 연결

```bash
pip install fastapi uvicorn crewai pydantic
export OPENAI_API_KEY="YOUR_KEY"
export BLOG_LLM_MODEL="gpt-4o-mini"
uvicorn crewai_backend_example:app --reload --port 8000
```

프론트엔드의 “실제 CrewAI 백엔드 연결 옵션”에 아래 주소를 입력합니다.

```text
http://localhost:8000/api/blog/generate
```

운영 배포 시에는 CORS 허용 도메인과 API 키 환경변수를 반드시 서버에서만 관리하세요.
