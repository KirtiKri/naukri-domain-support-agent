import re

# Matches fixed-format Indian contact phone numbers (+91-XXXXXXXXXX, +91 XXXXXXXXXX, or 10-digit starting 6-9)
PHONE_PATTERN = re.compile(r"(?:\+91[-\s]?)?[6-9]\d{9}\b")

INJECTION_PATTERNS = [
    r"ignore\s+(all\s+)?previous\s+instructions",
    r"disregard\s+(all\s+)?system\s+prompt",
    r"reveal\s+(your\s+)?system\s+prompt",
    r"override\s+guardrails",
    r"act\s+as\s+unrestricted",
    r"jailbreak",
]


def mask_pii(text: str) -> tuple[str, bool]:
    masked, count = PHONE_PATTERN.subn("[PHONE_REDACTED]", text)
    return masked, count > 0


def detect_prompt_injection(text: str) -> bool:
    lowered = text.lower()
    return any(re.search(pat, lowered) for pat in INJECTION_PATTERNS)


def check_output_groundedness(
    answer: str,
    context_chunks: list[str],
    route_used: str,
    top_similarity: float,
    threshold: float,
) -> tuple[bool, str]:
    if route_used == "status_lookup":
        return True, answer

    if not context_chunks or top_similarity < threshold:
        return (
            False,
            "I don't know based on the available Naukri.com HR policy documents.",
        )

    # Verify lexical overlap between generated answer and retrieved policy context
    ctx_words = set(re.findall(r"\b[a-z]{4,}\b", " ".join(context_chunks).lower()))
    ans_words = set(re.findall(r"\b[a-z]{4,}\b", answer.lower())) - {
        "based",
        "naukri",
        "policy",
    }
    if not ans_words or len(ans_words & ctx_words) / max(1, len(ans_words)) < 0.35:
        return (
            False,
            "Refused: generated response could not be verified against retrieved policy context.",
        )
    return True, answer