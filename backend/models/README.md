# models

## koelectra-ko-pii-ner (guard 이름 가리기)

- 출처: https://huggingface.co/atonlee/koelectra-ko-pii-ner (Apache-2.0)
- 쓰는 파일: `onnx/model_int8.onnx` → `model_int8.onnx`, `onnx/tokenizer.json`, `config.json`
- 없으면 `app/guard`는 정규식만으로 동작한다(호칭 없는 이름은 못 가림). 다른 위치는 `PII_NER_DIR`로 지정.

받기:

```bash
cd backend && uv run --no-project --with huggingface_hub python -c "
from huggingface_hub import hf_hub_download as d; import shutil
R='atonlee/koelectra-ko-pii-ner'
for s,t in [('onnx/model_int8.onnx','model_int8.onnx'),('onnx/tokenizer.json','tokenizer.json'),('config.json','config.json')]:
    shutil.copy(d(R,s),'models/koelectra-ko-pii-ner/'+t)"
```

sha256 (받은 날 2026-12-18):
- model_int8.onnx `53cd2da73867d0a66ea2bec70b582d164115803788438bd63fd8a9ed365868e7`
- tokenizer.json `9bc85a2412ae3694bffac69cb152a9aafd59fd0357e540a343fa9daa62099c38`
- config.json `65b1c2e17c4eb6d4f5be29e4374784a03c7b886229af948757e55f3b79444a23`

## multilingual-e5-small (복지서비스 검색)

- 출처: https://huggingface.co/intfloat/multilingual-e5-small (MIT)
- 고정 리비전: `614241f622f53c4eeff9890bdc4f31cfecc418b3`
- 필수 파일: `onnx/model.onnx`, `onnx/tokenizer.json`. 두 파일 모두 같은 리비전에서 받는다.
- 기본 디렉터리: `backend/models/multilingual-e5-small`. 다른 위치는 `MALCONG_E5_DIR`로 지정한다.

문서 벡터 `data/clean/services.npy`는 저장소에 커밋되어 있으므로 **모델만 내려받으면 된다**.
저장소 루트에서 한 번 실행한다.

```bash
mkdir -p backend/models/multilingual-e5-small
model_url=https://huggingface.co/intfloat/multilingual-e5-small/resolve/614241f622f53c4eeff9890bdc4f31cfecc418b3/onnx
for model_file in model.onnx tokenizer.json; do
  curl --fail --location --output "backend/models/multilingual-e5-small/${model_file}" "${model_url}/${model_file}"
done
shasum -a 256 backend/models/multilingual-e5-small/*
```

sha256 (받은 날 2026-12-19):
- model.onnx `ca456c06b3a9505ddfd9131408916dd79290368331e7d76bb621f1cba6bc8665`
- tokenizer.json `0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39`

정제 DB(`data/clean/malcong.sqlite`)의 서비스 문서가 바뀌었으면 벡터를 다시 만들어 함께 커밋한다.
벡터가 DB나 모델과 맞지 않으면 검색이 `Rebuild ...` 오류를 낸다.

```bash
(cd backend && uv run python -m app.retrieval.embeddings)
```

문서 벡터의 기본 경로는 `data/clean/services.npy`이며 `MALCONG_SERVICE_VECTORS`로 바꿀 수 있다.
준비가 끝나면 검색 프로세스는 로컬
파일만 읽는다. 모델 파일을 교체했으면 프로세스를 다시 시작한다.
