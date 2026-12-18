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
        tok.enable_truncation(512)
        sess = ort.InferenceSession(str(MODEL_DIR / "model_int8.onnx"), providers=["CPUExecutionProvider"])
        id2label = {int(k): v for k, v in json.loads((MODEL_DIR / "config.json").read_text())["id2label"].items()}
        inputs = {i.name for i in sess.get_inputs()}
        return np, tok, sess, id2label, inputs
    except Exception as e:
        _log.warning("pii_ner_unavailable: %s", type(e).__name__)
        return None


def name_spans(text: str) -> list[tuple[int, int]]:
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
        if start == end:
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
