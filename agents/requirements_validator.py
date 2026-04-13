#!/usr/bin/env python3
"""
Requirements Validator Agent
Validates features align with mission: zero-cost, accessible, self-hosted
"""

import sys
import re

REJECTED_SERVICES = [
    ("auth0", "Self-hosted JWT authentication"),
    ("firebase", "Self-hosted alternatives (SQLite/PostgreSQL)"),
    ("mongodb atlas", "PostgreSQL on your server"),
    ("aws s3", "Local storage or Hetzner block storage"),
    ("heroku", "Your Hetzner server"),
    ("railway", "Your Hetzner server"),
    ("vercel", "Your Hetzner server with Nginx"),
    ("netlify", "Your Hetzner server"),
    ("digitalocean", "Your Hetzner server"),
    ("stripe", "Keep it free - no donations accepted"),
    ("twilio", "Email-only or self-hosted alternative"),
    ("sendgrid", "Self-hosted SMTP or Mailhog"),
    ("sentry", "Local logging or simple error file"),
    ("datadog", "Local monitoring with Prometheus"),
    ("cloudflare", "Your Hetzner server with config"),
]

COSTLY_PATTERNS = [
    (r"monthly.*cost|cost.*per.*month|subscription", "Introduces ongoing cost"),
    (r"pay.*\d+.*/month|\$\d+/month", "Monthly expense"),
    (r"credit card|payment.*required", "Payment requirement"),
    (r"vendor.*lock.in", "Vendor lock-in risk"),
]

ACCESSIBILITY_REQUIREMENTS = [
    "screen reader",
    "keyboard.*navigation",
    "aria",
    "accessibility",
    "wcag",
]


def validate_requirement(idea: str) -> dict:
    idea_lower = idea.lower()
    issues = []
    warnings = []
    alternatives = []

    for service, alt in REJECTED_SERVICES:
        if service in idea_lower:
            issues.append(f"REJECTED: {service.title()} - use {alt}")
            alternatives.append(alt)

    for pattern, reason in COSTLY_PATTERNS:
        if re.search(pattern, idea_lower):
            issues.append(f"RED FLAG: {reason}")

    if any(word in idea_lower for word in ["login", "auth", "sign up", "register"]):
        if (
            "auth0" not in idea_lower
            and "jwt" not in idea_lower
            and "self-hosted" not in idea_lower
        ):
            warnings.append("Authentication needed - ensure self-hosted solution")

    if "api" in idea_lower and "external" in idea_lower:
        warnings.append("External API - check for rate limits and costs")

    is_approved = len(issues) == 0

    return {
        "status": "APPROVED" if is_approved else "REJECTED",
        "issues": issues,
        "warnings": warnings,
        "alternatives": alternatives,
        "alignment": check_alignment(idea_lower),
    }


def check_alignment(idea_lower: str) -> list:
    alignment = []
    positive_indicators = [
        ("voice", "Voice-controlled - accessible"),
        ("audio", "Audio-first - accessibility priority"),
        ("free", "Zero cost alignment"),
        ("self-hosted", "Self-hosted - no vendor lock"),
        ("open.source", "Open source - freedom"),
        ("sqlite", "Local database - free"),
        ("youtube", "YouTube - free extraction"),
        ("soundcloud", "SoundCloud - free API"),
    ]

    for indicator, desc in positive_indicators:
        if indicator in idea_lower:
            alignment.append(f"✓ {desc}")

    return alignment


def main():
    if len(sys.argv) < 2:
        print('Usage: requirements_validator.py "feature idea"')
        sys.exit(1)

    idea = " ".join(sys.argv[1:])
    result = validate_requirement(idea)

    print(f"\nRequirements Validation for: {idea}\n")
    print(f"STATUS: {result['status']}")

    if result["alignment"]:
        print("\nMission Alignment:")
        for a in result["alignment"]:
            print(f"  {a}")

    if result["issues"]:
        print("\nIssues:")
        for issue in result["issues"]:
            print(f"  ❌ {issue}")

    if result["alternatives"]:
        print("\nAlternatives:")
        for alt in result["alternatives"]:
            print(f"  → {alt}")

    if result["warnings"]:
        print("\nWarnings:")
        for warn in result["warnings"]:
            print(f"  ⚠️ {warn}")

    sys.exit(0 if result["status"] == "APPROVED" else 1)


if __name__ == "__main__":
    main()
