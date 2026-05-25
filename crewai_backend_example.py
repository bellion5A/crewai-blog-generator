"""
CrewAI Blog Generator Backend Example
-------------------------------------
실제 운영에서는 API 키를 HTML/브라우저에 두지 말고 이 서버의 환경변수로 관리하세요.

Install example:
  pip install fastapi uvicorn crewai pydantic

Run:
  export OPENAI_API_KEY="..."
  export BLOG_LLM_MODEL="gpt-4o-mini"
  uvicorn crewai_backend_example:app --reload --port 8000

Frontend endpoint:
  http://localhost:8000/api/blog/generate
"""

import os
from typing import Optional

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from crewai import Agent, Crew, LLM, Process, Task


app = FastAPI(title="CrewAI Blog Generator API", version="1.0.0")

# 운영에서는 허용 도메인을 Netlify/Vercel 배포 주소로 제한하세요.
app.add_middleware(
    CORSMiddleware,
    allow_origins=os.getenv("ALLOWED_ORIGINS", "*").split(","),
    allow_credentials=True,
    allow_methods=["POST", "OPTIONS"],
    allow_headers=["*"],
)


class BlogRequest(BaseModel):
    topic: str = Field(..., min_length=2, max_length=120)
    keyword: Optional[str] = Field(default="", max_length=120)
    audience: Optional[str] = Field(default="일반 독자", max_length=160)
    tone: Optional[str] = Field(default="전문적이지만 쉽게 읽히는 톤", max_length=120)
    goal: Optional[str] = Field(default="검색 유입과 체류시간 증가", max_length=120)
    must_include: Optional[str] = Field(default="", max_length=500)
    reference_data: Optional[str] = Field(default="", max_length=6000)


class BlogResponse(BaseModel):
    markdown: str
    audit: list[dict]
    metrics: dict


def create_blog_crew() -> Crew:
    model_name = os.getenv("BLOG_LLM_MODEL", "gpt-4o-mini")
    llm = LLM(model=model_name, temperature=0.3)

    researcher = Agent(
        role="콘텐츠 리서처",
        goal="주제와 참조 자료에서 신뢰 가능한 핵심 논점과 주의점을 추출한다.",
        backstory="검색 의도와 독자 요구를 빠르게 파악하는 블로그 리서처다.",
        llm=llm,
        verbose=True,
    )
    seo = Agent(
        role="SEO 전략가",
        goal="검색 의도에 맞는 제목, 메타 설명, H2/H3 구조, FAQ 질문을 설계한다.",
        backstory="한국어 블로그 SEO와 독자 체류시간 최적화에 능숙하다.",
        llm=llm,
        verbose=True,
    )
    writer = Agent(
        role="블로그 작가",
        goal="독자에게 바로 도움이 되는 완성도 높은 한국어 블로그 초안을 작성한다.",
        backstory="정보성 글과 감성적 글을 모두 자연스럽게 구성하는 전문 작가다.",
        llm=llm,
        verbose=True,
    )
    fact_checker = Agent(
        role="팩트체커",
        goal="출처 부족, 단정적 표현, 과장 표현, 최신성 부족 위험을 점검한다.",
        backstory="발행 전 검수 기준을 엄격히 적용하는 콘텐츠 검수자다.",
        llm=llm,
        verbose=True,
    )
    editor = Agent(
        role="편집장",
        goal="초안을 최종 발행 가능한 Markdown 문서로 다듬는다.",
        backstory="가독성, 구조, 문장 리듬, SEO 균형을 종합적으로 관리한다.",
        llm=llm,
        verbose=True,
    )

    research_task = Task(
        description=(
            "주제: {topic}\n핵심 키워드: {keyword}\n독자: {audience}\n"
            "참조 자료: {reference_data}\n\n"
            "핵심 주장, 독자가 궁금해할 질문, 출처 확인이 필요한 부분을 정리하라."
        ),
        expected_output="핵심 논점, 독자 질문, 확인 필요 사항을 포함한 리서치 브리프.",
        agent=researcher,
    )
    seo_task = Task(
        description=(
            "리서치 브리프를 바탕으로 SEO 제목, 메타 설명, H2/H3 구조, FAQ 3개를 설계하라. "
            "키워드 {keyword}를 자연스럽게 반영하라."
        ),
        expected_output="SEO 제목, 메타 설명, 목차, FAQ 질문 목록.",
        agent=seo,
        context=[research_task],
    )
    writing_task = Task(
        description=(
            "다음 조건으로 한국어 블로그 초안을 작성하라.\n"
            "문체: {tone}\n목표: {goal}\n반드시 포함할 내용: {must_include}\n"
            "과장 없이, 독자에게 실질적인 판단 기준을 제공하라."
        ),
        expected_output="Markdown 형식의 블로그 초안. 표, 요약, FAQ를 포함한다.",
        agent=writer,
        context=[research_task, seo_task],
    )
    fact_task = Task(
        description="초안을 검수하고 출처 부족·과장·단정 표현·최신성 위험을 수정 지시 형태로 정리하라.",
        expected_output="수정 지시와 검수 체크리스트.",
        agent=fact_checker,
        context=[writing_task],
    )
    edit_task = Task(
        description=(
            "초안과 검수 결과를 반영하여 최종 Markdown 글을 작성하라. "
            "반드시 제목, 메타 설명, 본문, FAQ, 발행 전 체크리스트를 포함하라."
        ),
        expected_output="발행 가능한 최종 Markdown 블로그 글만 출력한다.",
        agent=editor,
        context=[writing_task, fact_task],
    )

    return Crew(
        agents=[researcher, seo, writer, fact_checker, editor],
        tasks=[research_task, seo_task, writing_task, fact_task, edit_task],
        process=Process.sequential,
        verbose=True,
    )


@app.post("/api/blog/generate", response_model=BlogResponse)
def generate_blog(req: BlogRequest):
    try:
        crew = create_blog_crew()
        result = crew.kickoff(inputs=req.model_dump())
        markdown = getattr(result, "raw", str(result))
        audit = [
            {"label": "CrewAI 실행", "ok": True, "detail": "Sequential crew kickoff 완료"},
            {"label": "SEO 구조", "ok": "##" in markdown, "detail": "제목과 소제목 구조를 확인했습니다."},
            {"label": "FAQ", "ok": "FAQ" in markdown or "Q1" in markdown, "detail": "FAQ 포함 여부를 확인했습니다."},
        ]
        metrics = {
            "model": os.getenv("BLOG_LLM_MODEL", "gpt-4o-mini"),
            "chars": len(markdown),
            "token_usage": getattr(crew, "usage_metrics", None),
        }
        return BlogResponse(markdown=markdown, audit=audit, metrics=metrics)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc
