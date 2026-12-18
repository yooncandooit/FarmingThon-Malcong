"""호칭 없는 이름("민수가 카드를…")을 잡는 한국어 PII NER. mask()가 정규식 다음에 부른다.

모델: atonlee/koelectra-ko-pii-ner (Apache-2.0, KoELECTRA-small, int8 ONNX 14.7MB, 문장당 약 1ms).
NAME 라벨만 쓴다. 숫자·주소는 모델이 종류를 자주 헷갈려서 정규식이 맡는다(실험: 1588-1234를 주민번호로,
1366을 우편번호로 봄). 모델 파일이 없거나 실행이 실패하면 빈 결과를 돌려준다 → 정규식만으로 계속 동작.
모델 파일 받기: backend/models/README.md
"""

import json
import logging
import os
from functools import lru_cache
from pathlib import Path

MODEL_DIR = Path(
    os.environ.get("PII_NER_DIR", Path(__file__).resolve().parents[2] / "models/koelectra-ko-pii-ner")
)
_log = logging.getLogger(__name__)


@lru_cache(maxsize=1)
def _load():
    try:
        import numpy as np
        import onnxruntime as ort
        from tokenizers import Tokenizer

        tok = Tokenizer.from_file(str(MODEL_DIR / "tokenizer.json"))
        # ponytail: 512토큰(한국어 약 600~800자)을 넘는 뒷부분의 이름은 못 잡는다. 대화 한 턴은 이보다 짧다.
        tok.enable_truncation(512)
        sess = ort.InferenceSession(str(MODEL_DIR / "model_int8.onnx"), providers=["CPUExecutionProvider"])
        id2label = {int(k): v for k, v in json.loads((MODEL_DIR / "config.json").read_text())["id2label"].items()}
        inputs = {i.name for i in sess.get_inputs()}
        return np, tok, sess, id2label, inputs
    except Exception as e:  # 본문이 섞이지 않게 예외 종류만 남긴다(절대 규칙 5)
        _log.warning("pii_ner_unavailable: %s", type(e).__name__)
        return None


def name_spans(text: str) -> list[tuple[int, int]]:
    """text 안에서 사람 이름의 (시작, 끝) 문자 위치. 모델을 못 쓰면 []."""
    loaded = _load()
    if loaded is None or not text.strip():
        return []
    np, tok, sess, id2label, inputs = loaded
    try:
        enc = tok.encode(text)
        feed = {
            "input_ids": np.array([enc.ids], dtype=np.int64),
            "attention_mask": np.array([enc.attention_mask], dtype=np.int64),
            "token_type_ids": np.array([enc.type_ids], dtype=np.int64),
        }
        labels = sess.run(None, {k: v for k, v in feed.items() if k in inputs})[0][0].argmax(-1)
    except Exception as e:
        _log.warning("pii_ner_failed: %s", type(e).__name__)
        return []

    spans: list[list[int]] = []
    inside = False
    for (start, end), label_id in zip(enc.offsets, labels):
        if start == end:  # [CLS]/[SEP]
            continue
        label = id2label[int(label_id)]
        if label == "B-NAME" or (label == "I-NAME" and not inside):
            spans.append([start, end])
            inside = True
        elif label == "I-NAME":
            spans[-1][1] = end
        else:
            inside = False
    return [(s, e) for s, e in spans]
