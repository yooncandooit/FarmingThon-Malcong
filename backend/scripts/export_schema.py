import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

from pydantic.json_schema import models_json_schema

BACKEND = Path(__file__).resolve().parents[1]
ROOT = BACKEND.parent
sys.path.insert(0, str(BACKEND))

from app.schemas.chat import ChatRequest, ChatResponse  # noqa: E402
from app.schemas.places import PlacesResponse, RegionsResponse  # noqa: E402
from app.schemas.safety_net import SafetyNetResponse  # noqa: E402
from app.schemas.sse import CardsEvent, CrisisEvent, DoneEvent, ErrorEvent  # noqa: E402

SCHEMA_OUT = BACKEND / "app" / "schemas" / "api.schema.json"
TS_OUT = ROOT / "frontend" / "src" / "types" / "api.ts"

BANNER = (
    "/* 자동 생성 파일 — 직접 고치지 마세요.\n"
    " * 출처: backend/app/schemas (단일 출처)\n"
    " * 다시 만들기: cd backend && python scripts/export_schema.py\n"
    " */"
)


def _tidy(defs: dict) -> dict:
    renamed = {}
    for key, schema in defs.items():
        for prop in schema.get("properties", {}).values():
            prop.pop("title", None)
        new_key = key.removesuffix("-Output")
        if key.endswith("-Input"):
            new_key = key.removesuffix("-Input") + "Input"
        schema["title"] = new_key
        renamed[key] = new_key
    text = json.dumps(defs, ensure_ascii=False)
    for old, new in renamed.items():
        text = text.replace(f'"#/$defs/{old}"', f'"#/$defs/{new}"')
    return {renamed[k]: v for k, v in json.loads(text).items()}


def build_schema() -> dict:
    models = [
        (ChatRequest, "validation"),
        (ChatResponse, "serialization"),
        (CrisisEvent, "serialization"),
        (CardsEvent, "serialization"),
        (DoneEvent, "serialization"),
        (ErrorEvent, "serialization"),
        (RegionsResponse, "serialization"),
        (PlacesResponse, "serialization"),
        (SafetyNetResponse, "serialization"),
    ]
    refs, top = models_json_schema(models, ref_template="#/$defs/{model}")
    event_refs = [refs[(m, "serialization")] for m in (CrisisEvent, CardsEvent, DoneEvent, ErrorEvent)]
    top["$defs"]["ChatEvent"] = {"oneOf": event_refs}
    schema = {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "title": "MalcongApi",
        "type": "object",
        "additionalProperties": False,
        "properties": {
            "chatRequest": refs[(ChatRequest, "validation")],
            "chatResponse": refs[(ChatResponse, "serialization")],
            "chatEvent": {"$ref": "#/$defs/ChatEvent"},
            "regionsResponse": refs[(RegionsResponse, "serialization")],
            "placesResponse": refs[(PlacesResponse, "serialization")],
            "safetyNetResponse": refs[(SafetyNetResponse, "serialization")],
        },
        "$defs": top["$defs"],
    }
    text = json.dumps(schema, ensure_ascii=False)
    schema = json.loads(text)
    schema["$defs"] = _tidy(schema["$defs"])
    for prop in schema["properties"].values():
        ref = prop["$ref"].removeprefix("#/$defs/")
        prop["$ref"] = "#/$defs/" + ref.removesuffix("-Output").replace("-Input", "Input")
    return schema


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--no-ts", action="store_true", help="TS 타입은 만들지 않음")
    args = parser.parse_args()

    SCHEMA_OUT.write_text(json.dumps(build_schema(), ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"wrote {SCHEMA_OUT.relative_to(ROOT)}")
    if args.no_ts:
        return

    npx = shutil.which("npx")
    if npx is None:
        sys.exit("npx가 없어요. Node.js를 설치하거나 --no-ts로 실행하세요.")
    TS_OUT.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(
        [
            npx, "--yes", "json-schema-to-typescript@15",
            "--input", str(SCHEMA_OUT),
            "--output", str(TS_OUT),
            "--bannerComment", "",
            "--unreachableDefinitions",
            "--no-additionalProperties",
        ],
        check=True,
    )
    TS_OUT.write_text(BANNER + "\n\n" + TS_OUT.read_text(encoding="utf-8").lstrip(), encoding="utf-8")
    subprocess.run([npx, "--yes", "prettier@3", "--write", str(TS_OUT)], cwd=ROOT / "frontend", check=True)
    print(f"wrote {TS_OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
