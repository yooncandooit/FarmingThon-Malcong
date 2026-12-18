"""Build and load the offline multilingual-e5-small service index."""

import hashlib
import json
import os
from functools import cached_property, lru_cache
from pathlib import Path
from tempfile import NamedTemporaryFile

import numpy as np
import onnxruntime as ort
from tokenizers import Tokenizer

from app.config import ROOT

from .catalog import Service, load_services

DIMENSIONS = 384
MODEL_REVISION = "614241f622f53c4eeff9890bdc4f31cfecc418b3"
INDEX_FIELDS = ("service_id", "document_hash", "encoder_hash", "vector")


def _model_dir() -> Path:
    return Path(os.environ.get("MALCONG_E5_DIR") or ROOT / "backend/models/multilingual-e5-small")


def index_path() -> Path:
    return Path(os.environ.get("MALCONG_SERVICE_VECTORS") or ROOT / "data/clean/services.npy")


class Encoder:
    def __init__(self, directory: Path):
        self.model = directory / "model.onnx"
        self.tokenizer_file = directory / "tokenizer.json"
        if not self.model.is_file() or not self.tokenizer_file.is_file():
            raise FileNotFoundError(f"Prepare the local e5 files in {directory} (backend/models/README.md)")
        self.tokenizer = Tokenizer.from_file(str(self.tokenizer_file))
        self.tokenizer.enable_truncation(max_length=512)
        self.tokenizer.enable_padding(pad_id=1, pad_token="<pad>")
        self.session = ort.InferenceSession(str(self.model), providers=["CPUExecutionProvider"])

    @cached_property
    def fingerprint(self) -> str:
        digest = hashlib.sha256(MODEL_REVISION.encode())
        for path in (self.model, self.tokenizer_file):
            with path.open("rb") as file:
                digest.update(hashlib.file_digest(file, "sha256").digest())
        return digest.hexdigest()

    def encode(self, texts: list[str]) -> np.ndarray:
        tokens = self.tokenizer.encode_batch(texts)
        masks = np.asarray([token.attention_mask for token in tokens], dtype=np.int64)
        values = {
            "input_ids": np.asarray([token.ids for token in tokens], dtype=np.int64),
            "attention_mask": masks,
            "token_type_ids": np.asarray([token.type_ids for token in tokens], dtype=np.int64),
        }
        feed = {input_.name: values[input_.name] for input_ in self.session.get_inputs()}
        hidden = self.session.run(["last_hidden_state"], feed)[0]
        pooled = (hidden * masks[:, :, None]).sum(axis=1) / masks.sum(axis=1, keepdims=True)
        norms = np.linalg.norm(pooled, axis=1, keepdims=True)
        if pooled.shape != (len(texts), DIMENSIONS) or not np.isfinite(pooled).all() or (norms == 0).any():
            raise ValueError("The local e5 model returned invalid embeddings")
        return (pooled / norms).astype(np.float32)


@lru_cache(maxsize=1)
def _encoder(directory: Path) -> Encoder:
    return Encoder(directory)


def _passage(service: Service) -> str:
    fields = filter(None, (service.name, service.summary, service.themes))
    return "passage: " + "\n".join(fields)


def _document_hash(passage: str) -> str:
    return hashlib.sha256(passage.encode()).hexdigest()


def build_index() -> Path:
    services = load_services()
    if not services:
        raise ValueError("No services found in the configured SQLite database")
    encoder = _encoder(_model_dir())
    documents = [_passage(service) for service in services]
    id_width = max(len(service.service_id) for service in services)
    dtype = [
        ("service_id", f"U{id_width}"),
        ("document_hash", "U64"),
        ("encoder_hash", "U64"),
        ("vector", "f4", (DIMENSIONS,)),
    ]
    index = np.empty(len(services), dtype=dtype)
    index["service_id"] = [service.service_id for service in services]
    index["document_hash"] = [_document_hash(document) for document in documents]
    index["encoder_hash"] = encoder.fingerprint
    for start in range(0, len(documents), 16):
        batch = documents[start:start + 16]
        index["vector"][start:start + len(batch)] = encoder.encode(batch)

    target = index_path()
    target.parent.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=target.parent, prefix=".services-", suffix=".npy", delete=False) as file:
        temp = Path(file.name)
        try:
            np.save(file, index, allow_pickle=False)
            file.close()
            temp.replace(target)
        finally:
            temp.unlink(missing_ok=True)
    return target


def _validated_vectors(services: list[Service], encoder: Encoder) -> np.ndarray:
    path = index_path()
    if not path.is_file():
        raise FileNotFoundError(f"Build the service vector index first: {path}")
    index = np.load(path, allow_pickle=False)
    ids = [service.service_id for service in services]
    hashes = [_document_hash(_passage(service)) for service in services]
    if (
        index.ndim != 1 or index.dtype.names != INDEX_FIELDS
        or index["service_id"].tolist() != ids or index["document_hash"].tolist() != hashes
        or not (index["encoder_hash"] == encoder.fingerprint).all()
        or index["vector"].shape != (len(services), DIMENSIONS)
        or not np.isfinite(index["vector"]).all()
        or not np.allclose(np.linalg.norm(index["vector"], axis=1), 1.0, atol=1e-4)
    ):
        raise ValueError(f"Service vectors do not match the current database or encoder. Rebuild {path}")
    return index["vector"]


def rank(query: str, services: list[Service], eligible_ids: set[str]) -> list[tuple[Service, float]]:
    if not eligible_ids:
        return []
    encoder = _encoder(_model_dir())
    vectors = _validated_vectors(services, encoder)
    scores = vectors @ encoder.encode([f"query: {query}"])[0]
    matches = [(item, float(score)) for item, score in zip(services, scores) if item.service_id in eligible_ids]
    return sorted(matches, key=lambda item: (-item[1], item[0].service_id))


if __name__ == "__main__":
    print(json.dumps({"index": str(build_index()), "model_revision": MODEL_REVISION}))
