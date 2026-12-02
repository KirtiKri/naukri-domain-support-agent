import jsonschema

AGENT_RESPONSE_SCHEMA = {
    "type": "object",
    "required": [
        "answer",
        "route_used",
        "grounded",
        "sources",
        "guardrail_triggered",
        "guardrails_fired",
        "escalation_score",
    ],
    "properties": {
        "answer": {"type": "string", "minLength": 1},
        "route_used": {
            "type": "string",
            "enum": ["rag_policy", "status_lookup", "guardrail_refusal"],
        },
        "grounded": {"type": "boolean"},
        "sources": {"type": "array", "items": {"type": "string"}},
        "guardrail_triggered": {"type": ["string", "null"]},
        "guardrails_fired": {"type": "array", "items": {"type": "string"}},
        "escalation_score": {"type": ["number", "null"], "minimum": 0.0, "maximum": 1.0},
    },
    "additionalProperties": False,
}


def validate_agent_response(payload: dict) -> dict:
    jsonschema.validate(instance=payload, schema=AGENT_RESPONSE_SCHEMA)
    return payload