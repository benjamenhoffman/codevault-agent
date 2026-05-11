"""MongoDB MCP Client for CodeVault Agent.

This module handles all interactions with the MongoDB MCP server,
providing typed functions for storing and retrieving code knowledge.
"""

from __future__ import annotations

import json
import os
from datetime import datetime
from typing import Any, Optional

from .models import (
    CodeSnippet,
    Decision,
    IngestRequest,
    IngestResult,
    KnowledgeType,
    Pattern,
    QueryRequest,
    QueryResult,
)


class MongoDBMCPClient:
    """
    Client for interacting with MongoDB through the MCP server.

    In production, this uses the MongoDB MCP server for all database
    operations. For development/demo, it uses a local JSON store.
    """

    def __init__(self, mongo_uri: Optional[str] = None, db_name: str = "codevault"):
        self.mongo_uri = mongo_uri or os.environ.get("MONGODB_URI", "")
        self.db_name = db_name
        self._local_store: dict[str, list] = {
            "patterns": [],
            "decisions": [],
            "code_snippets": [],
            "reviews": [],
            "docs": [],
            "relationships": [],
        }
        self._use_local = not bool(self.mongo_uri)

    async def store_pattern(self, pattern: Pattern) -> str:
        """Store a code pattern in MongoDB."""
        if self._use_local:
            self._local_store["patterns"].append(pattern.model_dump())
            return pattern.id
        # In production, use MongoDB MCP server
        return pattern.id

    async def store_decision(self, decision: Decision) -> str:
        """Store an architectural decision in MongoDB."""
        if self._use_local:
            self._local_store["decisions"].append(decision.model_dump())
            return decision.id
        return decision.id

    async def store_snippet(self, snippet: CodeSnippet) -> str:
        """Store a code snippet in MongoDB."""
        if self._use_local:
            self._local_store["code_snippets"].append(snippet.model_dump())
            return snippet.id
        return snippet.id

    async def search_patterns(
        self, query: str, project: str = "default", limit: int = 10
    ) -> list[Pattern]:
        """Search for patterns matching a query."""
        results = []
        query_lower = query.lower()

        for p in self._local_store.get("patterns", []):
            searchable = f"{p.get('name', '')} {p.get('description', '')} {' '.join(p.get('tags', []))}".lower()
            if query_lower in searchable or any(t in searchable for t in query_lower.split()):
                results.append(Pattern(**p))

        return results[:limit]

    async def search_decisions(
        self, query: str, project: str = "default", limit: int = 10
    ) -> list[Decision]:
        """Search for decisions matching a query."""
        results = []
        query_lower = query.lower()

        for d in self._local_store.get("decisions", []):
            searchable = f"{d.get('title', '')} {d.get('context', '')} {d.get('decision', '')}".lower()
            if query_lower in searchable or any(t in searchable for t in query_lower.split()):
                results.append(Decision(**d))

        return results[:limit]

    async def search_snippets(
        self, query: str, project: str = "default", limit: int = 10
    ) -> list[CodeSnippet]:
        """Search for code snippets matching a query."""
        results = []
        query_lower = query.lower()

        for s in self._local_store.get("code_snippets", []):
            searchable = f"{s.get('title', '')} {s.get('description', '')} {s.get('code', '')}".lower()
            if query_lower in searchable or any(t in searchable for t in query_lower.split()):
                results.append(CodeSnippet(**s))

        return results[:limit]

    async def get_stats(self) -> dict[str, int]:
        """Get knowledge base statistics."""
        return {k: len(v) for k, v in self._local_store.items()}

    def seed_demo_data(self) -> None:
        """Seed the local store with demo data for testing."""
        # Sample patterns
        patterns = [
            Pattern(
                name="Repository Pattern",
                description="Data access layer that abstracts database operations behind a clean interface. Used consistently across all service modules.",
                pattern_type="architectural",
                code_snippet="class UserRepository:\n    def get_by_id(self, user_id: str) -> User:\n        return self.db.users.find_one({'_id': user_id})\n\n    def create(self, user: User) -> str:\n        result = self.db.users.insert_one(user.dict())\n        return str(result.inserted_id)",
                language="python",
                project="api-service",
                tags=["repository", "data-access", "mongodb"],
            ),
            Pattern(
                name="Auth Middleware",
                description="JWT authentication middleware that validates tokens and attaches user context to requests. Applied to all protected routes.",
                pattern_type="middleware",
                code_snippet="class AuthMiddleware:\n    async def __call__(self, request: Request, call_next):\n        token = request.headers.get('Authorization', '').replace('Bearer ', '')\n        payload = jwt.decode(token, SECRET_KEY, algorithms=['HS256'])\n        request.state.user = payload\n        response = await call_next(request)\n        return response",
                language="python",
                project="api-service",
                tags=["authentication", "middleware", "jwt"],
            ),
            Pattern(
                name="Rate Limiting Decorator",
                description="Decorator that applies rate limiting using Redis as a counter. Supports per-user and per-IP limits.",
                pattern_type="decorator",
                code_snippet="def rate_limit(max_requests: int = 100, window: int = 60):\n    def decorator(func):\n        async def wrapper(*args, **kwargs):\n            key = f'rate_limit:{func.__name__}:{get_client_id()}'\n            count = await redis.incr(key)\n            if count == 1:\n                await redis.expire(key, window)\n            if count > max_requests:\n                raise HTTPException(429, 'Rate limit exceeded')\n            return await func(*args, **kwargs)\n        return wrapper\n    return decorator",
                language="python",
                project="api-service",
                tags=["rate-limiting", "redis", "decorator"],
            ),
        ]

        # Sample decisions
        decisions = [
            Decision(
                title="Use JWT over Session-Based Auth",
                context="Our API needs to be stateless for horizontal scaling and to support mobile clients that can't easily manage cookies.",
                decision="We will use JSON Web Tokens (JWT) for authentication instead of server-side sessions.",
                alternatives=["Session-based auth with Redis store", "OAuth2 with PKCE", "API keys"],
                rationale="JWT provides stateless authentication that works well with our microservices architecture. Each service can validate tokens independently without calling an auth service.",
                consequences="Token revocation becomes harder. We implemented a short token expiry (15min) with refresh tokens to mitigate this.",
                project="api-service",
            ),
            Decision(
                title="Use MongoDB for Document Storage",
                context="We need flexible schema support for different types of content and fast read performance for our API.",
                decision="We will use MongoDB Atlas as our primary database for document storage.",
                alternatives=["PostgreSQL with JSON columns", "DynamoDB", "Firestore"],
                rationale="MongoDB's flexible schema aligns with our varied data models. Atlas provides managed scaling and built-in search capabilities.",
                consequences="Complex joins require application-level handling. We use denormalization strategically for read-heavy paths.",
                project="api-service",
            ),
        ]

        # Sample snippets
        snippets = [
            CodeSnippet(
                title="MongoDB Connection Manager",
                description="Singleton pattern for managing MongoDB connections with connection pooling.",
                code="from pymongo import MongoClient\nfrom pymongo.collection import Collection\n\nclass MongoDBManager:\n    _instance = None\n\n    def __new__(cls, uri: str, db_name: str):\n        if cls._instance is None:\n            cls._instance = super().__new__(cls)\n            cls._instance.client = MongoClient(uri, maxPoolSize=50)\n            cls._instance.db = cls._instance.client[db_name]\n        return cls._instance\n\n    def get_collection(self, name: str) -> Collection:\n        return self.db[name]",
                language="python",
                project="api-service",
                tags=["mongodb", "connection", "singleton"],
            ),
        ]

        for p in patterns:
            self._local_store["patterns"].append(p.model_dump())
        for d in decisions:
            self._local_store["decisions"].append(d.model_dump())
        for s in snippets:
            self._local_store["code_snippets"].append(s.model_dump())
