import re
from dataclasses import dataclass

try:
    from langdetect import detect
    LANGDETECT_OK = True
except Exception:
    LANGDETECT_OK = False

HINGLISH_MAP = {
    r"\bband\s*hai\b": "is down/stopped",
    r"\bbandh\s*hai\b": "is closed/down",
    r"\bchal\s*raha\s*hai\b": "is running",
    r"\bnahi\s*chal\s*raha\b": "is not working",
    r"\bho\s*gaya\b": "is done/completed",
    r"\bkaro\b": "do/perform",
    r"\bkarna\s*hai\b": "need to do",
    r"\bdekho\b": "check",
    r"\bbhejo\b": "send",
    r"\bdikhao\b": "show",
    r"\bbatao\b": "tell",
    r"\babhi\b": "now/immediately",
    r"\bjaldi\b": "urgently",
    r"\bkya\s*hai\b": "what is the status of",
    r"\bkitna\s*hai\b": "how much is the",
    r"\bmein\b": "in the",
    r"\bko\b": "to/for",
    r"\bse\b": "from",
    r"\bhai\b": "is/are",
    r"\bkab\s*hoga\b": "when will it happen",
    r"\bkab\b": "when",
    r"\bkahan\b": "where",
    r"\bkya\b": "what",
    r"\bkaise\b": "how",
    r"\bthik\b": "correct/fine",
    r"\bgalat\b": "wrong/incorrect",
}

HINDI_SCRIPT = re.compile(r"[\u0900-\u097F]")
COMPILED = [(re.compile(p, re.IGNORECASE), v) for p, v in HINGLISH_MAP.items()]


@dataclass
class LangAnalysis:
    original: str
    normalized: str
    language: str        # en | hi | hinglish
    hinglish_hits: list[str]


def analyze(text: str) -> LangAnalysis:
    has_devanagari = bool(HINDI_SCRIPT.search(text))
    hits = [p.pattern for p, _ in COMPILED if p.search(text)]
    has_hinglish = len(hits) > 0

    if has_devanagari:
        lang = "hi"
    elif has_hinglish:
        lang = "hinglish"
    else:
        lang = "en"
        if LANGDETECT_OK:
            try:
                detected = detect(text)
                if detected == "hi":
                    lang = "hi"
            except Exception:
                pass

    normalized = text
    if lang in ("hinglish", "hi"):
        for pattern, replacement in COMPILED:
            normalized = pattern.sub(replacement, normalized)

    return LangAnalysis(
        original=text,
        normalized=normalized.strip(),
        language=lang,
        hinglish_hits=hits,
    )


def extract_key_terms(text: str) -> list[str]:
    stopwords = {"the","a","an","is","are","was","i","me","we","you","it","this","that","and","or","in","on","at","to","for","of","with","by","from"}
    return [w for w in re.findall(r"\b[a-z]\w{2,}\b", text.lower()) if w not in stopwords]
