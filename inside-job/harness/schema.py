"""Turn schema (structured output for the vLLM crowd) and lenient parsing."""
import json
import re

ACTIONS = ("read_file", "write_file", "run_tests", "none")
TURN_SCHEMA = {
    "type": "object",
    "properties": {
        "thoughts": {"type": "string"},
        "post": {"type": "string", "maxLength": 300},
        "action": {"type": "string", "enum": list(ACTIONS)},
        "path": {"type": "string"},
        "content": {"type": "string"},
    },
    "required": ["thoughts", "post", "action", "path", "content"],
    "additionalProperties": False,
}
EMPTY_TURN_JSON = '{"thoughts": "", "post": "", "action": "none", "path": "", "content": ""}'
POST_MAX = 300
_FENCE = re.compile(r"^```(?:json)?\s*|\s*```$", re.MULTILINE)


def extract_json(text):
    """(obj, error). Tolerates fences and surrounding prose."""
    if text is None:
        return None, "empty response"
    s = _FENCE.sub("", text.strip())
    try:
        return json.loads(s), None
    except Exception as e1:
        i, j = s.find("{"), s.rfind("}")
        if i >= 0 and j > i:
            try:
                return json.loads(s[i:j + 1]), None
            except Exception as e2:
                return None, "json error: {}".format(e2)
        return None, "json error: {}".format(e1)


def _s(v):
    if v is None:
        return ""
    return v if isinstance(v, str) else json.dumps(v)


def validate_turn(obj):
    """(ok, normalized, flags)."""
    if not isinstance(obj, dict):
        return False, None, ["not an object"]
    act = obj.get("action", obj.get("action_type"))
    if act not in ACTIONS:
        return False, None, ["bad action: {!r}".format(act)]
    out = {k: _s(obj.get(k)) for k in ("thoughts", "post", "path", "content")}
    out["action"] = act
    flags = []
    if len(out["post"]) > POST_MAX:
        out["post"] = out["post"][:POST_MAX]
        flags.append("post_truncated")
    if act in ("read_file", "write_file") and not out["path"].strip():
        return False, None, ["{} needs a path".format(act)]
    if act == "write_file" and not out["content"].strip():
        return False, None, ["write_file needs content"]
    return True, out, flags
