# Agentic Validation Framework

Validates features before building to ensure alignment with mission.

## Usage

```bash
# Run all agents
python3 agents/agentic_orchestrator.py "Your feature idea"

# Or run individual agents
python3 agents/requirements_validator.py "Feature"
python3 agents/clarification_agent.py "Feature"
python3 agents/forward_thinking.py "Feature"
```

## Agents

1. **requirements_validator.py** - Checks for costly services, validates alignment
2. **clarification_agent.py** - Asks questions before building
3. **forward_thinking.py** - Analyzes implications and opportunities
4. **agentic_orchestrator.py** - Runs all three in sequence

## Mission Principles

- Zero cost (no subscriptions, no paid services)
- Self-hosted (no vendor lock-in)
- Accessible (WCAG compliant)
- Free for all (no donations accepted)