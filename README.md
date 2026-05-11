# CodeVault Agent 🔐

**Gemini-Powered Code Knowledge Agent with MongoDB MCP Integration**

A submission for the [Google Cloud Rapid Agent Hackathon](https://rapid-agent.devpost.com) — MongoDB Track.

---

## What It Does

CodeVault Agent is an AI-powered agent that helps development teams manage, discover, and reason about their codebase knowledge. It uses **Gemini's advanced reasoning** for understanding code patterns and **MongoDB's MCP server** for persistent storage and retrieval.

### The Problem

Development teams struggle with:
- **Knowledge silos**: Code patterns, architectural decisions, and best practices live in developers' heads
- **Code duplication**: Teams rewrite solutions because they can't find existing implementations
- **Onboarding friction**: New developers spend weeks learning the codebase
- **Inconsistent patterns**: Different developers solve the same problem differently

### The Solution

CodeVault Agent solves this by:
1. **Ingesting** code patterns, decisions, and documentation into MongoDB
2. **Reasoning** about code using Gemini to extract patterns and relationships
3. **Retrieving** relevant knowledge when developers ask questions
4. **Suggesting** patterns and approaches based on existing codebase knowledge

## Architecture

```
┌───────────────────────────────────────────────────┐
│           Developer (asks questions)              │
└─────────────────┬─────────────────────────────────┘
                  │
                  ▼
┌───────────────────────────────────────────────────┐
│        Google Cloud Agent Builder                  │
│        (Gemini 3 + Agent Orchestration)            │
│                                                    │
│  ┌─────────────┐  ┌──────────────┐  ┌──────────┐ │
│  │ Code        │  │ Pattern      │  │ Knowledge │ │
│  │ Ingestion   │  │ Reasoning    │  │ Retrieval │ │
│  │ Tool        │  │ Tool         │  │ Tool      │ │
│  └──────┬──────┘  └──────┬───────┘  └─────┬─────┘ │
└─────────┼────────────────┼────────────────┼────────┘
          │                │                │
          │    MCP Protocol│                │
          ▼                ▼                ▼
┌───────────────────────────────────────────────────┐
│           MongoDB MCP Server                       │
│                                                    │
│  ┌──────────┐  ┌──────────┐  ┌───────────────┐   │
│  │ patterns │  │ decisions│  │ code_snippets  │   │
│  │ collection│  │ collection│ │ collection     │   │
│  └──────────┘  └──────────┘  └───────────────┘   │
│                                                    │
│  ┌──────────┐  ┌──────────┐  ┌───────────────┐   │
│  │ reviews  │  │ docs     │  │ relationships │   │
│  │ collection│  │ collection│ │ collection     │   │
│  └──────────┘  └──────────┘  └───────────────┘   │
└───────────────────────────────────────────────────┘
```

## Key Features

### 1. Multi-Step Code Ingestion
The agent can ingest entire codebases, extracting:
- Function signatures and their purposes
- Architecture patterns (e.g., "This service follows the repository pattern")
- Design decisions and their rationale
- Code snippets with metadata

### 2. Intelligent Pattern Reasoning
Using Gemini's advanced reasoning, the agent can:
- Identify repeated patterns across the codebase
- Detect anti-patterns and suggest improvements
- Map relationships between components
- Understand context and intent behind code

### 3. Knowledge Retrieval
When a developer asks a question, the agent:
1. Searches MongoDB for relevant patterns and snippets
2. Uses Gemini to reason about the best approach
3. Returns actionable suggestions with code examples

### 4. Decision Documentation
The agent automatically documents architectural decisions:
- What was decided
- Why it was decided
- What alternatives were considered
- When it was decided

## How to Run

### Prerequisites
- Python 3.10+
- MongoDB Atlas account (free tier works)
- Google Cloud account with Gemini API access

### Setup

```bash
# Clone the repository
git clone https://github.com/benjamenhoffman/codevault-agent.git
cd codevault-agent

# Install dependencies
pip install -e .

# Set environment variables
export MONGODB_URI="mongodb+srv://..."
export GEMINI_API_KEY="..."
export GOOGLE_CLOUD_PROJECT="..."

# Run the agent
python -m codevault_agent.main
```

### Using with Google Cloud Agent Builder

1. Open Google Cloud Agent Builder in the Google Cloud Console
2. Create a new agent
3. Connect the MongoDB MCP server
4. Add the CodeVault tools from this repository
5. Configure the system prompt from `config/system_prompt.md`

## Demo

```bash
# Run the interactive demo
python demo/demo_agent.py
```

Example interactions:
```
User: "How do we handle authentication in our API?"
Agent: "Based on your codebase, authentication is handled using JWT tokens
       with the middleware pattern. Here's the existing implementation:

       1. AuthService generates tokens (src/auth/service.py:45)
       2. AuthMiddleware validates tokens (src/middleware/auth.py:12)
       3. Protected routes use @require_auth decorator (src/utils/decorators.py:8)

       This follows the decision documented on 2024-03-15 to use JWT over
       session-based auth for API statelessness."

User: "I need to add rate limiting to our API"
Agent: "Your team hasn't implemented rate limiting yet, but based on your
       existing middleware pattern, I recommend:

       1. Create RateLimitMiddleware similar to AuthMiddleware
       2. Use Redis for rate counting (consistent with your caching decision)
       3. Apply the @rate_limit decorator alongside @require_auth

       Here's a code snippet based on your patterns:
       ..."
```

## Tech Stack

- **Gemini 3** — Reasoning engine for code understanding
- **Google Cloud Agent Builder** — Agent orchestration and deployment
- **MongoDB MCP Server** — Persistent knowledge storage and retrieval
- **Python** — Agent implementation
- **Pydantic** — Typed data models

## License

MIT
