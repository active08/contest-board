#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""현황판 미니앱의 api/load 응답을 이 사이트의 data.json 으로 바꿔 씁니다.

공개 저장소에 올라가는 파일이므로 표시용 필드만 남기고,
내부 경로·개인정보가 섞일 수 있는 값(added_at, updated_at, source, expired)은 버립니다.

사용 예:
    mini-app call <미니앱id> GET api/load > /tmp/load.json
    python3 sync_data.py /tmp/load.json
"""
import json
import sys

KEEP = ["id", "title", "org", "cat", "field", "deadline", "announce", "announce_note",
        "prize", "prize_total", "winners", "condition", "url", "effort", "match",
        "ev", "ev_parts", "checked", "won"]


def unwrap(obj):
    """mini-app call 결과(래퍼)든 api/load 본문이든 {as_of, events}를 찾아냅니다."""
    if isinstance(obj, dict):
        if "events" in obj:
            return obj
        for key in ("data", "body", "result", "answer"):
            if key in obj:
                found = unwrap(obj[key])
                if found:
                    return found
        body = obj.get("body")
        if isinstance(body, str):
            try:
                return unwrap(json.loads(body))
            except Exception:
                return None
    elif isinstance(obj, str):
        try:
            return unwrap(json.loads(obj))
        except Exception:
            return None
    return None


def main():
    if len(sys.argv) < 2:
        print("usage: python3 sync_data.py <api-load.json> [out=data.json]", file=sys.stderr)
        return 2
    src = open(sys.argv[1], encoding="utf-8").read()
    try:
        payload = unwrap(json.loads(src))
    except Exception:
        payload = None
    if not payload or not isinstance(payload.get("events"), list):
        print("api/load 응답에서 events를 찾지 못했습니다.", file=sys.stderr)
        return 1

    out = {
        "as_of": payload.get("as_of"),
        "events": [{k: e.get(k) for k in KEEP} for e in payload["events"] if e.get("id")],
    }
    path = sys.argv[2] if len(sys.argv) > 2 else "data.json"
    with open(path, "w", encoding="utf-8") as f:
        json.dump(out, f, ensure_ascii=False, indent=1)
    print("%s: %d events, as_of %s" % (path, len(out["events"]), out["as_of"]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
