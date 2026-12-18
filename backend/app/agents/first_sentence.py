import re

from app.schemas.cards import first_sentence_fallback

MAX_CHARS = 150
SENTENCES = (2, 3)

FORBIDDEN = ("폭력", "학대", "피해", "가해", "범죄", "신고", "폭행", "협박", "스토킹", "강요")

FRAMES = (
    "이 상황에 대해 상담받고 싶은데",
    "이 일에 대해 상담받고 싶어요",
    "상담받고 싶은 일이 있는데",
    "어떻게 해야 할지 모르겠어요",
    "도움을 받을 수 있을지 알고 싶어요",
)
NO_CALL_FRAMES = ("지금은 전화하기 어려워요",)

_SPACE = re.compile(r"\s+")
_TOKEN = re.compile(r"[가-힣A-Za-z0-9]+")
_SENTENCE_END = re.compile(r"[^.!?。]+[.!?。]?")


def _squash(text: str) -> str:
    return _SPACE.sub("", text)


_PARTICLES = "을를이가은는도만에의와과로"
_NEG_AFTER = re.compile(r"않|아니")
_NEG_BEFORE = ("안", "못")
_NEG_WINDOW = 6


def _stems(token: str) -> list[str]:
    if len(token) <= 2:
        stems = [token]
        if len(token) == 2 and token[1] in _PARTICLES:
            stems.append(token[0])
        return stems
    return [token[:k] for k in range(len(token), max(2, len(token) - 2) - 1, -1)]


def _negated_at(said: str, start: int, end: int) -> bool:
    return bool(_NEG_AFTER.search(said[end : end + _NEG_WINDOW])) or said[max(0, start - 1) : start] in _NEG_BEFORE


def _said_positively(word: str, said: str) -> bool:
    i = said.find(word)
    while i != -1:
        if not _negated_at(said, i, i + len(word)):
            return True
        i = said.find(word, i + 1)
    return False


def _unsaid(token: str, draft: str, said: str, frames: str) -> bool:
    for stem in _stems(token):
        if stem in frames:
            return False
        i = said.find(stem)
        if i == -1:
            continue
        if _negated_at(said, i, i + len(stem)):
            j = draft.find(token)
            around = draft[max(0, j - 1) : j + len(token) + _NEG_WINDOW]
            return not (_NEG_AFTER.search(around) or any(n in around for n in _NEG_BEFORE))
        return False
    return True


def violations(draft: str, user_texts: list[str], *, no_call: bool = False) -> list[str]:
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
    if draft is None or violations(draft, user_texts, no_call=no_call):
        return first_sentence_fallback(no_call), True
    return _SPACE.sub(" ", draft.strip()), False
