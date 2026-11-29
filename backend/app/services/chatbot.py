"""Rule-based cybersecurity chatbot (no external API required)."""

from typing import List, Tuple

KNOWLEDGE = [
    (["arp", "spoof", "mitm"], "ARP spoofing sends fake ARP replies to map an IP to the attacker's MAC, enabling man-in-the-middle attacks. Defense: static ARP entries, Dynamic ARP Inspection on switches, network segmentation."),
    (["password", "strong", "strength"], "Use 12+ characters with uppercase, lowercase, numbers, and symbols. Avoid reuse. Use a password manager and enable MFA."),
    (["phishing", "email"], "Phishing tricks users into revealing credentials via fake emails/sites. Check sender domain, avoid urgent links, verify URLs, report suspicious mail."),
    (["aes", "encryption", "cryptography"], "AES-256 is a symmetric encryption standard. GCM mode provides confidentiality and integrity. Never hardcode keys in source code."),
    (["jwt", "token"], "JWTs carry signed claims for stateless auth. Store securely, use short expiry, HTTPS only, and validate signatures server-side."),
    (["sql injection", "sqli"], "SQL injection exploits unsanitized input. Use parameterized queries/ORM, least privilege DB accounts, and input validation."),
    (["xss"], "Cross-Site Scripting injects malicious scripts. Escape output, use CSP headers, and sanitize user input."),
    (["firewall", "ids", "ips"], "Firewalls filter traffic by rules. IDS detects anomalies; IPS can block. Combine with logging and incident response."),
    (["ransomware"], "Ransomware encrypts files for extortion. Backups, patch management, email filtering, and user training reduce risk."),
    (["mfa", "2fa", "two factor"], "MFA adds a second factor (TOTP, hardware key). Even if password leaks, account stays protected."),
    (["hash", "sha"], "SHA-256 produces a fixed-size digest for integrity checks. Use bcrypt/Argon2 for password hashing, not SHA alone."),
    (["vpn"], "VPNs encrypt traffic between client and gateway. They protect on public Wi-Fi but don't replace endpoint security."),
]


def get_chatbot_reply(message: str) -> str:
    msg = message.lower().strip()
    if not msg:
        return "Ask me about cybersecurity topics: passwords, phishing, encryption, ARP spoofing, JWT, and more."

    for keywords, answer in KNOWLEDGE:
        if any(k in msg for k in keywords):
            return answer

    return (
        "I'm your security awareness assistant. I can explain threats (phishing, ARP spoofing, XSS), "
        "cryptography (AES, hashing), and best practices (MFA, strong passwords). "
        "Try asking: 'How do I create a strong password?' or 'What is ARP spoofing?'"
    )
