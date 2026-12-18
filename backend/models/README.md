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
