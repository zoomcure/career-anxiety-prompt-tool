"""30초 진로불안 유형 진단 Streamlit 앱.

상담 원문이나 개인정보는 앱에서 읽거나 표시하지 않습니다.
대상별 5문항 진단 결과에 사용자의 선택 입력 진로 맥락을 더해,
AI에게 더 구체적으로 질문할 수 있는 프롬프트를 만듭니다.
"""

from __future__ import annotations

import streamlit as st

from taxonomy import CAREER_ANXIETY_TYPES


TARGETS = [
    "20대 군 전역·취업 고민",
    "30~40대 커리어 전환",
    "50대 이후 2막 준비",
    "AI 학습 필요",
]

ANSWER_SCORES = {
    "전혀 아니다": 0,
    "아니다": 1,
    "보통이다": 2,
    "그렇다": 3,
    "매우 그렇다": 4,
}

AGE_GROUP_OPTIONS = [
    "선택 안 함",
    "10대",
    "20대 초반",
    "20대 후반",
    "30대",
    "40대",
    "50대",
    "60대 이상",
]

EDUCATION_OPTIONS = [
    "선택 안 함",
    "고등학교 재학/졸업",
    "전문대 재학/졸업",
    "대학교 재학",
    "대학교 졸업",
    "대학원 재학/졸업",
    "복학 예정",
    "학업 중단/전환 고민",
    "기타",
]

TARGET_QUESTIONS = {
    "20대 군 전역·취업 고민": [
        {"text": "전역 후 복학, 취업, 자격증, 공무원 등 여러 선택지 중 무엇을 먼저 해야 할지 어렵나요?", "type": "진로미결정·선택갈등형"},
        {"text": "복학이나 전공을 앞으로의 진로와 어떻게 연결해야 할지 막막한가요?", "type": "학업·전공·복학전환형"},
        {"text": "취업 준비를 해야 하지만 직무, 이력서, 면접, 자격증 중 무엇부터 해야 할지 모르겠나요?", "type": "취업준비·직무탐색형"},
        {"text": "관심 직무나 자격증 정보를 어디서 찾고 어떤 순서로 준비해야 할지 어렵나요?", "type": "정보탐색·준비방법부족형"},
        {"text": "다른 사람보다 늦은 것 같거나 자신감이 부족해서 시작을 미루게 되나요?", "type": "자기효능감·비교불안형"},
    ],
    "30~40대 커리어 전환": [
        {"text": "이직, 부업, 창업, AI 학습 등 여러 선택지 중 무엇을 우선해야 할지 어렵나요?", "type": "진로미결정·선택갈등형"},
        {"text": "지금까지의 경력을 어떤 직무나 시장 언어로 다시 정리해야 할지 막막한가요?", "type": "취업준비·직무탐색형"},
        {"text": "AI나 새 기술을 배워야 할 것 같지만 도구와 학습 순서를 정하기 어렵나요?", "type": "정보탐색·준비방법부족형"},
        {"text": "수입 구조, 대출, 가족 책임 때문에 커리어 전환을 쉽게 결정하기 어렵나요?", "type": "현실·가족·경제압박형"},
        {"text": "부업이나 창업 아이디어는 있지만 실제 수익으로 이어질지 검증이 부족한가요?", "type": "창업·사업·자영업준비형"},
    ],
    "50대 이후 2막 준비": [
        {"text": "퇴직 이후 재취업, 강의, 상담, 자영업 등 여러 길 중 무엇이 맞는지 고민되나요?", "type": "진로미결정·선택갈등형"},
        {"text": "재취업을 준비하려고 해도 내 경험을 어떻게 이력서나 직무 언어로 바꿀지 어렵나요?", "type": "취업준비·직무탐색형"},
        {"text": "강의, 상담, 자영업처럼 경험을 활용한 일을 해보고 싶지만 사업성 검증이 부족한가요?", "type": "창업·사업·자영업준비형"},
        {"text": "퇴직 후 소득 공백이나 가족 생계 부담 때문에 선택이 제한된다고 느끼나요?", "type": "현실·가족·경제압박형"},
        {"text": "새로운 시작이 늦은 것 같아 자신감이 떨어지고 실행을 미루게 되나요?", "type": "자기효능감·비교불안형"},
    ],
    "AI 학습 필요": [
        {"text": "ChatGPT, Claude, Gemini 등 AI 도구가 너무 많아 무엇부터 배워야 할지 어렵나요?", "type": "진로미결정·선택갈등형"},
        {"text": "AI 학습 자료와 강의는 많은데 내 수준에 맞는 학습 순서를 정하기 어렵나요?", "type": "정보탐색·준비방법부족형"},
        {"text": "AI를 배워도 내 업무에 실제로 어떻게 적용해야 할지 잘 모르겠나요?", "type": "취업준비·직무탐색형"},
        {"text": "조직이나 시장에서 AI를 하라는 압박은 있지만 시간과 성과 부담이 큰가요?", "type": "현실·가족·경제압박형"},
        {"text": "비전공자라서 AI를 따라갈 수 있을지 불안하고 다른 사람과 비교하게 되나요?", "type": "자기효능감·비교불안형"},
    ],
}

RESULT_CONTENT = {
    "진로미결정·선택갈등형": {
        "one_line": "선택지가 많지만 판단 기준이 아직 정리되지 않은 상태입니다.",
        "description": "더 많은 선택지를 찾기보다 현실성, 흥미, 준비 기간, 지속 가능성 같은 기준으로 후보를 좁히는 과정이 필요합니다.",
        "keywords": ["선택 기준 정리", "우선순위 설정", "후보 압축"],
        "weekly_actions": ["선택지를 5개 이하로 적기", "각 선택지를 3가지 기준으로 평가하기", "이번 주 확인할 1순위 후보 1개 정하기"],
    },
    "학업·전공·복학전환형": {
        "one_line": "학업 경로와 직업 선택이 연결되지 않아 방향감이 약해진 상태입니다.",
        "description": "복학, 전공, 편입, 자격 취득 같은 학업 선택이 이후 진로와 어떻게 이어지는지 구체화해야 합니다.",
        "keywords": ["전공 활용 점검", "복학 계획", "학업-직무 연결"],
        "weekly_actions": ["전공으로 연결 가능한 직무 3개 찾기", "보완할 과목이나 역량 2개 정리하기", "커리어센터나 선배에게 물어볼 질문 3개 만들기"],
    },
    "정보탐색·준비방법부족형": {
        "one_line": "방향은 있지만 정보 탐색과 준비 순서가 체계화되지 않은 상태입니다.",
        "description": "정보를 무작정 모으기보다 직무, 자격, 비용, 기간, 실제 사례를 기준으로 정리하는 방식이 필요합니다.",
        "keywords": ["정보 탐색", "준비 로드맵", "자료 검증"],
        "weekly_actions": ["공식 정보원 3곳 찾기", "준비 항목을 단계별로 나누기", "4주 준비 로드맵 초안 만들기"],
    },
    "취업준비·직무탐색형": {
        "one_line": "취업 필요성은 분명하지만 직무 선택과 지원 준비가 정리되지 않은 상태입니다.",
        "description": "경험을 직무 언어로 바꾸고 이력서, 면접, 자격 요건을 직무별로 분리해 정리해야 합니다.",
        "keywords": ["직무 탐색", "경험 정리", "지원 준비"],
        "weekly_actions": ["지원 가능한 직무 3개 고르기", "직무별 필요 역량 정리하기", "내 경험 3개를 역량 문장으로 바꾸기"],
    },
    "창업·사업·자영업준비형": {
        "one_line": "사업 아이디어는 있지만 시장성과 실행 계획 검증이 더 필요한 상태입니다.",
        "description": "아이디어의 매력보다 실제 고객, 비용, 수익 구조, 위험 요인을 작은 실험으로 확인하는 과정이 우선입니다.",
        "keywords": ["아이디어 검증", "시장 조사", "초기 비용 계산"],
        "weekly_actions": ["고객을 한 문장으로 정의하기", "초기 비용과 월 고정비 계산하기", "작은 판매 또는 상담 실험 1개 설계하기"],
    },
    "현실·가족·경제압박형": {
        "one_line": "가족, 생계, 돈 문제 같은 현실 조건이 진로 선택을 강하게 압박하는 상태입니다.",
        "description": "희망 조건과 반드시 지켜야 할 현실 조건을 분리하고 위험을 줄이는 단계적 선택지를 만드는 것이 중요합니다.",
        "keywords": ["현실 조건 정리", "경제 기준 설정", "가족 설득 논리"],
        "weekly_actions": ["월 최소 필요 소득 계산하기", "주변에 설명할 핵심 논리 3개 적기", "위험이 낮은 대안과 높은 대안 비교하기"],
    },
    "자기효능감·비교불안형": {
        "one_line": "실제 역량보다 비교와 자신감 저하가 실행을 막고 있는 상태입니다.",
        "description": "큰 결심보다 작은 성공 경험을 반복해 자기효능감을 회복하는 전략이 효과적입니다.",
        "keywords": ["작은 성공 경험", "강점 회고", "실행 단위 축소"],
        "weekly_actions": ["이미 해낸 경험 5개 적기", "10분 안에 끝낼 행동 1개 정하기", "비교를 유발하는 정보 채널 줄이기"],
    },
    "전역후생활전환·실행루틴형": {
        "one_line": "전환기 생활 리듬과 실행 습관을 다시 설계해야 하는 상태입니다.",
        "description": "목표보다 먼저 시간표, 체크 방식, 반복 가능한 작은 행동을 만드는 것이 필요합니다.",
        "keywords": ["생활 루틴", "주간 계획", "실행 점검"],
        "weekly_actions": ["아침, 오후, 저녁 할 일 각각 1개 정하기", "매일 20분 고정 실행 시간 만들기", "주말 점검 체크리스트 만들기"],
    },
}


def reset_result_state() -> None:
    """대상 변경 시 이전 진단 결과와 입력값이 섞이지 않도록 초기화합니다."""

    for key in [
        "result_type",
        "scores",
        "diagnosed_target",
        "age_group",
        "education_status",
        "major_career_field",
        "current_status",
        "past_experience",
        "desired_direction",
        "constraint",
        "available_time",
    ]:
        st.session_state.pop(key, None)


def clean_optional(value: str) -> str:
    """선택 입력값이 비어 있거나 선택 안 함이면 '미입력'으로 표시합니다."""

    stripped = value.strip()
    if not stripped or stripped == "선택 안 함":
        return "미입력"
    return stripped


def calculate_scores(questions: list[dict[str, str]], answers: list[str]) -> dict[str, int]:
    """답변 점수를 기존 8개 유형 점수로 합산합니다."""

    scores = {career_type: 0 for career_type in CAREER_ANXIETY_TYPES}
    for question, answer in zip(questions, answers):
        scores[question["type"]] += ANSWER_SCORES[answer]
    return scores


def build_prompt(target: str, result_type: str, content: dict[str, object], context: dict[str, str]) -> str:
    """진단 결과와 선택 입력 진로 맥락을 함께 반영한 ChatGPT 프롬프트를 만듭니다."""

    actions = "\n".join(f"- {action}" for action in content["weekly_actions"])
    keywords = ", ".join(content["keywords"])

    return f"""나는 '{target}' 상황에 있습니다.
이 도구의 진단 결과는 '{result_type}'입니다.

[나의 최소 진로 맥락]
- 연령대: {context['age_group']}
- 학력/학업 상태: {context['education_status']}
- 전공/경력 분야: {context['major_career_field']}
- 현재 상태: {context['current_status']}
- 지금까지 해본 경험: {context['past_experience']}
- 희망 방향: {context['desired_direction']}
- 가장 큰 제약조건: {context['constraint']}
- 이번 주 가능한 시간: {context['available_time']}

[진단 해석]
{content['one_line']}

[우선 실행 키워드]
{keywords}

[기본 추천 행동]
{actions}

[요청]
위 정보를 바탕으로 정확한 이름, 연락처, 학교명, 부대명, 회사명 같은 개인정보를 묻지 말고, 이번 주에 바로 실행할 수 있는 현실적인 커리어 행동 계획을 만들어 주세요.

[출력 형식]
1. 현재 상태 요약
2. 가장 먼저 정리할 문제
3. 이번 주 실행 계획
4. ChatGPT에게 이어서 물어볼 질문 3개
"""


def render_footer() -> None:
    """앱 하단 설명을 표시합니다."""

    st.divider()
    st.caption("이 도구는 진단 결과가 아니라 AI에게 질문할 준비를 돕는 도구입니다.")
    st.caption("22~25년 군 장병 진로상담 921건 비식별 재분석 기반 AI 커리어 진단 프로토타입")


def render_result(target: str) -> None:
    """세션에 저장된 진단 결과와 프롬프트 입력 영역을 계속 표시합니다."""

    result_type = st.session_state["result_type"]
    scores = st.session_state["scores"]
    top_score = max(scores.values())
    top_types = [career_type for career_type, score in scores.items() if score == top_score]
    result = RESULT_CONTENT[result_type]

    st.divider()
    st.subheader("진단 결과")
    st.markdown(f"### {result_type}")
    st.write("**한 줄 해석**")
    st.write(result["one_line"])
    st.write("**유형 설명**")
    st.write(result["description"])
    st.write("**우선 실행 키워드**")
    st.write(", ".join(result["keywords"]))
    st.write("**이번 주 실행 행동**")
    for action in result["weekly_actions"]:
        st.write(f"- {action}")

    if len(top_types) > 1:
        st.caption("동점 유형: " + ", ".join(top_types))

    st.subheader("프롬프트 맞춤 정보")
    st.caption("선택 입력입니다. 정확한 이름, 연락처, 학교명, 부대명, 회사명은 입력하지 마세요.")

    age_group = st.selectbox("연령대", AGE_GROUP_OPTIONS, key="age_group")
    education_status = st.selectbox("학력/학업 상태", EDUCATION_OPTIONS, key="education_status")
    major_career_field = st.text_input("전공/경력 분야", placeholder="예: 경영학, 기계정비, 영업, 행정, 디자인", key="major_career_field")
    current_status = st.text_area("현재 상태", placeholder="예: 전역 2개월 전, 취업 준비 시작 단계", key="current_status", height=80)
    past_experience = st.text_area("지금까지 해본 경험", placeholder="예: 자격증 검색, 이력서 초안 작성, 관련 강의 수강", key="past_experience", height=80)
    desired_direction = st.text_input("희망 방향", placeholder="예: 데이터 분석 직무, 안정적인 재취업, AI 업무 자동화", key="desired_direction")
    constraint = st.text_area("가장 큰 제약조건", placeholder="예: 시간 부족, 수입 공백 걱정, 정보 부족", key="constraint", height=80)
    available_time = st.text_input("이번 주 가능한 시간", placeholder="예: 평일 저녁 30분, 주말 2시간", key="available_time")

    context = {
        "age_group": clean_optional(age_group),
        "education_status": clean_optional(education_status),
        "major_career_field": clean_optional(major_career_field),
        "current_status": clean_optional(current_status),
        "past_experience": clean_optional(past_experience),
        "desired_direction": clean_optional(desired_direction),
        "constraint": clean_optional(constraint),
        "available_time": clean_optional(available_time),
    }

    st.write("**맞춤 ChatGPT 프롬프트**")
    st.code(build_prompt(target, result_type, result, context), language="text")


def main() -> None:
    """Streamlit 화면을 구성합니다."""

    st.set_page_config(page_title="30초 진로불안 유형 진단", page_icon="🧭", layout="centered")

    st.title("30초 진로불안 유형 진단")
    st.caption("앱 버전: portfolio-result-v2.2")
    st.caption("22~25년 군 장병 진로상담 921건 비식별 재분석 기반")
    st.info("이 도구는 진단 결과가 아니라 AI에게 질문할 준비를 돕는 도구입니다.")
    st.info("상담 원문, 이름, 연락처, 군번 등 개인정보를 입력받거나 표시하지 않습니다.")

    target = st.selectbox("현재 상황", TARGETS, key="target")
    st.caption(f"현재 선택한 대상: {target}")

    previous_target = st.session_state.get("previous_target")
    if previous_target is None:
        st.session_state["previous_target"] = target
    elif previous_target != target:
        reset_result_state()
        st.session_state["previous_target"] = target

    questions = TARGET_QUESTIONS[target]
    answers: list[str] = []

    with st.form(f"quick_diagnosis_form_{target}"):
        st.subheader("5문항 빠른 진단")

        for i, question in enumerate(questions, start=1):
            answer = st.radio(
                f"{i}. {question['text']}",
                list(ANSWER_SCORES.keys()),
                index=None,
                key=f"{target}_{i}",
            )
            answers.append(answer)

        submitted = st.form_submit_button("진단 결과 보기", use_container_width=True)

    if submitted:
        if any(answer is None for answer in answers):
            st.warning("5개 문항에 모두 답하면 결과를 볼 수 있습니다.")
        else:
            scores = calculate_scores(questions, answers)
            top_score = max(scores.values())
            result_type = next(career_type for career_type, score in scores.items() if score == top_score)
            st.session_state["result_type"] = result_type
            st.session_state["scores"] = scores
            st.session_state["diagnosed_target"] = target

    if st.session_state.get("result_type") and st.session_state.get("diagnosed_target") == target:
        render_result(target)

    render_footer()


if __name__ == "__main__":
    main()
