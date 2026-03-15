from dataclasses import dataclass, field
from typing import Optional

# Built-in ambiguous enterprise terms — 4 pre-loaded departments: IT, FIN, HR, SALES
AMBIGUOUS: dict[str, dict[str, str]] = {
    "apple":       {"IT": "Apple Inc. technology product", "FIN": "Apple Inc. stock (AAPL)", "SALES": "Apple Inc. as customer/partner"},
    "issue":       {"IT": "support ticket or bug", "FIN": "invoice discrepancy", "HR": "employee grievance", "SALES": "customer complaint"},
    "line":        {"IT": "network/internet connection", "SALES": "product line or SKU range"},
    "stock":       {"FIN": "financial stock/shares", "SALES": "product availability/inventory"},
    "order":       {"SALES": "customer/sales order", "FIN": "purchase order", "IT": "work order"},
    "performance": {"IT": "system performance metrics", "HR": "employee performance review", "SALES": "sales figures and targets"},
    "down":        {"IT": "system/service unavailable", "SALES": "price reduction"},
    "report":      {"IT": "system-generated data report", "HR": "attendance or appraisal report", "FIN": "financial P&L report", "SALES": "sales report"},
    "ticket":      {"IT": "incident/support ticket", "HR": "leave or travel request"},
    "release":     {"IT": "software version release", "HR": "employee exit/separation"},
    "bill":        {"FIN": "invoice/bill to pay", "IT": "bill of materials (BOM)"},
    "master":      {"IT": "master data or git branch", "HR": "master employee record", "FIN": "master chart of accounts"},
    "load":        {"IT": "server CPU/memory load", "SALES": "bulk order load"},
    "resource":    {"IT": "server or compute resource", "HR": "human resource / headcount"},
    "lead":        {"SALES": "sales lead / prospect", "IT": "technical lead", "HR": "team lead"},
    "pipeline":    {"SALES": "sales pipeline / deal funnel", "IT": "CI/CD or data pipeline"},
    "account":     {"SALES": "customer account", "FIN": "financial account/ledger", "IT": "system user account"},
    "package":     {"IT": "software package or library", "SALES": "product bundle/deal package", "HR": "compensation package"},
    "target":      {"SALES": "sales quota or revenue target", "HR": "performance target/KPI", "IT": "deployment target"},
    "escalate":    {"IT": "escalate a support ticket", "HR": "escalate an HR grievance", "SALES": "escalate to senior sales rep"},
}


@dataclass
class AmbiguousTerm:
    term: str
    interpretations: dict[str, str]
    resolved: Optional[str] = None
    resolved_by: Optional[str] = None


@dataclass
class AmbiguityResult:
    terms: list[AmbiguousTerm] = field(default_factory=list)
    confidence: float = 0.90
    level: str = "high"
    needs_clarification: bool = False
    clarification_question: Optional[str] = None
    clarification_term: Optional[str] = None

    def to_dict(self) -> dict:
        return {
            "terms": [{"term": t.term, "interpretations": t.interpretations, "resolved": t.resolved, "resolved_by": t.resolved_by} for t in self.terms],
            "confidence": self.confidence,
            "level": self.level,
            "needs_clarification": self.needs_clarification,
            "clarification_question": self.clarification_question,
        }


def analyze(query: str, dept: Optional[str] = None, vocab: Optional[list[dict]] = None, session_memory: Optional[dict] = None) -> AmbiguityResult:
    lower = query.lower()
    tokens = lower.split()
    phrases = list(tokens)
    for i in range(len(tokens) - 1):
        phrases.append(f"{tokens[i]} {tokens[i+1]}")

    session_memory = session_memory or {}
    vocab = vocab or []
    found: list[AmbiguousTerm] = []
    seen: set[str] = set()

    # Check built-in ambiguous terms
    for phrase in phrases:
        if phrase in AMBIGUOUS and phrase not in seen:
            seen.add(phrase)
            entry = AMBIGUOUS[phrase]
            dept_resolved = entry.get(dept) if dept else None
            session_resolved = session_memory.get(phrase)
            resolved = dept_resolved or session_resolved
            resolved_by = ("department" if dept_resolved else "session" if session_resolved else None)
            found.append(AmbiguousTerm(term=phrase, interpretations=dict(entry), resolved=resolved, resolved_by=resolved_by))

    # Check custom vocabulary
    for vt in vocab:
        term_lower = vt["term"].lower()
        aliases = [a.lower() for a in vt.get("aliases", [])]
        for phrase in phrases:
            if phrase in seen:
                continue
            if phrase == term_lower or phrase in aliases:
                seen.add(phrase)
                found.append(AmbiguousTerm(term=phrase, interpretations={}, resolved=vt["definition"], resolved_by="vocabulary"))

    # Score confidence
    confidence = 0.90
    unresolved = []
    for t in found:
        if t.resolved:
            confidence -= 0.08
        else:
            confidence -= 0.30
            unresolved.append(t)
    if dept:
        confidence = min(confidence + 0.10, 1.0)
    confidence = round(max(0.05, min(confidence, 1.0)), 2)

    level = "high" if confidence > 0.80 else ("medium" if confidence >= 0.50 else "low")

    # Build clarification question
    clarq = None
    clarterm = None
    if level != "high" and unresolved:
        t = unresolved[0]
        opts = list(t.interpretations.values())
        if len(opts) >= 2:
            clarq = f'When you say "{t.term}", do you mean {opts[0]} or {opts[1]}?'
        elif opts:
            clarq = f'Is "{t.term}" referring to {opts[0]}?'
        else:
            clarq = f'Could you clarify what you mean by "{t.term}"?'
        clarterm = t.term
    elif level == "low":
        clarq = "Your query has several terms that could mean different things. Could you share more context about your department and what you need?"

    return AmbiguityResult(
        terms=found,
        confidence=confidence,
        level=level,
        needs_clarification=(level != "high" and (bool(unresolved) or level == "low")),
        clarification_question=clarq,
        clarification_term=clarterm,
    )
