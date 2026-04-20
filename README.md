# DungeonCrawler

Turn-based dungeon crawler — FastAPI backend, SQLite, WebSocket combat, JWT auth.

## Getting Started

```bash
cp .env.example .env
# Fill in SECRET_KEY, ANTHROPIC_API_KEY or GEMINI_API_KEY
pip install -r requirements.txt
uvicorn game.main:app --reload
```

API docs: http://localhost:8000/docs

## Joplin COS Governance

This project is governed by [Joplin COS](https://github.com/jlhelwig/Joplin_RAG) —
a three-tier compliance engine that evaluates every commit against corporate rules
before it lands.

| Tier | Location | Purpose |
|------|----------|---------|
| Tier 1 | `corp_data/Tier1/` | Constitution — immutable principles, hard blocks |
| Tier 2 | `corp_data/Tier2/` | Enforceable rules — violations block commits |
| Tier 3 | `corp_data/Tier3/` | Guidelines — advisory warnings |

Rule changes require a Scribe ticket approved by the designated authority.
Tier 1 changes require CIO approval. Tier 2 requires Lead approval.

### Setting Up Joplin on a Fresh Clone

If you've cloned this repo and want full governance enforcement:

**1. Install Joplin globally (one-time):**
```bash
git clone https://github.com/jlhelwig/Joplin_RAG.git
# Add to ~/.zshrc:
alias joplin="/usr/local/bin/python3.13 /path/to/Joplin_RAG/joplin_onboarding/onboarding.py"
alias joplin-server="/usr/local/bin/python3.13 /path/to/Joplin_RAG/joplin_core/joplin_server.py"
source ~/.zshrc
```

**2. Register the MCP server with Claude Code (one-time):**
```bash
claude mcp add --scope user --transport stdio joplin -- \
  /usr/local/bin/python3.13 /path/to/Joplin_RAG/joplin_mcp/mcp_server.py
```

**3. Index the rules and install the pre-commit hook:**
```bash
cd /path/to/DungeonCrawler
joplin-index corp_data/
joplin-hook --project-dir .
```

**4. Start the Joplin server:**
```bash
joplin-server
```

The pre-commit hook will now evaluate every commit. Violations are blocked or
warned depending on tier. The audit log is at http://localhost:8000/audit.

### Without Joplin

The game works without Joplin installed — you just lose commit enforcement.
The `corp_data/` rule files are there for reference but won't be enforced.
