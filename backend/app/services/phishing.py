"""Phishing detection service."""

import re
from typing import List, Tuple

SUSPICIOUS_KEYWORDS = [
    "urgent", "verify", "account suspended", "click here", "password",
    "bank", "lottery", "winner", "free money", "confirm identity",
    "wire transfer", "login now", "security alert", "unusual activity",
]

SUSPICIOUS_URL_PATTERNS = [
    r"bit\.ly", r"tinyurl", r"@.*@", r"\d{1,3}\.\d{1,3}\.\d{1,3}\.\d{1,3}",
    r"login-.*-secure", r"paypal.*\.(tk|ml|ga|cf)", r"\.ru/", r"\.cn/",
]


def analyze_phishing(input_type: str, content: str) -> Tuple[int, str, List[str]]:
    """
    Rule-based phishing analysis.
    Returns (risk_score 0-100, risk_level, findings).
    """
    score = 0
    findings: List[str] = []
    content_lower = content.lower()

    if input_type == "url":
        if not content_lower.startswith(("http://", "https://")):
            score += 15
            findings.append("URL missing http/https scheme")
        if content_lower.startswith("http://"):
            score += 20
            findings.append("Uses insecure HTTP")
        for pattern in SUSPICIOUS_URL_PATTERNS:
            if re.search(pattern, content_lower):
                score += 15
                findings.append(f"Suspicious URL pattern: {pattern}")
        if len(content) > 100:
            score += 10
            findings.append("Unusually long URL")

    for kw in SUSPICIOUS_KEYWORDS:
        if kw in content_lower:
            score += 10
            findings.append(f"Suspicious keyword: '{kw}'")

    if "@" in content and input_type == "url":
        score += 25
        findings.append("URL contains @ symbol (possible obfuscation)")

    if re.search(r"[A-Z]{5,}", content):
        score += 5
        findings.append("Excessive uppercase (shouting)")

    score = min(score, 100)

    if score >= 70:
        level = "High Risk"
    elif score >= 35:
        level = "Suspicious"
    else:
        level = "Safe"

    if not findings:
        findings.append("No significant threats detected")

    return score, level, findings
