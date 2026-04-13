#!/usr/bin/env python3
"""
Agentic Orchestrator
Runs all validation agents in sequence and provides comprehensive feedback
"""

import sys
import subprocess
import json


def run_agent(agent_script: str, idea: str) -> dict:
    try:
        result = subprocess.run(
            [f"python3", f"agents/{agent_script}", idea],
            capture_output=True,
            text=True,
            timeout=30,
        )
        return {
            "success": True,
            "output": result.stdout,
            "exit_code": result.returncode,
        }
    except Exception as e:
        return {"success": False, "error": str(e)}


def print_separator(title: str):
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)


def main():
    if len(sys.argv) < 2:
        print('Usage: agentic_orchestrator.py "feature idea"')
        print("\nExample:")
        print('  ./agentic_orchestrator.py "Add YouTube audio extraction"')
        sys.exit(1)

    idea = " ".join(sys.argv[1:])

    print_separator("AGENTIC VALIDATION FRAMEWORK")
    print(f"Feature: {idea}\n")

    print_separator("1. REQUIREMENTS VALIDATOR")
    req_result = run_agent("requirements_validator.py", idea)
    if req_result["success"]:
        print(req_result["output"])
    else:
        print(f"Error: {req_result['error']}")

    print_separator("2. CLARIFICATION AGENT")
    clar_result = run_agent("clarification_agent.py", idea)
    if clar_result["success"]:
        print(clar_result["output"])
    else:
        print(f"Error: {clar_result['error']}")

    print_separator("3. FORWARD-THINKING AGENT")
    fwd_result = run_agent("forward_thinking.py", idea)
    if fwd_result["success"]:
        print(fwd_result["output"])
    else:
        print(f"Error: {fwd_result['error']}")

    print_separator("VERDICT")
    req_approved = req_result["success"] and req_result["exit_code"] == 0

    if req_approved:
        print("✅ RESULT: BUILD APPROVED")
        print("\nThe feature aligns with mission requirements.")
        print("Answer the clarification questions, then proceed with build!")
    else:
        print("❌ RESULT: BUILD NOT APPROVED")
        print("\nThe feature has issues that need resolution.")
        print("Review the Requirements Validator output above.")

    print("\n" + "=" * 60)
    print("Validation complete. Use this output to guide your build!")
    sys.exit(0 if req_approved else 1)


if __name__ == "__main__":
    main()
