#!/usr/bin/env python3
"""
Clarification Agent
Generates intelligent questions before building any feature
"""

import sys
import json

QUESTION_TEMPLATES = {
    "voice": [
        "How should voice commands be triggered? (button, hotword, always-on)",
        "Which languages need to be supported?",
        "Should offline voice work without internet?",
        "How to handle misrecognition gracefully?",
    ],
    "audio": [
        "Stream directly or download for offline?",
        "What's the max file size per audio?",
        "How to handle slow connections?",
        "Auto-resume from last position?",
    ],
    "youtube": [
        "Extract server-side or client-side?",
        "Store files or stream on-demand?",
        "Handle playlists or single videos only?",
        "Rate limit per user?",
    ],
    "database": [
        "SQLite sufficient or need PostgreSQL?",
        "What's the expected data size?",
        "Need backups? How often?",
        "Migration strategy for updates?",
    ],
    "api": [
        "REST or GraphQL?",
        "Authentication method?",
        "Rate limiting needed?",
        "API versioning strategy?",
    ],
    "frontend": [
        "Mobile-first or desktop-first?",
        "Progressive Web App needed?",
        "Offline capability required?",
        "Accessibility level (A, AA, AAA)?",
    ],
    "telegram": [
        "Bot or mini-app?",
        "Handle group chats?",
        "Voice message input?",
        "Inline keyboard menus?",
    ],
}


def generate_questions(idea: str) -> dict:
    idea_lower = idea.lower()
    questions = []
    categories = set()

    for category, q_list in QUESTION_TEMPLATES.items():
        if category in idea_lower:
            categories.add(category)
            questions.extend(q_list)

    if not questions:
        questions = [
            "What's the primary use case for this feature?",
            "Who is the target user?",
            "What's the expected scale (users, data)?",
            "Any specific accessibility requirements?",
            "What's the timeline for this?",
            "How will success be measured?",
            "Any existing similar features to learn from?",
            "What's the minimum viable version?",
        ]

    return {
        "feature": idea,
        "categories": list(categories),
        "questions": questions,
        "priority_questions": questions[:4] if len(questions) > 4 else questions,
    }


def main():
    if len(sys.argv) < 2:
        print('Usage: clarification_agent.py "feature idea"')
        sys.exit(1)

    idea = " ".join(sys.argv[1:])
    result = generate_questions(idea)

    print(f"\nClarification Questions for: {idea}\n")
    print(f"Categories: {', '.join(result['categories']) or 'General'}")
    print(f"\nPriority Questions (answer first):")
    for i, q in enumerate(result["priority_questions"], 1):
        print(f"  {i}. {q}")

    print(f"\nAll Questions ({len(result['questions'])}):")
    for i, q in enumerate(result["questions"], 1):
        print(f"  {i}. {q}")

    print(f"\nTip: Answer the priority questions before proceeding!")
    sys.exit(0)


if __name__ == "__main__":
    main()
