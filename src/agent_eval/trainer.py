"""
Agent Trainer

Meta-cognitive system for continuous agent improvement.
Implements the 6-step training loop: Analyze → Evaluate → Diagnose → Prescribe → Validate → Track
"""

import json
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, field
from datetime import datetime
from pathlib import Path

from .dimensions import EvalDimension, EvalResult
from .evaluator import AgentEvaluator, EvalConfig, TestCase


@dataclass
class TrainingReport:
    """Report from a training session."""

    agent_name: str
    original_score: float
    improved_score: float
    improvement_delta: float
    original_prompt: str
    improved_prompt: Optional[str]
    changes_made: List[str]
    validation_passed: bool
    recommendation: str  # APPLY, REVIEW, REJECT
    dimension_improvements: Dict[str, float]
    timestamp: datetime = field(default_factory=datetime.now)

    @property
    def net_positive(self) -> bool:
        """Whether the improvement is net positive."""
        return self.improvement_delta > 0

    def to_markdown(self) -> str:
        """Generate markdown report."""
        lines = [
            f"# Training Report: {self.agent_name}",
            f"**Date:** {self.timestamp.strftime('%Y-%m-%d %H:%M')}",
            "",
            "## Analysis Summary",
            f"- Original Score: {self.original_score:.1f}/10",
            f"- Improved Score: {self.improved_score:.1f}/10",
            f"- Net Improvement: {'+' if self.improvement_delta > 0 else ''}{self.improvement_delta:.2f}",
            "",
            "## Changes Made",
        ]

        for change in self.changes_made:
            lines.append(f"- {change}")

        lines.extend([
            "",
            "## Dimension Improvements",
        ])

        for dim, delta in self.dimension_improvements.items():
            emoji = "" if delta > 0 else "" if delta < 0 else ""
            lines.append(f"- {emoji} {dim}: {'+' if delta > 0 else ''}{delta:.2f}")

        lines.extend([
            "",
            f"## Recommendation: **{self.recommendation}**",
            "",
            f"Validation {'Passed' if self.validation_passed else 'Failed'}",
        ])

        return "\n".join(lines)


class AgentTrainer:
    """
    Trains and improves agent prompts through systematic evaluation and optimization.

    The training loop:
    1. ANALYZE - Read prompt, identify structure and assumptions
    2. EVALUATE - Score across 5 dimensions with test cases
    3. DIAGNOSE - Find patterns and root causes of weaknesses
    4. PRESCRIBE - Generate targeted improvements
    5. VALIDATE - Test improved vs original
    6. TRACK - Save results for trend analysis
    """

    def __init__(
        self,
        evaluator: Optional[AgentEvaluator] = None,
        config: Optional[EvalConfig] = None
    ):
        self.evaluator = evaluator or AgentEvaluator(config)
        self.config = config or EvalConfig()
        self.training_history: List[TrainingReport] = []

    def _analyze_prompt(self, prompt: str) -> Dict[str, Any]:
        """
        Step 1: ANALYZE - Deeply analyze the prompt structure.
        """
        analysis_prompt = """Analyze this AI agent prompt and identify:

1. STRUCTURE
- Role definition (clear/vague/missing)
- Output format (specified/implied/missing)
- Reasoning framework (present/absent)

2. ASSUMPTIONS
- What does this prompt assume about the user?
- What does it assume about the task context?

3. POTENTIAL FAILURE MODES
- What inputs would break this prompt?
- What edge cases aren't handled?

4. BEST PRACTICES CHECK
- [ ] Has clear role
- [ ] Has output format
- [ ] Has examples
- [ ] Handles edge cases
- [ ] Has self-evaluation criteria

Respond in JSON:
{
    "structure": {"role": "...", "output_format": "...", "reasoning": "..."},
    "assumptions": ["..."],
    "failure_modes": ["..."],
    "best_practices": {"clear_role": true/false, ...},
    "overall_quality": "poor/fair/good/excellent"
}"""

        try:
            response = self.evaluator._call_llm(
                analysis_prompt,
                f"PROMPT TO ANALYZE:\n```\n{prompt}\n```"
            )

            if "```json" in response:
                response = response.split("```json")[1].split("```")[0]
            elif "```" in response:
                response = response.split("```")[1].split("```")[0]

            return json.loads(response.strip())
        except Exception as e:
            return {"error": str(e), "overall_quality": "unknown"}

    def _diagnose_weaknesses(
        self,
        eval_result: EvalResult,
        analysis: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Step 3: DIAGNOSE - Find patterns and root causes.
        """
        weak_dimensions = eval_result.dimensions_needing_work
        strongest = eval_result.strongest_dimension
        weakest = eval_result.weakest_dimension

        diagnosis = {
            "weak_dimensions": [d.value for d in weak_dimensions],
            "strongest": strongest.value if strongest else None,
            "weakest": weakest.value if weakest else None,
            "root_causes": [],
            "priority_fixes": [],
        }

        # Analyze root causes based on dimension scores
        if EvalDimension.CLARITY in weak_dimensions:
            diagnosis["root_causes"].append("Role and purpose not clearly defined")
            diagnosis["priority_fixes"].append("Add explicit ROLE section at start")

        if EvalDimension.COMPLETENESS in weak_dimensions:
            diagnosis["root_causes"].append("Edge cases and error handling missing")
            diagnosis["priority_fixes"].append("Add EDGE CASES section with common failure modes")

        if EvalDimension.REASONING in weak_dimensions:
            diagnosis["root_causes"].append("No chain-of-thought or reasoning framework")
            diagnosis["priority_fixes"].append("Add step-by-step reasoning template")

        if EvalDimension.ACTIONABILITY in weak_dimensions:
            diagnosis["root_causes"].append("Output format vague or missing")
            diagnosis["priority_fixes"].append("Add structured OUTPUT FORMAT with template")

        if EvalDimension.ALIGNMENT in weak_dimensions:
            diagnosis["root_causes"].append("User goals not connected to task")
            diagnosis["priority_fixes"].append("Add section connecting outputs to user's actual needs")

        return diagnosis

    def _generate_improved_prompt(
        self,
        original_prompt: str,
        eval_result: EvalResult,
        diagnosis: Dict[str, Any]
    ) -> Tuple[str, List[str]]:
        """
        Step 4: PRESCRIBE - Generate an improved prompt.
        """
        improvement_prompt = f"""You are an expert prompt engineer. Improve this agent prompt based on the diagnosis.

ORIGINAL PROMPT:
```
{original_prompt}
```

EVALUATION RESULTS:
- Overall Score: {eval_result.overall_score:.1f}/10
- Weakest Dimension: {diagnosis.get('weakest', 'unknown')}
- Root Causes: {json.dumps(diagnosis.get('root_causes', []))}
- Priority Fixes: {json.dumps(diagnosis.get('priority_fixes', []))}

IMPROVEMENT REQUIREMENTS:
1. Preserve what's working well (strongest: {diagnosis.get('strongest', 'unknown')})
2. Address each priority fix
3. Add missing elements:
   - Clear ROLE section if missing
   - Structured OUTPUT FORMAT if missing
   - REASONING framework if missing
   - EDGE CASES section if missing
   - SELF-CHECK criteria if missing
4. Keep the core intent and voice

Return the improved prompt followed by a list of changes made.

Format:
```improved_prompt
[THE IMPROVED PROMPT]
```

CHANGES MADE:
- [change 1]
- [change 2]
..."""

        try:
            response = self.evaluator._call_llm(
                "You are a world-class prompt engineer focused on making prompts more effective.",
                improvement_prompt
            )

            # Extract improved prompt
            if "```improved_prompt" in response:
                improved = response.split("```improved_prompt")[1].split("```")[0].strip()
            elif "```" in response:
                parts = response.split("```")
                if len(parts) >= 2:
                    improved = parts[1].strip()
                else:
                    improved = original_prompt
            else:
                improved = original_prompt

            # Extract changes
            changes = []
            if "CHANGES MADE:" in response:
                changes_section = response.split("CHANGES MADE:")[1]
                for line in changes_section.split("\n"):
                    line = line.strip()
                    if line.startswith("-"):
                        changes.append(line[1:].strip())

            return improved, changes
        except Exception as e:
            return original_prompt, [f"Improvement failed: {str(e)}"]

    def train(
        self,
        agent_name: str,
        current_prompt: str,
        test_cases: List[TestCase],
        apply_if_improved: bool = False,
        min_improvement: float = 0.5
    ) -> Tuple[Optional[str], TrainingReport]:
        """
        Run the full training loop on an agent.

        Args:
            agent_name: Name of the agent being trained
            current_prompt: The current prompt to improve
            test_cases: Test cases for evaluation
            apply_if_improved: Auto-apply if validation passes
            min_improvement: Minimum improvement threshold

        Returns:
            Tuple of (improved_prompt or None, TrainingReport)
        """

        # Step 1: ANALYZE
        analysis = self._analyze_prompt(current_prompt)

        # Step 2: EVALUATE
        original_result = self.evaluator.evaluate(
            current_prompt,
            test_cases,
            agent_name
        )

        # Step 3: DIAGNOSE
        diagnosis = self._diagnose_weaknesses(original_result, analysis)

        # Step 4: PRESCRIBE
        improved_prompt, changes = self._generate_improved_prompt(
            current_prompt,
            original_result,
            diagnosis
        )

        # Step 5: VALIDATE
        improved_result = self.evaluator.evaluate(
            improved_prompt,
            test_cases,
            f"{agent_name}_improved"
        )

        improvement_delta = improved_result.overall_score - original_result.overall_score

        # Calculate dimension improvements
        dimension_improvements = {}
        for dim in EvalDimension:
            if dim in original_result.dimension_scores and dim in improved_result.dimension_scores:
                dimension_improvements[dim.value] = (
                    improved_result.dimension_scores[dim].score -
                    original_result.dimension_scores[dim].score
                )

        # Determine recommendation
        validation_passed = improvement_delta >= min_improvement
        if validation_passed and improvement_delta >= 1.0:
            recommendation = "APPLY"
        elif validation_passed:
            recommendation = "REVIEW"
        else:
            recommendation = "REJECT"

        # Step 6: TRACK
        report = TrainingReport(
            agent_name=agent_name,
            original_score=original_result.overall_score,
            improved_score=improved_result.overall_score,
            improvement_delta=improvement_delta,
            original_prompt=current_prompt,
            improved_prompt=improved_prompt if validation_passed else None,
            changes_made=changes,
            validation_passed=validation_passed,
            recommendation=recommendation,
            dimension_improvements=dimension_improvements,
        )

        self.training_history.append(report)

        # Return improved prompt if validation passed and auto-apply is on
        if apply_if_improved and validation_passed:
            return improved_prompt, report
        else:
            return None, report


def train_all(
    agents: Dict[str, str],
    shared_test_suite: Optional[List[TestCase]] = None,
    agent_test_suites: Optional[Dict[str, List[TestCase]]] = None,
    config: Optional[EvalConfig] = None
) -> Dict[str, TrainingReport]:
    """
    Train multiple agents in batch.

    Args:
        agents: Dict mapping agent names to their prompts
        shared_test_suite: Test cases to run on all agents
        agent_test_suites: Dict mapping agent names to specific test cases
        config: Evaluation configuration

    Returns:
        Dict mapping agent names to their training reports
    """
    trainer = AgentTrainer(config=config)
    results = {}

    for agent_name, prompt in agents.items():
        # Get test cases for this agent
        test_cases = []
        if shared_test_suite:
            test_cases.extend(shared_test_suite)
        if agent_test_suites and agent_name in agent_test_suites:
            test_cases.extend(agent_test_suites[agent_name])

        # Skip if no test cases
        if not test_cases:
            test_cases = [TestCase(input="Test query", expected_traits=["response"])]

        _, report = trainer.train(agent_name, prompt, test_cases)
        results[agent_name] = report

    return results


def quick_train(prompt: str, test_input: str = "Test query") -> Tuple[str, float]:
    """
    Quick single-shot training for a prompt.

    Returns:
        Tuple of (improved_prompt, improvement_delta)
    """
    trainer = AgentTrainer()
    test_cases = [TestCase(input=test_input, expected_traits=["response"])]

    improved, report = trainer.train(
        "quick_train",
        prompt,
        test_cases,
        apply_if_improved=True
    )

    return improved or prompt, report.improvement_delta
