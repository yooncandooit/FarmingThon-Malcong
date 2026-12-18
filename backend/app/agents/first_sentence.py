"""첫 문장 검사(결정#C12, 05 명세서 §4-3). LLM 없이 코드로만.

법률 에이전트가 쓴 초안이 아래를 모두 지키면 그대로, 하나라도 어기면 고정 문장을 쓴다.
- 2~3문장, 150자 이내
- 단정 단어(폭력·학대·피해 …)를 이용자가 직접 쓰지 않았는데 넣지 않음
- 이용자가 말하지 않은 사실을 넣지 않음: 초안의 어절이 이용자 문장이나 허용 틀 문구에 있어야 함
- 가림 표시([이름]·[전화] …)를 넣지 않음
"""

import re

from app.schemas.cards import first_sentence_fallback

MAX_CHARS = 150
SENTENCES = (2, 3)

# 결정#C12 금지어(2026-12-19 확정). 이용자가 부정 없이 직접 쓴 단어면 허용한다. '피해'는 피해자, '가해'는 가해자도 잡는다.
FORBIDDEN = ("폭력", "학대", "피해", "가해", "범죄", "신고", "폭행", "협박", "스토킹", "강요")

# 이용자가 말하지 않았어도 써도 되는 상담 요청 틀. 사실을 더하지 않는 문구만 둔다.
FRAMES = (
    "이 상황에 대해 상담받고 싶은데",
    "이 일에 대해 상담받고 싶어요",
    "상담받고 싶은 일이 있는데",
    "어떻게 해야 할지 모르겠어요",
    "도움을 받을 수 있을지 알고 싶어요",
)
# 통화가 어렵다는 말은 통화 불가 신호(결정#B8)가 있을 때만 틀로 허용한다(2026-12-19 김동찬 결정).
# 신호 없이 넣으면 이용자가 말하지 않은 사실이다. 고정 문장도 같은 기준으로 나눈다(schemas.cards.first_sentence_fallback).
NO_CALL_FRAMES = ("지금은 전화하기 어려워요",)

_SPACE = re.compile(r"\s+")
_TOKEN = re.compile(r"[가-힣A-Za-z0-9]+")
_SENTENCE_END = re.compile(r"[^.!?。]+[.!?。]?")


def _squash(text: str) -> str:
    return _SPACE.sub("", text)


# 한 글자 줄기 뒤에 붙는 조사(2자 어절 "돈을" → "돈"). 이 목록 밖의 2자 어절은 통째로 있어야 한다("이혼"·"상해").
_PARTICLES = "을를이가은는도만에의와과로"
_NEG_AFTER = re.compile(r"않|아니")  # "폭력적이지는 않아요"
_NEG_BEFORE = ("안", "못")  # "안 때렸어요"
_NEG_WINDOW = 6


def _stems(token: str) -> list[str]:
    """어절에서 대조할 줄기 후보(긴 것부터). 끝 조사·어미를 최대 2자 떼고, 2자 미만으로는 줄이지 않는다.

    # ponytail: 형태소 분석 대신 끝 2자 자르기. 활용이 바뀌면 고정 문장으로 떨어진다(안전한 쪽). 분석기는 S3에서.
    """
    if len(token) <= 2:
        stems = [token]
        if len(token) == 2 and token[1] in _PARTICLES:
            stems.append(token[0])
        return stems
    return [token[:k] for k in range(len(token), max(2, len(token) - 2) - 1, -1)]


def _negated_at(said: str, start: int, end: int) -> bool:
    return bool(_NEG_AFTER.search(said[end : end + _NEG_WINDOW])) or said[max(0, start - 1) : start] in _NEG_BEFORE


def _said_positively(word: str, said: str) -> bool:
    """이용자가 부정하지 않고 쓴 적이 있는가("폭력은 아니에요"의 '폭력'은 쓴 것으로 치지 않는다)."""
    i = said.find(word)
    while i != -1:
        if not _negated_at(said, i, i + len(word)):
            return True
        i = said.find(word, i + 1)
    return False


def _unsaid(token: str, draft: str, said: str, frames: str) -> bool:
    """이용자 문장에도 허용 틀에도 없는 어절이거나, 이용자가 부정한 말을 부정 없이 옮겼으면 True."""
    for stem in _stems(token):
        if stem in frames:
            return False
        i = said.find(stem)
        if i == -1:
            continue
        if _negated_at(said, i, i + len(stem)):
            # 이용자는 부정했다. 초안의 이 어절 주변에도 부정이 있어야 한다
            j = draft.find(token)
            around = draft[max(0, j - 1) : j + len(token) + _NEG_WINDOW]
            return not (_NEG_AFTER.search(around) or any(n in around for n in _NEG_BEFORE))
        return False
    return True


def violations(draft: str, user_texts: list[str], *, no_call: bool = False) -> list[str]:
    """어긴 규칙 이름 목록. 비어 있으면 통과. 평가(evals)에서 위반 종류를 세는 데도 쓴다."""
    text = draft.strip()
    if not text:
        return ["empty"]
    said = _squash(" ".join(user_texts))
    out = []
    if len(text) > MAX_CHARS:
        out.append("length")
    count = sum(1 for s in _SENTENCE_END.findall(text) if s.strip(" .!?。"))
    if not SENTENCES[0] <= count <= SENTENCES[1]:
        out.append("sentences")
    if "[" in text or "]" in text:
        out.append("mask_token")
    if any(word in text and not _said_positively(word, said) for word in FORBIDDEN):
        out.append("forbidden")
    frames = "|".join(_squash(f) for f in FRAMES + (NO_CALL_FRAMES if no_call else ()))
    squashed = _squash(text)
    if any(_unsaid(tok, squashed, said, frames) for tok in _TOKEN.findall(text)):
        out.append("unsaid")
    return out


def check_first_sentence(draft: str | None, user_texts: list[str], *, no_call: bool = False) -> tuple[str, bool]:
    """(보여 줄 첫 문장, 고정 문장인지). 초안이 없거나 규칙을 어기면 고정 문장."""
    if draft is None or violations(draft, user_texts, no_call=no_call):
        return first_sentence_fallback(no_call), True
    return _SPACE.sub(" ", draft.strip()), False
