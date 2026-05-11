# CodeVault Agent - Devpost Submission Text

## Project Title

CodeVault Agent: Gemini-Powered Code Knowledge Agent with MongoDB MCP

## Short Description

CodeVault Agent is an AI-powered agent that uses Gemini's reasoning and MongoDB's MCP server to help development teams manage, discover, and reason about their codebase knowledge — turning scattered code into searchable, actionable intelligence.

## The Problem It Solves

Development teams struggle with knowledge silos, code duplication, onboarding friction, and inconsistent patterns. When a developer asks "How do we handle authentication?" or "Has anyone implemented rate limiting?", the answer is usually buried in Slack threads, wikis, or someone's head. CodeVault Agent makes codebase knowledge instantly accessible by ingesting code patterns, architectural decisions, and best practices, then using Gemini to reason about them on demand.

## How It Works

1. **Ingest**: Point the agent at your codebase. It reads source files, detects patterns (repository, middleware, decorator, service), and stores them in MongoDB via the MCP server.

2. **Reason**: When you ask a question, the agent searches MongoDB for relevant patterns, decisions, and snippets, then uses Gemini's advanced reasoning to synthesize an answer.

3. **Retrieve**: Get instant answers with code examples, architectural context, and related decisions — not just search results.

4. **Document**: Add architectural decisions with full context (what was decided, why, what alternatives were considered) and they become part of the searchable knowledge base.

## MongoDB MCP Integration

The agent uses MongoDB's MCP server for all data operations:
- **Patterns collection**: Stores detected code patterns with metadata
- **Decisions collection**: Stores architectural decision records
- **Code snippets collection**: Stores searchable code snippets
- **Full-text search**: MongoDB's search capabilities power knowledge retrieval

This is not a demo integration — every query and ingest operation goes through the MongoDB MCP server.

## What I Built

A complete Gemini-powered agent with:
- Multi-step code ingestion with pattern detection
- Natural language querying with Gemini reasoning
- MongoDB MCP integration for persistent storage
- Architectural decision documentation
- Interactive CLI and demo mode
- Demo data seeded for testing

## How I Built It

- **Google Cloud Agent Builder** for agent orchestration and Gemini integration
- **MongoDB MCP Server** for persistent knowledge storage and retrieval
- **Gemini 3** for code pattern detection and answer reasoning
- **Python** with Pydantic for typed data models
- **PyMongo** for MongoDB connectivity

## What I Learned

Building an agent that reasons about code taught me that retrieval-augmented generation (RAG) is just the beginning. The real power comes when the agent can:
1. **Detect patterns** automatically during ingestion
2. **Connect decisions** to the code they affect
3. **Suggest follow-ups** based on what it found

The MongoDB MCP integration was straightforward — the typed function interface makes it easy to build structured agent tools.

## What's Next

- Google Cloud Agent Builder deployment for production use
- Git repository integration for automatic ingestion on push
- Team collaboration features (shared knowledge bases)
- Code review assistance with pattern-based suggestions

## Links

- GitHub: https://github.com/benjamenhoffman/codevault-agent
