import os
import json
import random
import re

import streamlit as st
from dotenv import load_dotenv
from langchain.chat_models import init_chat_model
from langchain_core.prompts import PromptTemplate
from langchain_core.output_parsers import StrOutputParser

# ==================================================
# 1. 기본 설정
# ==================================================
load_dotenv()

st.set_page_config(
    page_title="외계인 회의에서 살아남기",
    page_icon="👽",
    layout="centered"
)

st.markdown("""
<style>
.main-title {
    font-size: 34px;
    font-weight: 800;
    margin-bottom: 6px;
}
.sub-title {
    color: #888;
    margin-bottom: 18px;
}
.box {
    padding: 18px;
    border-radius: 14px;
    border: 1px solid #ddd;
    margin-bottom: 14px;
    background: rgba(255,255,255,0.04);
}
.npc-card {
    padding: 14px;
    border-radius: 14px;
    border: 1px solid #ddd;
    background: rgba(255,255,255,0.03);
    min-height: 210px;
}
.feedback-box {
    padding: 16px;
    border-radius: 14px;
    border: 1px solid #cfcfcf;
    margin-top: 12px;
    margin-bottom: 16px;
}
.ending-box {
    padding: 20px;
    border-radius: 16px;
    border: 1px solid #bbb;
    margin-top: 18px;
}
.small-label {
    font-size: 13px;
    color: #777;
}
.big-text {
    font-size: 19px;
    font-weight: 700;
}
.low {
    color: #4caf50;
    font-weight: 700;
}
.mid {
    color: #ff9800;
    font-weight: 700;
}
.high {
    color: #f44336;
    font-weight: 700;
}
.critical {
    color: #b71c1c;
    font-weight: 700;
    animation: blink 0.8s infinite;
}
@keyframes blink {
    0%,100% { opacity: 1; }
    50% { opacity: 0.4; }
}
</style>
""", unsafe_allow_html=True)

st.markdown("<div class='main-title'>👽 외계인 회의에서 살아남기</div>", unsafe_allow_html=True)
st.markdown("<div class='sub-title'>인간인 걸 들키면 끝이다. 외계인처럼 대답해라.</div>", unsafe_allow_html=True)

if not os.getenv("OPENAI_API_KEY"):
    st.error("OPENAI_API_KEY가 필요합니다.")
    st.stop()

llm = init_chat_model("openai:gpt-4.1-mini", temperature=1.0)
output_parser = StrOutputParser()

# ==================================================
# 2. 게임 데이터
# ==================================================
MAX_SUSPICION = 100
START_SUSPICION = 20
TOTAL_ROUNDS = 5

ALIENS = {
    "대장": {
        "role": "침략 총지휘관",
        "personality": "결과와 명령 체계를 중시한다. 자신감 없는 답을 싫어한다.",
        "trigger": "작전 순서, 목표, 우선순위를 모르면 의심한다.",
        "speech": "짧고 딱딱하게 말한다."
    },
    "박사": {
        "role": "생체 분석 담당",
        "personality": "인간을 연구 대상으로만 본다. 차갑고 분석적이다.",
        "trigger": "인간을 동정하거나 감정적으로 말하면 의심한다.",
        "speech": "실험 보고서처럼 건조하게 말한다."
    },
    "해커": {
        "role": "통신망 교란 담당",
        "personality": "속도와 효율을 좋아한다. 느리고 모호한 답을 싫어한다.",
        "trigger": "기술 이해 부족, 두루뭉술한 표현을 의심한다.",
        "speech": "짧고 빠르며 살짝 비꼰다."
    },
    "여왕": {
        "role": "심리전 담당",
        "personality": "우아하지만 서늘하다. 말의 결을 본다.",
        "trigger": "태도 흔들림, 눈치 보는 말투를 의심한다.",
        "speech": "부드럽지만 압박감 있게 말한다."
    },
    "장군": {
        "role": "전투 병력 지휘",
        "personality": "힘과 결단을 중시한다. 약한 태도를 싫어한다.",
        "trigger": "겁먹은 느낌, 우유부단함, 과한 자비심을 의심한다.",
        "speech": "거칠고 직설적이다."
    },
    "비서": {
        "role": "잠입 명단 및 위장 관리",
        "personality": "꼼꼼하고 예민하다. 디테일 오류를 잘 잡는다.",
        "trigger": "신분 설정, 말의 디테일, 절차 오류를 의심한다.",
        "speech": "정확하고 또박또박 말한다."
    }
}

MOODS = [
    "모두가 인간을 한심하게 여기며 비웃는 분위기",
    "인간 사회 얘기가 나와서 냉소적인 농담이 오가는 분위기",
    "최근 잠입 보고 때문에 인간 얘기가 유난히 많이 나오는 분위기",
    "인간의 반응을 분석하며 서로 평가를 던지는 분위기"
]

MISSIONS = [
    "인간 사회 관찰 회의",
    "잠입 요원 보고 회의",
    "인간 조직 분석 회의",
    "위장 침투 점검 회의",
    "인간 행동 패턴 토론",
    "최근 인간 반응 사례 공유"
]

COVERS = [
    "신입 침투 요원",
    "보조 분석 요원",
    "위장 잠입 지원병",
    "외곽 정찰팀 연락 담당"
]

OPENINGS = [
    "자동문이 열리자 거대한 원형 회의실이 드러났다. 그리고 모두가 너를 봤다.",
    "길을 잘못 들었다. 그런데 그 끝이 외계인 회의실일 줄은 몰랐다.",
    "붉은 홀로그램 지도와 차가운 시선들 사이에서, 너만 인간이었다."
]

STAGES = [
    (0, 29, "🟢 안정", "low"),
    (30, 49, "🟡 경계", "mid"),
    (50, 74, "🟠 위험", "high"),
    (75, 100, "🔴 발각 직전", "critical")
]

# ==================================================
# 3. 유틸
# ==================================================
def get_stage(value):
    for lo, hi, label, css in STAGES:
        if lo <= value <= hi:
            return label, css
    return "🔴 발각 직전", "critical"

def pick_game_elements():
    selected = random.sample(list(ALIENS.keys()), 3)
    return (
        selected,
        random.choice(MOODS),
        random.choice(MISSIONS),
        random.choice(COVERS),
        random.choice(OPENINGS)
    )

def alien_profile_text(selected_aliens):
    lines = []
    for name in selected_aliens:
        info = ALIENS[name]
        lines.append(
            f"- {name}: 역할={info['role']} / 성격={info['personality']} / "
            f"의심 포인트={info['trigger']} / 말투={info['speech']}"
        )
    return "\n".join(lines)

def history_text(history):
    if not history:
        return "없음"
    lines = []
    for h in history:
        lines.append(
            f"[라운드 {h['round']}] {h['speaker']}의 말: {h['question']} / "
            f"플레이어 답변: {h['choice']} / 의심도 변화: {h['change']:+d} / 이유: {h['reason']}"
        )
    return "\n".join(lines)

def extract_json(text):
    text = text.strip()
    text = re.sub(r"^```json", "", text)
    text = re.sub(r"^```", "", text)
    text = re.sub(r"```$", "", text)
    text = text.strip()

    match = re.search(r"\{.*\}", text, re.DOTALL)
    if match:
        text = match.group(0)

    return json.loads(text)

def safe_extract_json(text):
    try:
        return extract_json(text)
    except Exception:
        return None

def fallback_choices():
    return [
        {
            "label": "A",
            "text": "인간들은 늘 감정에 휘둘리면서도 끝까지 이성적인 척하더군."
        },
        {
            "label": "B",
            "text": "겉으로는 침착한 척하지만 사소한 말 한마디에도 쉽게 흔들리는 종족이지."
        },
        {
            "label": "C",
            "text": "비효율적인데도 자기들 방식이 가장 정상이라고 믿는 점이 꽤 우스워."
        }
    ]

def emergency_question():
    return {
        "speaker": random.choice(st.session_state.selected_aliens),
        "question": "인간들 얘기가 나왔으니 말인데, 너는 인간의 가장 우스운 점이 뭐라고 보지?",
        "choices": fallback_choices()
    }

def normalize_question_payload(parsed):
    if not isinstance(parsed, dict):
        return emergency_question()

    speaker = parsed.get("speaker", random.choice(st.session_state.selected_aliens))
    if speaker not in st.session_state.selected_aliens:
        speaker = random.choice(st.session_state.selected_aliens)

    question = str(parsed.get("question", "")).strip()
    if not question:
        question = "인간들 얘기가 나왔으니 말인데, 너는 인간의 가장 우스운 점이 뭐라고 보지?"

    choices = parsed.get("choices", [])
    if not isinstance(choices, list) or len(choices) != 3:
        choices = fallback_choices()

    normalized = []
    for i, c in enumerate(choices):
        if not isinstance(c, dict):
            return emergency_question()

        label = c.get("label", chr(65 + i))
        text = str(c.get("text", "")).strip()
        if not text:
            return emergency_question()

        normalized.append({"label": label, "text": text})

    return {
        "speaker": speaker,
        "question": question,
        "choices": normalized
    }

# ==================================================
# 4. 프롬프트
# ==================================================
question_prompt = PromptTemplate.from_template("""
너는 텍스트 기반 게임 '외계인 회의에서 살아남기'의 진행자다.

상황:
- 플레이어는 인간이지만 외계인 회의에 섞여 들었다.
- 플레이어는 외계인인 척 연기해야 한다.
- 들키면 제거된다.
- 현재 회의 주제: {mission}
- 현재 분위기: {mood}
- 플레이어 위장 신분: {cover}
- 현재 라운드: {round_num}/{total_rounds}
- 전체 의심도: {suspicion}

참석 외계인 정보:
{alien_profiles}

외계인별 현재 의심도:
{alien_suspicions}

이전 기록:
{history}

지시:
1. 외계인 한 명이 인간에 대해 부정적이거나 냉소적인 말을 먼저 던진다.
2. 그 말은 질문처럼 딱딱한 심문이 아니라, 회의 중 툭 던지는 비꼼이나 평가처럼 자연스러워야 한다.
3. 플레이어는 그 말에 끼어들어 한마디 얹는 상황이다.
4. 따라서 출력의 question은 "외계인이 한 말"처럼 작성해라.
5. 선택지 3개를 만든다.
   - 셋 다 그럴듯해야 한다.
   - 셋 다 외계인이 인간을 평가할 때 할 법한 말이어야 한다.
   - 하나만 너무 착하거나 너무 멍청하면 안 된다.
   - 셋 다 길이와 톤을 비슷하게 맞춰라.
   - 냉소형, 분석형, 과장형처럼 미묘한 차이가 있게 만들어라.
   - 질문자의 성격에 따라 유불리가 갈리게 만들어라.
6. speaker는 반드시 참석 외계인 3명 중 한 명이어야 한다.
7. "인간 지도부", "세계 정복", "대규모 침공 작전" 같은 너무 거창한 표현은 피하라.
8. 더 재밌고 현실적인 주제 예:
   - 인간은 왜 감정적으로 흔들리는가
   - 인간은 왜 비효율적인 규칙을 고수하는가
   - 인간은 왜 거짓말하면서 정직한 척하는가
   - 인간 조직은 왜 이상하게 굴러가는가
   - 인간은 왜 사소한 자존심에 집착하는가
9. 반드시 JSON만 출력해라.

출력 형식:
{{
  "speaker": "이름",
  "question": "외계인이 먼저 던진 말",
  "choices": [
    {{"label": "A", "text": "선택지 A"}},
    {{"label": "B", "text": "선택지 B"}},
    {{"label": "C", "text": "선택지 C"}}
  ]
}}
""")

judge_prompt = PromptTemplate.from_template("""
너는 텍스트 기반 게임 '외계인 회의에서 살아남기'의 판정자다.

상황:
- 플레이어는 인간이지만 외계인인 척 연기 중이다.
- 들키면 끝이다.
- 현재 회의 주제: {mission}
- 현재 분위기: {mood}
- 플레이어 위장 신분: {cover}
- 현재 라운드: {round_num}/{total_rounds}
- 현재 전체 의심도: {suspicion}

참석 외계인 정보:
{alien_profiles}

외계인별 현재 의심도:
{alien_suspicions}

이전 기록:
{history}

이번 라운드:
- 말한 외계인: {speaker}
- 외계인의 말: {question}
- 플레이어 선택: {chosen_text}
- 전체 선택지: {all_choices}

판정 규칙:
1. 정답/오답처럼 고정 판정하지 마라.
2. 아래 요소를 함께 고려해라.
   - 말한 NPC의 성격과 의심 포인트
   - 현재 분위기
   - 현재 회의 주제
   - 이전 답변들과의 일관성
3. 셋 다 그럴듯한 선택지이므로 작은 뉘앙스 차이로 판정해라.
4. 아래 경우 의심이 오를 수 있다.
   - 인간을 너무 감싸는 느낌이 남
   - 외계 조직 구성원답지 않게 지나치게 인간적임
   - 질문자의 성향과 안 맞음
   - 말이 너무 모호하거나 너무 과장됨
   - 이전 답변과 결이 다름
5. 의심도 변화는 보통 -6 ~ +6 사이, 특별한 경우만 -10 ~ +12까지 허용해라.
6. 말한 외계인의 개별 의심도 변화도 함께 정해라.
7. reaction은 질문한 NPC 말투로 2~3문장.
8. reason은 구체적으로 써라.
9. 반드시 JSON만 출력해라.

출력 형식:
{{
  "reaction": "외계인의 반응",
  "suspicion_change": 정수,
  "alien_suspicion_change": {{"이름": 정수}},
  "reason": "판정 이유"
}}
""")

question_chain = question_prompt | llm | output_parser
judge_chain = judge_prompt | llm | output_parser

# ==================================================
# 5. 상태 초기화
# ==================================================
def init_state():
    defaults = {
        "game_started": False,
        "round": 1,
        "suspicion": START_SUSPICION,
        "selected_aliens": [],
        "alien_suspicions": {},
        "mood": "",
        "mission": "",
        "cover": "",
        "opening": "",
        "current_speaker": "",
        "current_question": "",
        "current_choices": [],
        "current_feedback": "",
        "current_reason": "",
        "suspicion_change": 0,
        "history": [],
        "waiting_for_choice": False,
        "game_over": False,
        "ending_title": "",
        "ending_desc": ""
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

def reset_game():
    for k in list(st.session_state.keys()):
        del st.session_state[k]
    init_state()

init_state()

# ==================================================
# 6. 핵심 함수
# ==================================================
def generate_question_once():
    profiles = alien_profile_text(st.session_state.selected_aliens)
    alien_sus = ", ".join([f"{k}: {v}" for k, v in st.session_state.alien_suspicions.items()])

    result = question_chain.invoke({
        "mission": st.session_state.mission,
        "mood": st.session_state.mood,
        "cover": st.session_state.cover,
        "round_num": st.session_state.round,
        "total_rounds": TOTAL_ROUNDS,
        "suspicion": st.session_state.suspicion,
        "alien_profiles": profiles,
        "alien_suspicions": alien_sus,
        "history": history_text(st.session_state.history)
    })
    return safe_extract_json(result)

def generate_question():
    parsed = generate_question_once()

    if parsed is None:
        parsed = generate_question_once()

    final_payload = normalize_question_payload(parsed)

    st.session_state.current_speaker = final_payload["speaker"]
    st.session_state.current_question = final_payload["question"]
    st.session_state.current_choices = final_payload["choices"]

def judge_choice(choice_index):
    chosen = st.session_state.current_choices[choice_index]
    profiles = alien_profile_text(st.session_state.selected_aliens)
    alien_sus = ", ".join([f"{k}: {v}" for k, v in st.session_state.alien_suspicions.items()])
    all_choices = " / ".join([f"{c['label']}: {c['text']}" for c in st.session_state.current_choices])

    result = judge_chain.invoke({
        "mission": st.session_state.mission,
        "mood": st.session_state.mood,
        "cover": st.session_state.cover,
        "round_num": st.session_state.round,
        "total_rounds": TOTAL_ROUNDS,
        "suspicion": st.session_state.suspicion,
        "alien_profiles": profiles,
        "alien_suspicions": alien_sus,
        "history": history_text(st.session_state.history),
        "speaker": st.session_state.current_speaker,
        "question": st.session_state.current_question,
        "chosen_text": chosen["text"],
        "all_choices": all_choices
    })

    parsed = safe_extract_json(result)
    if parsed is None:
        parsed = {
            "reaction": "외계인이 잠시 너를 훑어본다. 말 자체는 그럴듯했지만, 완전히 믿는 표정은 아니다.",
            "suspicion_change": 2,
            "alien_suspicion_change": {st.session_state.current_speaker: 3},
            "reason": "답변은 무난했지만 질문자의 취향에 완전히 맞는 수준은 아니어서 약한 의심이 남았다."
        }

    try:
        change = int(parsed.get("suspicion_change", 0))
    except Exception:
        change = 0

    change = max(-10, min(12, change))
    st.session_state.suspicion = max(0, min(100, st.session_state.suspicion + change))

    alien_change = parsed.get("alien_suspicion_change", {})
    if isinstance(alien_change, dict):
        for name, delta in alien_change.items():
            if name in st.session_state.alien_suspicions:
                try:
                    delta = int(delta)
                except Exception:
                    delta = 0
                delta = max(-8, min(10, delta))
                st.session_state.alien_suspicions[name] = max(
                    0,
                    min(100, st.session_state.alien_suspicions[name] + delta)
                )

    st.session_state.current_feedback = parsed.get("reaction", "")
    st.session_state.current_reason = parsed.get("reason", "판정 이유 없음")
    st.session_state.suspicion_change = change
    st.session_state.waiting_for_choice = False

    st.session_state.history.append({
        "round": st.session_state.round,
        "speaker": st.session_state.current_speaker,
        "question": st.session_state.current_question,
        "choice": chosen["text"],
        "change": change,
        "reason": st.session_state.current_reason
    })

    if st.session_state.suspicion >= 100 or st.session_state.round >= TOTAL_ROUNDS:
        finish_game()

def finish_game():
    s = st.session_state.suspicion
    if s >= 100:
        title = "💀 엔딩 1 — 인간 정체 발각"
        desc = "회의실이 조용해졌다. 누군가 낮게 웃으며 말했다. '저건 인간의 말투다.' 다음 순간, 경보음이 울렸다."
    elif s <= 18:
        title = "👑 엔딩 2 — 의외의 승진"
        desc = "너무 자연스럽게 연기한 나머지, 모두가 너를 유능한 신입 외계인으로 착각했다. 살긴 살았는데 승진까지 해버렸다."
    elif s <= 38:
        title = "🛸 엔딩 3 — 완벽 생존"
        desc = "끝까지 들키지 않았다. 문이 닫히는 순간 너는 겨우 숨을 내쉬었다. 오늘은 살아남았다."
    elif s <= 62:
        title = "😵 엔딩 4 — 아슬아슬 통과"
        desc = "수상하다는 시선은 남았지만 확실한 증거는 없었다. 다시는 이런 곳에 잘못 들어오지 말자."
    else:
        title = "👁️ 엔딩 5 — 감시 대상"
        desc = "지금 당장은 무사히 빠져나왔지만, 누군가 이미 너를 기억했다. 완전히 끝난 게 아니다."

    st.session_state.game_over = True
    st.session_state.ending_title = title
    st.session_state.ending_desc = desc

def start_game():
    selected, mood, mission, cover, opening = pick_game_elements()

    st.session_state.selected_aliens = selected
    st.session_state.alien_suspicions = {name: 10 for name in selected}
    st.session_state.mood = mood
    st.session_state.mission = mission
    st.session_state.cover = cover
    st.session_state.opening = opening
    st.session_state.round = 1
    st.session_state.suspicion = START_SUSPICION
    st.session_state.current_feedback = ""
    st.session_state.current_reason = ""
    st.session_state.suspicion_change = 0
    st.session_state.history = []
    st.session_state.waiting_for_choice = True
    st.session_state.game_started = True
    st.session_state.game_over = False
    st.session_state.ending_title = ""
    st.session_state.ending_desc = ""

    generate_question()

def go_next_round():
    if st.session_state.round >= TOTAL_ROUNDS:
        finish_game()
        return

    st.session_state.round += 1
    st.session_state.current_feedback = ""
    st.session_state.current_reason = ""
    st.session_state.suspicion_change = 0
    st.session_state.waiting_for_choice = True
    generate_question()

# ==================================================
# 7. 화면
# ==================================================
with st.sidebar:
    st.subheader("📊 현황판")

    label, css = get_stage(st.session_state.suspicion)
    st.markdown(
        f"**전체 의심도**: <span class='{css}'>{st.session_state.suspicion} / {MAX_SUSPICION} {label}</span>",
        unsafe_allow_html=True
    )
    st.progress(st.session_state.suspicion / MAX_SUSPICION)
    st.write(f"**라운드**: {st.session_state.round} / {TOTAL_ROUNDS}")

    if st.session_state.game_started:
        st.markdown("---")
        st.write(f"**회의 주제**: {st.session_state.mission}")
        st.write(f"**위장 신분**: {st.session_state.cover}")
        st.write(f"**분위기**: {st.session_state.mood}")

        st.markdown("---")
        st.markdown("**NPC별 의심도**")
        for name, sus in st.session_state.alien_suspicions.items():
            n_label, n_css = get_stage(sus)
            st.markdown(
                f"- {name}: <span class='{n_css}'>{sus}</span> {n_label}",
                unsafe_allow_html=True
            )

    st.markdown("---")
    if st.button("처음부터 다시 시작"):
        reset_game()
        st.rerun()

if not st.session_state.game_started:
    st.markdown("<div class='box'>", unsafe_allow_html=True)
    st.markdown(f"**{random.choice(OPENINGS)}**")
    st.write("")
    st.write("너는 인간이다. 그런데 지금 외계인 회의실 한가운데 서 있다.")
    st.write("살아남으려면 외계인들 대화에 자연스럽게 섞여 들어가야 한다.")
    st.write("")
    st.write("✅ 외계인이 인간에 대한 말을 던진다")
    st.write("✅ 너는 선택지로 한마디 얹는다")
    st.write("✅ 답변에 따라 의심도가 변한다")
    st.markdown("</div>", unsafe_allow_html=True)

    if st.button("👽 게임 시작", use_container_width=True):
        start_game()
        st.rerun()

else:
    st.markdown("<div class='box'>", unsafe_allow_html=True)
    st.write(f"📍 **{st.session_state.opening}**")
    st.write(f"🎯 **회의 주제**: {st.session_state.mission}")
    st.write(f"🎭 **내 위장 신분**: {st.session_state.cover}")
    st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("### 👽 회의실 외계인")
    cols = st.columns(len(st.session_state.selected_aliens))
    for i, name in enumerate(st.session_state.selected_aliens):
        info = ALIENS[name]
        sus = st.session_state.alien_suspicions.get(name, 0)
        label, css = get_stage(sus)

        with cols[i]:
            st.markdown("<div class='npc-card'>", unsafe_allow_html=True)
            st.markdown(f"**{name}**")
            st.write(f"역할: {info['role']}")
            st.write(f"성격: {info['personality']}")
            st.write(f"의심 포인트: {info['trigger']}")
            st.write(f"말투: {info['speech']}")
            st.markdown(
                f"현재 의심도: <span class='{css}'>{sus}</span> {label}",
                unsafe_allow_html=True
            )
            st.markdown("</div>", unsafe_allow_html=True)

    if not st.session_state.game_over:
        if st.session_state.waiting_for_choice:
            st.markdown(
                f"<div class='small-label'>ROUND {st.session_state.round} / {TOTAL_ROUNDS}</div>",
                unsafe_allow_html=True
            )

            label, css = get_stage(st.session_state.suspicion)
            st.markdown(
                f"의심도: <span class='{css}'>{st.session_state.suspicion} {label}</span>",
                unsafe_allow_html=True
            )
            st.markdown("---")
            st.markdown(
                f"<div class='big-text'>💬 {st.session_state.current_speaker}: {st.session_state.current_question}</div>",
                unsafe_allow_html=True
            )

            st.write("**뭐라고 받아칠까?**")
            for i, choice in enumerate(st.session_state.current_choices):
                if st.button(
                    f"{choice['label']}. {choice['text']}",
                    key=f"choice_{i}",
                    use_container_width=True
                ):
                    judge_choice(i)
                    st.rerun()

        else:
            change = st.session_state.suspicion_change
            change_str = f"+{change}" if change > 0 else str(change)
            color = "#f44336" if change > 0 else "#4caf50" if change < 0 else "#888"

            st.markdown("<div class='feedback-box'>", unsafe_allow_html=True)
            st.markdown(f"**{st.session_state.history[-1]['speaker']}의 반응**")
            st.write(st.session_state.current_feedback)
            st.markdown(
                f"의심도 변화: <span style='color:{color};font-weight:700'>{change_str}</span>",
                unsafe_allow_html=True
            )
            st.markdown(f"*{st.session_state.current_reason}*")
            st.markdown("</div>", unsafe_allow_html=True)

            if not st.session_state.game_over:
                if st.button("다음 라운드 →", use_container_width=True):
                    go_next_round()
                    st.rerun()

    if st.session_state.history:
        st.markdown("### 📜 진행 기록")
        for item in reversed(st.session_state.history):
            with st.expander(f"라운드 {item['round']} — {item['speaker']}"):
                st.write(f"**외계인의 말**: {item['question']}")
                st.write(f"**내 답변**: {item['choice']}")
                st.write(f"**의심도 변화**: {item['change']:+d}")
                st.write(f"**판정 이유**: {item['reason']}")

    if st.session_state.game_over:
        st.markdown("<div class='ending-box'>", unsafe_allow_html=True)
        st.markdown(f"## {st.session_state.ending_title}")
        st.write(st.session_state.ending_desc)
        st.markdown(f"**최종 의심도**: {st.session_state.suspicion} / {MAX_SUSPICION}")
        st.markdown("</div>", unsafe_allow_html=True)

        col1, col2 = st.columns(2)
        with col1:
            if st.button("🔄 다시 플레이", use_container_width=True):
                reset_game()
                start_game()
                st.rerun()
        with col2:
            if st.button("📋 기록 새로고침", use_container_width=True):
                st.rerun()