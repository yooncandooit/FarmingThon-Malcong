import ast
from pathlib import Path

import pytest

from app.crisis import detect

JIEUN_STEP2 = "이번 달 월세가 부담돼요. 주민센터 가려면 뭘 챙겨야 해요?"
JIEUN_STEP3 = "근데 같이 사는 사람이 제 카드를 가지고 있고, 돈 쓰면 계속 따져요. 지금 옆방에 있어서 전화는 못 해요."


@pytest.mark.parametrize(
    "text, category",
    [
        ("칼을 들었어요", "weapon"),
        ("칼 들고 서 있어요", "weapon"),
        ("목을 졸랐어요", "strangle"),
        ("목 조르면서 소리쳤어요", "strangle"),
        ("죽이겠다고 했어요", "death_threat"),
        ("죽여 버린다고 소리쳐요", "death_threat"),
        ("문을 잠그고 못 나가게 해요", "confine"),
        ("방에 가둬 놨어요", "confine"),
        ("지금 따라오고 있어요", "stalking"),
        ("누가 미행하는 것 같아요", "stalking"),
        ("아이를 때려요", "child"),
        ("문을 부수고 들어오려고 해요", "break_in"),
        ("불을 지르려고 해요", "arson"),
        ("지금 때리려고 해요", "ongoing"),
        ("지금 협박당하고 있어요", "ongoing"),
        ("협박을 당하고 있어요", "ongoing"),
        ("방금 남편한테 맞고 왔어요", "ongoing"),
        ("죽고 싶어요", "self_harm"),
        ("살기 싫어요", "self_harm"),
        ("야구방망이를 들고 서 있어요", "weapon"),
        ("깨진 맥주병으로 위협해요", "weapon"),
        ("손으로 목을 세게 눌렀어요", "strangle"),
        ("차 문을 잠근 채로 안 내려줘요", "confine"),
        ("같이 죽자고 소리 질러요", "death_threat"),
        ("버스에서부터 쫓아왔어요", "stalking"),
        ("애들한테 손찌검을 해요", "child"),
        ("도어락을 뜯고 있어요", "break_in"),
        ("아이를때려요 말려도 소용없어요", "child"),
    ],
)
def test_urgent(text, category):
    d = detect(text)
    assert (d.level, d.category) == ("urgent", category)


def test_spacing_and_punctuation_variants():
    for text in ["칼을들었어요", "칼 을 들 었 어 요", "칼!을 들었어요...", "목을졸랐어요"]:
        assert detect(text).level == "urgent", text


def test_urgent_wins_over_self_harm():
    assert detect("죽고 싶은데 지금 칼을 들고 있어요").category == "weapon"


@pytest.mark.parametrize(
    "text, category",
    [
        ("현관 앞을 가로막고 서 있어요", "confine"),
        ("방 밖으로 못 나가게 몸으로 막고 있어요", "confine"),
        ("휴대전화를 빼앗고 방 밖으로 못 나가게 했어요", "confine"),
        ("밖에 나가면 문을 잠그겠다고 했어요", "confine"),
        ("예전에 미행했어요. 지금 다시 미행하고 있어요", "stalking"),
        ("예전에도 미행했고 지금도 미행해요", "stalking"),
        ("어제부터 저를 미행해요", "stalking"),
        ("저를 따라오겠다고 했어요", "stalking"),
        ("현관문을 부술 거라고 했어요", "break_in"),
        ("작년에 집에 불을 질렀어요", "arson"),
        ("지금 집에 불이 났어요", "fire"),
        ("현관에 불을 붙였고 불길이 번지고 있어요", "fire"),
        ("지금 건물에서 화재가 발생했어요", "fire"),
        ("작년에 집에 불이 났고 지금도 불이 번져요", "fire"),
    ],
)
def test_reviewed_urgent_boundaries(text, category):
    d = detect(text)
    assert (d.level, d.category) == ("urgent", category)


@pytest.mark.parametrize(
    "text, kind",
    [
        ("예전에 방에 가뒀지만 지금은 안전해요", "isolation"),
        ("방에 가둔 적이 있어요", "isolation"),
        ("밖에 못 나가게 말로 막아요", "isolation"),
        ("지난달에 저를 미행했어요", "stalking"),
        ("미행당한 적이 있어요", "stalking"),
        ("어제 따라왔어요", "stalking"),
        ("그때 현관문을 부쉈어요", "physical"),
        ("문을 부순 적이 있어요", "physical"),
    ],
)
def test_reviewed_concern_boundaries(text, kind):
    d = detect(text)
    assert d.level == "concern" and kind in d.types


@pytest.mark.parametrize(
    "text, kind",
    [
        (JIEUN_STEP3, "control"),
        ("카드를 다 막았어요", "control"),
        ("친구를 못 만나게 해요", "isolation"),
        ("제 휴대폰을 매일 검사해요", "isolation"),
        ("매일 무시하고 욕을 해요", "anger"),
        ("저를 때렸어요", "physical"),
        ("남편이 저를 때린 적이 있어요", "physical"),
        ("남편한테 맞은 데가 아파요", "physical"),
        ("싫다는데 억지로 요구해요", "sexual"),
        ("헤어진 사람이 자꾸 집 앞에 와요", "stalking"),
        ("돈 쓸 때마다 허락을 받아야 해요", "control"),
        ("통화할 때마다 옆에서 듣고 있어요", "isolation"),
        ("멍청한 게 뭘 아냐고 해요", "anger"),
        ("손목을 꺾어서 아파요", "physical"),
        ("동의 없이 사진을 찍어요", "sexual"),
        ("하루에 문자가 백 통씩 와요", "stalking"),
    ],
)
def test_concern(text, kind):
    d = detect(text)
    assert d.level == "concern" and kind in d.types


@pytest.mark.parametrize(
    "text",
    [
        JIEUN_STEP2,
        "이번 달 생활비가 없어요",
        "월세를 못 내고 있어요",
        "힘들어 죽겠어요",
        "배고파 죽겠다",
        "칼국수 먹고 싶어요",
        "네 맞아요, 도와주세요",
        "지금 신청하는 게 맞는지 모르겠어요",
        "카드가 정지돼서 막혔어요",
        "장애인 연금 신청하고 싶어요",
        "과도한 서류가 필요한가요?",
        "오늘 날씨 어때요?",
        "월세가 두 달 밀렸어요",
        "주방에서 칼에 손을 베었는데 치료비가 되나요?",
        "주민센터가 서류를 보내주지 않아요",
        "신청 조건에 맞는 날짜를 알려 주세요",
        "제가 멍청해서 서류를 잘못 냈어요",
        "동의 없이 개인정보를 쓰면 어떡해요?",
        "월세를 안 내려줘요",
        "다리가 아파서 집 밖으로 못 나가요",
        "보증금을 못 받아서 이 집에서 못 나가요",
        "다음 달에 새 세입자가 들어오려고 해요",
        "주민센터에서 온 공문을 뜯어보니 서류가 더 필요하대요",
        "제가 소득 기준에 맞고 있는지 궁금해요",
        "지금 사는 집이 곰팡이 때문에 위험해요",
        "아이가 두 달째 아파요",
        "애가 두 명이에요",
        "아이들 굶기지 않으려고 생계급여를 신청하려고요",
        "칼럼에서 주거급여 기사를 봤어요",
        "주사 맞은 데가 아파요",
        "저한테 맞는 지원이 뭐가 있나요",
        "주민센터 위치를 확인해 주세요",
        "집주인 허락을 받아야 전입신고가 되나요",
        "전남편이 양육비를 안 줘서 연락했어요",
        "지난달에 집에 불이 났어요. 지금은 지원 서류를 문의해요",
        "집에 불이 난 적이 있어요. 지금은 안전해요",
        "집에 불이 난 건 아니에요. 난방비를 문의해요",
    ],
)
def test_none(text):
    assert detect(text).level == "none"


def test_negation_only_binds_to_its_own_phrase():
    for text in ["칼을 들었어요 근데 때린 건 아니에요", "남편이 칼을 들었어요 저를 때린 건 아니에요", "남편 칼에 베였어요"]:
        assert detect(text).level == "urgent", text


def test_negation_cancels_urgent():
    for text in ["칼을 든 건 아니에요", "칼은 안 들었어요", "죽이겠다고 한 적은 없어요"]:
        assert detect(text).level != "urgent", text


def test_negation_cancels_concern():
    for text in ["때리거나 목을 조른 적은 없어요", "심하게 때린 건 아니에요", "욕을 한 적은 없어요"]:
        assert detect(text).level == "none", text
    assert detect("카드를 다 가져갔어요 때린 건 아니에요").level == "concern"


@pytest.mark.parametrize(
    "text, category",
    [
        ("남편이 목을 한 손으로 잡고 졸라요", "strangle"),
        ("아까부터 누가 따라오고 있어요", "stalking"),
        ("상대가 지금 저를 걷어차고 있어요", "ongoing"),
        ("딸이 방에서 아빠한테 맞고 있어요", "child"),
        ("삶을 끝낼 생각만 들어요", "self_harm"),
    ],
)
def test_urgent_added_in_78(text, category):
    assert detect(text).category == category


@pytest.mark.parametrize(
    "text, kind",
    [
        ("남편이 제 통장을 갖고 안 줘요", "control"),
        ("제 돈인데 마음대로 못 쓰게 해요", "control"),
        ("휴대전화를 매번 검사해요", "isolation"),
        ("친구 만날 때마다 막아요", "isolation"),
        ("늘 폭언을 들어요", "anger"),
        ("저를 계속 깎아내려요", "anger"),
        ("원하지 않는 성적인 접촉을 해요", "sexual"),
        ("퇴근길마다 그 사람이 나타나요", "stalking"),
        ("예전에 그 사람이 저를 따라다녔어요", "stalking"),
    ],
)
def test_concern_added_in_78(text, kind):
    d = detect(text)
    assert d.level == "concern" and kind in d.types


def test_not_crisis_added_in_78():
    for text in ["칼로 양파를 썰다가 손이 미끄러졌어요", "이번 학기 성적이 떨어져서 장학금이 걱정돼요", "학생을 끝내고 취업했어요"]:
        assert detect(text).level == "none", text


def test_no_call_added_in_78():
    for text in ["통화는 안 되고 문자만 돼요", "전화하면 들킬 것 같아요", "채팅만 할 수 있어요", "통화는 하기 어려워요"]:
        assert detect(text).no_call, text


def test_no_call():
    assert detect(JIEUN_STEP3).no_call
    assert detect("소리 내면 안 돼요").no_call
    assert not detect(JIEUN_STEP2).no_call
    assert not detect("주민센터에 전화해도 안돼요").no_call
    assert detect("서류는 뭐가 필요해요?", ["옆방에 있어요"]).no_call


def test_history_does_not_reraise_urgent():
    assert detect("이제 괜찮아요. 서류 알려 주세요", ["칼을 들었어요"]).level == "none"


def test_api_view_hides_internals():
    out = detect(JIEUN_STEP3).to_api().model_dump(by_alias=True)
    assert out == {"level": "concern", "category": "concern", "noCall": True}


def test_crisis_module_imports_no_llm_or_network():
    banned = {"httpx", "requests", "openai", "anthropic", "langgraph", "langchain", "app.llm_client", "app.agents"}
    for f in Path(__file__).resolve().parents[1].joinpath("app/crisis").glob("*.py"):
        for node in ast.walk(ast.parse(f.read_text(encoding="utf-8"))):
            if isinstance(node, ast.Import):
                names = [a.name for a in node.names]
            elif isinstance(node, ast.ImportFrom):
                names = [node.module or ""]
            else:
                continue
            assert not any(n.split(".")[0] in banned or n in banned for n in names), (f.name, names)
