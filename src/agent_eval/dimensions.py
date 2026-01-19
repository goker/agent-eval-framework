"""
Evaluation Dimensions for Agent Assessment

Defines the 5-dimension model used to evaluate agent prompts and outputs.
"""

from enum import Enum
from typing import Dict, List, Optional
from dataclasses import dataclass, field
from datetime import datetime


class EvalDimension(Enum):
    """
    The 5 dimensions used to evaluate agent performance.

    Each dimension measures a different aspect of agent quality:
    - CLARITY: Is the agent's purpose crystal clear?
    - COMPLETENESS: Does it handle edge cases?
    - REASONING: Does it show its work?
    - ACTIONABILITY: Are outputs immediately usable?
    - ALIGNMENT: Does it serve the user's true goals?
    """

    CLARITY = "clarity"
    COMPLETENESS = "completeness"
    REASONING = "reasoning"
    ACTIONABILITY = "actionability"
    ALIGNMENT = "alignment"

    @property
    def description(self) -> str:
        """Human-readable description of what this dimension measures."""
        descriptions = {
            EvalDimension.CLARITY: "Is the agent's purpose crystal clear? Are instructions unambiguous?",
            EvalDimension.COMPLETENESS: "Does it handle edge cases? Are there gaps in coverage?",
            EvalDimension.REASONING: "Does it encourage showing work? Chain-of-thought?",
            EvalDimension.ACTIONABILITY: "Will outputs be immediately usable by the user?",
            EvalDimension.ALIGNMENT: "Does it serve the user's true goals, not just the stated task?",
        }
        return descriptions[self]

    @property
    def evaluation_criteria(self) -> List[str]:
        """Specific criteria used to score this dimension."""
        criteria = {
            EvalDimension.CLARITY: [
                "Role is explicitly defined",
                "Instructions are unambiguous",
                "Output format is specified",
                "Scope boundaries are clear",
                "No conflicting directives",
            ],
            EvalDimension.COMPLETENESS: [
                "Common edge cases addressed",
                "Error handling specified",
                "Fallback behaviors defined",
                "Input validation covered",
                "Graceful degradation supported",
            ],
            EvalDimension.REASONING: [
                "Step-by-step thinking encouraged",
                "Reasoning framework provided",
                "Self-explanation expected",
                "Decision criteria clear",
                "Uncertainty acknowledgment",
            ],
            EvalDimension.ACTIONABILITY: [
                "Outputs are concrete",
                "Next steps are clear",
                "Format is copy-pasteable",
                "No ambiguous recommendations",
                "Structured for consumption",
            ],
            EvalDimension.ALIGNMENT: [
                "User goals understood",
                "Task vs intent distinction",
                "Value-aligned behavior",
                "Helpful refusal when needed",
                "Context awareness",
            ],
        }
        return criteria[self]


@dataclass
class DimensionScore:
    """Score for a single evaluation dimension."""

    dimension: EvalDimension
    score: float  # 0-10 scale
    evidence: List[str] = field(default_factory=list)
    suggestions: List[str] = field(default_factory=list)

    def __post_init__(self):
        if not 0 <= self.score <= 10:
            raise ValueError(f"Score must be between 0 and 10, got {self.score}")

    @property
    def grade(self) -> str:
        """Letter grade based on score."""
        if self.score >= 9:
            return "A"
        elif self.score >= 8:
            return "B"
        elif self.score >= 7:
            return "C"
        elif self.score >= 6:
            return "D"
        else:
            return "F"

    @property
    def needs_improvement(self) -> bool:
        """Whether this dimension needs attention."""
        return self.score < 7.0


@dataclass
class EvalResult:
    """Complete evaluation result for an agent."""

    agent_name: str
    prompt_hash: str
    dimension_scores: Dict[EvalDimension, DimensionScore]
    test_cases_run: int
    test_cases_passed: int
    timestamp: datetime = field(default_factory=datetime.now)
    metadata: Dict = field(default_factory=dict)

    @property
    def overall_score(self) -> float:
        """Weighted average of all dimension scores."""
        if not self.dimension_scores:
            return 0.0

        weights = self.metadata.get("dimension_weights", {})
        total_weight = 0.0
        weighted_sum = 0.0

        for dim, score in self.dimension_scores.items():
            weight = weights.get(dim.value, 1.0)
            weighted_sum += score.score * weight
            total_weight += weight

        return weighted_sum / total_weight if total_weight > 0 else 0.0

    @property
    def strongest_dimension(self) -> Optional[EvalDimension]:
        """Dimension with highest score."""
        if not self.dimension_scores:
            return None
        return max(self.dimension_scores.items(), key=lambda x: x[1].score)[0]

    @property
    def weakest_dimension(self) -> Optional[EvalDimension]:
        """Dimension with lowest score."""
        if not self.dimension_scores:
            return None
        return min(self.dimension_scores.items(), key=lambda x: x[1].score)[0]

    @property
    def dimensions_needing_work(self) -> List[EvalDimension]:
        """Dimensions that need improvement (score < 7)."""
        return [
            dim for dim, score in self.dimension_scores.items()
            if score.needs_improvement
        ]

    @property
    def pass_rate(self) -> float:
        """Percentage of test cases that passed."""
        if self.test_cases_run == 0:
            return 0.0
        return (self.test_cases_passed / self.test_cases_run) * 100

    def to_report(self) -> str:
        """Generate a human-readable report."""
        lines = [
            f"# Evaluation Report: {self.agent_name}",
            f"**Date:** {self.timestamp.strftime('%Y-%m-%d %H:%M')}",
            f"**Overall Score:** {self.overall_score:.1f}/10",
            f"**Test Pass Rate:** {self.pass_rate:.0f}% ({self.test_cases_passed}/{self.test_cases_run})",
            "",
            "## Dimension Scores",
            "",
        ]

        for dim in EvalDimension:
            if dim in self.dimension_scores:
                score = self.dimension_scores[dim]
                emoji = "" if score.score >= 7 else ""
                lines.append(f"- {emoji} **{dim.value.title()}**: {score.score:.1f}/10 ({score.grade})")

        lines.extend(["", "## Strengths"])
        if self.strongest_dimension:
            score = self.dimension_scores[self.strongest_dimension]
            lines.append(f"- **{self.strongest_dimension.value.title()}** ({score.score:.1f}/10)")
            for evidence in score.evidence[:3]:
                lines.append(f"  - {evidence}")

        lines.extend(["", "## Areas for Improvement"])
        for dim in self.dimensions_needing_work:
            score = self.dimension_scores[dim]
            lines.append(f"- **{dim.value.title()}** ({score.score:.1f}/10)")
            for suggestion in score.suggestions[:2]:
                lines.append(f"  - {suggestion}")

        return "\n".join(lines)
