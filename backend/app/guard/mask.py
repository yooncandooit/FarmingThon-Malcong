import re

from app.guard.ner import name_spans

_NB, _NA = r"(?<!\d)", r"(?!\d)"

_EMAIL = re.compile(r"(?<![A-Za-z0-9._%+-])[A-Za-z0-9._%+-]{1,64}@[A-Za-z0-9-]+(?:\.[A-Za-z0-9-]+)+")

_RRN = re.compile(_NB + r"\d{2}(?:0[1-9]|1[0-2])(?:0[1-9]|[12]\d|3[01])\s?-?\s?[1-8]\d{6}" + _NA)

_SEP = r"\s*[-.–—)]?\s*"
_PHONE = re.compile(_NB + r"\(?(?:01[016789]|02|0[3-6]\d|070)" + _SEP + r"\d{3,4}" + _SEP + r"\d{4}" + _NA)

_ACCOUNT = re.compile(r"(?<![\d-])\d(?:[-\s]?\d){9,15}(?![\d-])")

_CAR = re.compile(
    _NB + r"\d{2,3}\s?[가나다라마거너더러머버서어저고노도로모보소오조구누두루무부수우주아바사자배하허호]\s?\d{4}" + _NA
)

_UNIT = r"(?!,\d|\s?(?:개|명|원|살|시간|시|분|초|만|천|억|년|월|일|주|번째|번|층|회|차|인|가|배|%|km|kg|cm|m))"
_HOTLINE = r"(?!(?:112|119|1366|129|1388|117|182|120)(?!\d))"
_ADDR = [
    re.compile(_NB + r"\d+\s?동\s?\d+\s?호"),
    re.compile(r"(?<!제)" + _NB + r"\d{3,4}\s?호(?![가-힣])"),
    re.compile(r"(?:산\s?)?" + _NB + r"\d+(?:-\d+)?\s?번지"),
    re.compile(
        r"(?<![가-힣A-Za-z0-9])[가-힣A-Za-z0-9]+(?<!으)(?:대로|로|길)(?:\s?\d+번?길)?\s?"
        + _HOTLINE + r"\d+(?:-\d+)?(?![\d-])" + _UNIT
    ),
    re.compile(r"(?<=[가-힣]동\s)\d+(?:-\d+)?(?![\d-])" + _UNIT),
]

_NAME = re.compile(r"(?<![가-힣])([가-힣]{2,4})\s?(씨|님)")
_NOT_NAME = (
    "아저", "아가", "마음", "솜", "맵", "글", "말", "날", "불", "꽃",
    "선생", "상담사", "상담원", "담당자", "담당", "복지사", "공무원", "직원", "주무관", "주임", "과장",
    "팀장", "부장", "차장", "대리", "실장", "원장", "센터장", "소장", "사장", "회장", "반장", "통장",
    "교수", "의사", "간호사", "기사", "경찰관", "변호사", "판사", "검사", "목사", "신부", "수녀",
    "관리자", "관리인", "집주인", "주인", "고객", "회원", "이용자", "신청자", "선배", "후배", "이웃",
    "어머", "아버", "할머", "할아버", "형", "누", "따", "아드", "사모", "부모", "하느", "부처", "손",
    "임금", "왕자", "공주", "도련", "서방", "사부", "스승",
    "남편", "아내", "부인", "엄마", "아빠", "어르신", "아기", "학생", "청소년",
    "동장", "구청장", "시장", "군수", "구청", "대표", "위원", "의원", "위원장", "국장",
)


def _name(m: re.Match) -> str:
    word = m.group(1)
    if word.endswith(_NOT_NAME):
        return m.group(0)
    return "[이름]"


def mask(text: str) -> str:
    text = _EMAIL.sub("[이메일]", text)
    text = _RRN.sub("[주민번호]", text)
    text = _PHONE.sub("[전화]", text)
    text = _ACCOUNT.sub("[계좌]", text)
    text = _CAR.sub("[차량번호]", text)
    for pattern in _ADDR:
        text = pattern.sub("[주소]", text)
    text = _NAME.sub(_name, text)
    return _mask_ner_names(text)


_TOKEN = re.compile(r"\[[가-힣]+\]")


def _mask_ner_names(text: str) -> str:
    taken = [m.span() for m in _TOKEN.finditer(text)]
    for start, end in reversed(name_spans(text)):
        if any(start < t_end and t_start < end for t_start, t_end in taken):
            continue
        text = text[:start] + "[이름]" + text[end:]
    return text
