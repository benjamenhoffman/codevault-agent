"""Pydantic models for CodeVault Agent."""

from __future__ import annotations

from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field


class KnowledgeType(str, Enum):
    PATTERN = "pattern"
    DECISION = "decision"
    SNIPPET = "snippet"
    REVIEW = "review"
    DOC = "doc"
    RELATIONSHIP = "relationship"


class Severity(str, Enum):
    CRITICAL = "critical"
    HIGH = "high"
    MEDIUM = "medium"
    LOW = "low"
    INFO = "info"


class IngestRequest(BaseModel):
    """Request to ingest code into the knowledge base."""
    source_path: str = Field(..., description="Path to the source file or directory")
    knowledge_type: KnowledgeType = Field(KnowledgeType.SNIPPET, description="Type of knowledge")
    project: str = Field("default", description="Project name for organization")
    tags: list[str] = Field(default_factory=list, description="Tags for categorization")
    auto_detect_patterns: bool = Field(True, description="Auto-detect patterns using Gemini")


class QueryRequest(BaseModel):
    """Request to query the knowledge base."""
    query: str = Field(..., description="Natural language query about the codebase")
    project: str = Field("default", description="Project to search within")
    max_results: int = Field(10, ge=1, le=50, description="Maximum results to return")
    include_code: bool = Field(True, description="Include code snippets in results")
    include_reasoning: bool = Field(True, description="Include Gemini's reasoning")


class Pattern(BaseModel):
    """A code pattern identified in the codebase."""
    id: str = Field(default_factory=lambda: str(id(object())))
    name: str
    description: str
    pattern_type: str  # e.g., "repository", "factory", "middleware"
    code_snippet: Optional[str] = None
    file_path: Optional[str] = None
    line_numbers: Optional[str] = None
    language: str = "python"
    project: str = "default"
    tags: list[str] = Field(default_factory=list)
    created_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())


class Decision(BaseModel):
    """An architectural decision record."""
    id: str = Field(default_factory=lambda: str(id(object())))
    title: str
    context: str = Field(..., description="What is the issue that we're seeing that is motivating this decision")
    decision: str = Field(..., description="What is the change that we're proposing/making")
    alternatives: list[str] = Field(default_factory=list, description="What other alternatives were considered")
    rationale: str = Field("", description="Why we chose this approach")
    consequences: str = Field("", description="What becomes easier or harder because of this change")
    project: str = "default"
    created_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())


class CodeSnippet(BaseModel):
    """A code snippet stored in the knowledge base."""
    id: str = Field(default_factory=lambda: str(id(object())))
    title: str
    description: str
    code: str
    language: str = "python"
    file_path: Optional[str] = None
    tags: list[str] = Field(default_factory=list)
    project: str = "default"
    created_at: str = Field(default_factory=lambda: datetime.utcnow().isoformat())


class QueryResult(BaseModel):
    """Result from a knowledge base query."""
    query: str
    answer: str
    patterns_found: list[Pattern] = Field(default_factory=list)
    snippets_found: list[CodeSnippet] = Field(default_factory=list)
    decisions_found: list[Decision] = Field(default_factory=list)
    reasoning: Optional[str] = None
    confidence: float = Field(0.0, ge=0.0, le=1.0)
    suggestions: list[str] = Field(default_factory=list)


class IngestResult(BaseModel):
    """Result from ingesting code."""
    source_path: str
    patterns_detected: int = 0
    snippets_stored: int = 0
    decisions_inferred: int = 0
    relationships_found: int = 0
    errors: list[str] = Field(default_factory=list)
