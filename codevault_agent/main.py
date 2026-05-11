"""CodeVault Agent Main - Gemini-Powered Code Knowledge Agent.

This is the main entry point for the CodeVault Agent. It provides
an interactive agent that uses Gemini for reasoning and MongoDB
via MCP for knowledge storage and retrieval.
"""

from __future__ import annotations

import asyncio
import json
import os
import sys
from typing import Optional

from .models import (
    CodeSnippet,
    Decision,
    IngestRequest,
    IngestResult,
    Pattern,
    QueryRequest,
    QueryResult,
)
from .mongodb_client import MongoDBMCPClient


class CodeVaultAgent:
    """
    AI-powered code knowledge agent.

    Uses Gemini for reasoning and MongoDB MCP server for persistent storage.
    """

    def __init__(self, mongo_uri: Optional[str] = None):
        self.db = MongoDBMCPClient(mongo_uri=mongo_uri)
        self.db.seed_demo_data()

    async def query(self, request: QueryRequest) -> QueryResult:
        """
        Query the code knowledge base.

        This is a multi-step operation:
        1. Search MongoDB for relevant patterns, decisions, and snippets
        2. Use Gemini to reason about the best answer
        3. Return structured results with reasoning
        """
        # Step 1: Search MongoDB
        patterns = await self.db.search_patterns(request.query, request.project, request.max_results)
        decisions = await self.db.search_decisions(request.query, request.project, request.max_results)
        snippets = await self.db.search_snippets(request.query, request.project, request.max_results)

        # Step 2: Reason about the answer
        # In production, this calls Gemini through Google Cloud Agent Builder
        # For demo, we use structured reasoning
        answer = self._generate_answer(request.query, patterns, decisions, snippets)
        reasoning = self._generate_reasoning(request.query, patterns, decisions, snippets)
        suggestions = self._generate_suggestions(request.query, patterns, decisions)

        confidence = 0.85 if (patterns or decisions or snippets) else 0.3

        return QueryResult(
            query=request.query,
            answer=answer,
            patterns_found=patterns,
            snippets_found=snippets,
            decisions_found=decisions,
            reasoning=reasoning,
            confidence=confidence,
            suggestions=suggestions,
        )

    async def ingest(self, request: IngestRequest) -> IngestResult:
        """
        Ingest code into the knowledge base.

        This is a multi-step operation:
        1. Read the source code
        2. Use Gemini to identify patterns
        3. Store patterns, decisions, and snippets in MongoDB
        """
        patterns_detected = 0
        snippets_stored = 0
        decisions_inferred = 0
        errors = []

        if not os.path.exists(request.source_path):
            return IngestResult(
                source_path=request.source_path,
                errors=[f"Source path not found: {request.source_path}"],
            )

        # Read source files
        if os.path.isfile(request.source_path):
            files = [request.source_path]
        else:
            files = []
            for root, dirs, fnames in os.walk(request.source_path):
                for fname in fnames:
                    if fname.endswith(('.py', '.js', '.ts', '.java', '.go', '.rs')):
                        files.append(os.path.join(root, fname))

        for fpath in files[:20]:  # Limit to 20 files
            try:
                with open(fpath, "r", errors="replace") as f:
                    code = f.read()

                # Store as snippet
                snippet = CodeSnippet(
                    title=os.path.basename(fpath),
                    description=f"Code from {fpath}",
                    code=code[:2000],  # Limit code size
                    language=self._detect_language(fpath),
                    file_path=fpath,
                    project=request.project,
                    tags=request.tags + [self._detect_language(fpath)],
                )
                await self.db.store_snippet(snippet)
                snippets_stored += 1

                # Detect patterns (in production, Gemini does this)
                if request.auto_detect_patterns:
                    detected = self._detect_patterns(code, fpath, request.project)
                    for pattern in detected:
                        await self.db.store_pattern(pattern)
                        patterns_detected += 1

            except Exception as e:
                errors.append(f"Error processing {fpath}: {str(e)}")

        return IngestResult(
            source_path=request.source_path,
            patterns_detected=patterns_detected,
            snippets_stored=snippets_stored,
            decisions_inferred=decisions_inferred,
            errors=errors,
        )

    async def add_decision(self, decision: Decision) -> str:
        """Add an architectural decision to the knowledge base."""
        return await self.db.store_decision(decision)

    async def get_stats(self) -> dict:
        """Get knowledge base statistics."""
        return await self.db.get_stats()

    def _detect_language(self, path: str) -> str:
        ext_map = {
            ".py": "python", ".js": "javascript", ".ts": "typescript",
            ".java": "java", ".go": "go", ".rs": "rust",
        }
        _, ext = os.path.splitext(path)
        return ext_map.get(ext, "unknown")

    def _detect_patterns(self, code: str, file_path: str, project: str) -> list[Pattern]:
        """Detect patterns in code (simplified - Gemini does this in production)."""
        patterns = []
        code_lower = code.lower()

        # Detect class patterns
        if "class " in code and "def " in code:
            class_name = self._extract_class_name(code)
            if class_name:
                # Check for common patterns
                if any(kw in class_name.lower() for kw in ["repository", "repo", "dao", "store"]):
                    patterns.append(Pattern(
                        name=f"{class_name} - Repository Pattern",
                        description=f"Data access layer in {os.path.basename(file_path)} that follows the repository pattern.",
                        pattern_type="repository",
                        file_path=file_path,
                        language=self._detect_language(file_path),
                        project=project,
                        tags=["repository", "data-access"],
                    ))

                if any(kw in class_name.lower() for kw in ["middleware", "handler", "interceptor"]):
                    patterns.append(Pattern(
                        name=f"{class_name} - Middleware Pattern",
                        description=f"Middleware component in {os.path.basename(file_path)} that processes requests/responses.",
                        pattern_type="middleware",
                        file_path=file_path,
                        language=self._detect_language(file_path),
                        project=project,
                        tags=["middleware", "request-processing"],
                    ))

                if any(kw in class_name.lower() for kw in ["service", "manager", "controller"]):
                    patterns.append(Pattern(
                        name=f"{class_name} - Service Layer",
                        description=f"Service layer component in {os.path.basename(file_path)} that encapsulates business logic.",
                        pattern_type="service",
                        file_path=file_path,
                        language=self._detect_language(file_path),
                        project=project,
                        tags=["service", "business-logic"],
                    ))

        # Detect decorator patterns
        if "@" in code and "def " in code:
            patterns.append(Pattern(
                name=f"Decorator Pattern in {os.path.basename(file_path)}",
                description="Python decorator pattern used for cross-cutting concerns.",
                pattern_type="decorator",
                file_path=file_path,
                language="python",
                project=project,
                tags=["decorator", "cross-cutting"],
            ))

        return patterns

    def _extract_class_name(self, code: str) -> Optional[str]:
        """Extract the first class name from code."""
        import re
        match = re.search(r'class\s+(\w+)', code)
        return match.group(1) if match else None

    def _generate_answer(
        self, query: str, patterns: list[Pattern], decisions: list[Decision], snippets: list[CodeSnippet]
    ) -> str:
        """Generate an answer based on knowledge base results."""
        if not patterns and not decisions and not snippets:
            return f"I couldn't find specific information about '{query}' in the knowledge base. Consider ingesting the relevant code or adding a decision document."

        parts = []

        if patterns:
            parts.append(f"Based on your codebase, I found {len(patterns)} relevant pattern(s):")
            for p in patterns[:3]:
                parts.append(f"  - **{p.name}**: {p.description[:100]}...")
                if p.code_snippet:
                    parts.append(f"    ```{p.language}\n    {p.code_snippet[:200]}...\n    ```")

        if decisions:
            parts.append(f"\nRelevant architectural decision(s):")
            for d in decisions[:2]:
                parts.append(f"  - **{d.title}**: {d.decision[:100]}...")
                if d.rationale:
                    parts.append(f"    Rationale: {d.rationale[:100]}...")

        if snippets:
            parts.append(f"\nFound {len(snippets)} relevant code snippet(s).")

        return "\n".join(parts)

    def _generate_reasoning(
        self, query: str, patterns: list[Pattern], decisions: list[Decision], snippets: list[CodeSnippet]
    ) -> str:
        """Generate reasoning about the query results."""
        if not patterns and not decisions and not snippets:
            return "No matching knowledge found. The query may not align with ingested patterns or decisions."

        reasoning_parts = [
            f"Query analysis: '{query}'",
            f"  - Patterns matched: {len(patterns)}",
            f"  - Decisions matched: {len(decisions)}",
            f"  - Snippets matched: {len(snippets)}",
        ]

        if patterns:
            types = [p.pattern_type for p in patterns]
            reasoning_parts.append(f"  - Pattern types: {', '.join(set(types))}")

        if decisions:
            reasoning_parts.append("  - Decisions provide context for architectural choices")

        return "\n".join(reasoning_parts)

    def _generate_suggestions(
        self, query: str, patterns: list[Pattern], decisions: list[Decision]
    ) -> list[str]:
        """Generate follow-up suggestions."""
        suggestions = []

        if not patterns and not decisions:
            suggestions.append("Try ingesting more code from your project: ingest('/path/to/project')")
            suggestions.append("Add architectural decisions: add_decision(title, context, decision)")

        if patterns:
            pattern_types = set(p.pattern_type for p in patterns)
            if "middleware" in pattern_types:
                suggestions.append("Ask about how middleware is chained together")
            if "repository" in pattern_types:
                suggestions.append("Ask about database query patterns")

        return suggestions[:5]


async def interactive_mode():
    """Run the agent in interactive mode."""
    agent = CodeVaultAgent()

    print("=" * 70)
    print("  CodeVault Agent - Gemini-Powered Code Knowledge Agent")
    print("  Google Cloud Rapid Agent Hackathon - MongoDB Track")
    print("=" * 70)
    print()
    print("  Commands:")
    print("    query <question>   - Ask about your codebase")
    print("    ingest <path>      - Ingest code from a path")
    print("    stats              - Show knowledge base statistics")
    print("    demo               - Run demo queries")
    print("    exit               - Exit")
    print()

    while True:
        try:
            user_input = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            break

        if not user_input:
            continue

        if user_input.lower() in ("exit", "quit", "q"):
            break

        if user_input.lower() == "stats":
            stats = await agent.get_stats()
            print(f"\n📊 Knowledge Base Stats:")
            for k, v in stats.items():
                print(f"  {k}: {v}")
            print()
            continue

        if user_input.lower() == "demo":
            await run_demo(agent)
            continue

        if user_input.startswith("ingest "):
            path = user_input[7:].strip()
            result = await agent.ingest(IngestRequest(source_path=path))
            print(f"\n📦 Ingest Results:")
            print(f"  Patterns detected: {result.patterns_detected}")
            print(f"  Snippets stored: {result.snippets_stored}")
            print(f"  Decisions inferred: {result.decisions_inferred}")
            if result.errors:
                print(f"  Errors: {result.errors}")
            print()
            continue

        # Default: treat as query
        result = await agent.query(QueryRequest(query=user_input))
        print(f"\n🤖 Agent: {result.answer}")
        print(f"\n💡 Confidence: {result.confidence:.0%}")
        if result.suggestions:
            print("📌 Suggestions:")
            for s in result.suggestions:
                print(f"  - {s}")
        print()


async def run_demo(agent: CodeVaultAgent):
    """Run demo queries."""
    print("\n🎬 Running demo queries...")
    print("-" * 50)

    demo_queries = [
        "How do we handle authentication?",
        "What database patterns do we use?",
        "Rate limiting implementation",
    ]

    for query in demo_queries:
        print(f"\n❓ Query: {query}")
        result = await agent.query(QueryRequest(query=query))
        print(f"🤖 Answer: {result.answer[:200]}...")
        print(f"   Confidence: {result.confidence:.0%}")
        print()


def main():
    """Main entry point."""
    asyncio.run(interactive_mode())


if __name__ == "__main__":
    main()
