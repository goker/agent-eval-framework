"""
Agent Evaluator

Core evaluation engine that assesses agent prompts across multiple dimensions.
"""

import hashlib
import json
from typing import Dict, List, Optional, Any, Callable
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum

from .dimensions import EvalDimension, DimensionScore, EvalResult


class LLMProvider(Enum):
    """Supported LLM providers for evaluation."""
    ANTHROPIC = "anthropic"
    OPENAI = "openai"
    OLLAMA = "ollama"


@dataclass
class TestCase:
    """A single test case for agent evaluation."""

    input: str
    expected_traits: List[str] = field(default_factory=list)
    expected_format: Optional[str] = None
    negative_traits: List[str] = field(default_factory=list)
    context: Dict[str, Any] = field(default_factory=dict)
    weight: float = 1.0

    def to_dict(self) -> Dict:
        return {
            "input": self.input,
            "expected_traits": self.expected_traits,
            "expected_format": self.expected_format,
            "negative_traits": self.negative_traits,
            "context": self.context,
            "weight": self.weight,
        }


@dataclass
class EvalConfig:
    """Configuration for the evaluator."""

    llm_provider: LLMProvider = LLMProvider.ANTHROPIC
    llm_model: str = "claude-sonnet-4-20250514"
    temperature: float = 0.3
    max_tokens: int = 2000

    # Dimension weights (default all equal)
    dimension_weights: Dict[str, float] = field(default_factory=lambda: {
        "clarity": 1.0,
        "completeness": 1.0,
        "reasoning": 1.0,
        "actionability": 1.0,
        "alignment": 1.0,
    })

    # Thresholds
    min_score_threshold: float = 7.0
    min_improvement_threshold: float = 0.5

    # Behavior
    verbose: bool = False
    save_results: bool = True
    results_path: str = "./eval_results"


class AgentEvaluator:
    """
    Evaluates agent prompts across 5 dimensions.

    Usage:
        evaluator = AgentEvaluator()
        result = evaluator.evaluate(
            prompt="Your agent prompt here",
            test_cases=[TestCase(input="test input", expected_traits=["trait1"])]
        )
        print(result.overall_score)
    """

    def __init__(self, config: Optional[EvalConfig] = None):
        self.config = config or EvalConfig()
        self._llm = None

    def _get_llm(self):
        """Lazy-load the LLM client."""
        if self._llm is not None:
            return self._llm

        if self.config.llm_provider == LLMProvider.ANTHROPIC:
            from anthropic import Anthropic
            self._llm = Anthropic()
        elif self.config.llm_provider == LLMProvider.OPENAI:
            from openai import OpenAI
            self._llm = OpenAI()
        else:
            raise ValueError(f"Unsupported provider: {self.config.llm_provider}")

        return self._llm

    def _hash_prompt(self, prompt: str) -> str:
        """Generate a hash for the prompt (for tracking)."""
        return hashlib.sha256(prompt.encode()).hexdigest()[:12]

    def _call_llm(self, system: str, user: str) -> str:
        """Make an LLM call for evaluation."""
        llm = self._get_llm()

        if self.config.llm_provider == LLMProvider.ANTHROPIC:
            response = llm.messages.create(
                model=self.config.llm_model,
                max_tokens=self.config.max_tokens,
                temperature=self.config.temperature,
                system=system,
                messages=[{"role": "user", "content": user}]
            )
            return response.content[0].text
        elif self.config.llm_provider == LLMProvider.OPENAI:
            response = llm.chat.completions.create(
                model=self.config.llm_model,
                max_tokens=self.config.max_tokens,
                temperature=self.config.temperature,
                messages=[
                    {"role": "system", "content": system},
                    {"role": "user", "content": user}
                ]
            )
            return response.choices[0].message.content
        else:
            raise ValueError(f"Unsupported provider: {self.config.llm_provider}")

    def _evaluate_dimension(
        self,
        prompt: str,
        dimension: EvalDimension,
        test_outputs: List[Dict[str, str]]
    ) -> DimensionScore:
        """Evaluate a prompt on a single dimension."""

        system_prompt = f"""You are an expert evaluator of AI agent prompts.
Your task is to evaluate a prompt on the dimension of {dimension.value.upper()}.

{dimension.description}

Evaluation criteria:
{chr(10).join(f"- {c}" for c in dimension.evaluation_criteria)}

Respond in JSON format:
{{
    "score": <float 0-10>,
    "evidence": ["<specific evidence from prompt supporting score>", ...],
    "suggestions": ["<specific improvement suggestion>", ...]
}}

Be rigorous. Most prompts score 5-7. Scores above 8 require exceptional quality.
Scores below 4 indicate serious deficiencies."""

        user_prompt = f"""# PROMPT TO EVALUATE
```
{prompt}
```

# SAMPLE OUTPUTS (from test cases)
{json.dumps(test_outputs[:3], indent=2)}

Evaluate this prompt on {dimension.value.upper()}.
Return only valid JSON."""

        try:
            response = self._call_llm(system_prompt, user_prompt)
            # Parse JSON from response
            # Handle potential markdown code blocks
            if "```json" in response:
                response = response.split("```json")[1].split("```")[0]
            elif "```" in response:
                response = response.split("```")[1].split("```")[0]

            data = json.loads(response.strip())
            return DimensionScore(
                dimension=dimension,
                score=float(data.get("score", 5.0)),
                evidence=data.get("evidence", []),
                suggestions=data.get("suggestions", [])
            )
        except Exception as e:
            if self.config.verbose:
                print(f"Error evaluating {dimension.value}: {e}")
            return DimensionScore(
                dimension=dimension,
                score=5.0,
                evidence=[],
                suggestions=[f"Evaluation failed: {str(e)}"]
            )

    def _run_test_case(self, prompt: str, test_case: TestCase) -> Dict[str, Any]:
        """Run a single test case and return results."""

        system_prompt = prompt
        user_prompt = test_case.input
        if test_case.context:
            user_prompt = f"Context: {json.dumps(test_case.context)}\n\nRequest: {test_case.input}"

        try:
            output = self._call_llm(system_prompt, user_prompt)

            # Check for expected traits
            traits_found = []
            traits_missing = []
            for trait in test_case.expected_traits:
                if trait.lower() in output.lower():
                    traits_found.append(trait)
                else:
                    traits_missing.append(trait)

            # Check for negative traits (should NOT be present)
            negative_found = []
            for trait in test_case.negative_traits:
                if trait.lower() in output.lower():
                    negative_found.append(trait)

            passed = (
                len(traits_missing) == 0 and
                len(negative_found) == 0
            )

            return {
                "input": test_case.input,
                "output": output,
                "passed": passed,
                "traits_found": traits_found,
                "traits_missing": traits_missing,
                "negative_found": negative_found,
                "weight": test_case.weight,
            }
        except Exception as e:
            return {
                "input": test_case.input,
                "output": f"ERROR: {str(e)}",
                "passed": False,
                "traits_found": [],
                "traits_missing": test_case.expected_traits,
                "negative_found": [],
                "weight": test_case.weight,
                "error": str(e),
            }

    def evaluate(
        self,
        prompt: str,
        test_cases: List[TestCase],
        agent_name: str = "unnamed_agent"
    ) -> EvalResult:
        """
        Evaluate an agent prompt across all dimensions.

        Args:
            prompt: The agent's system prompt
            test_cases: List of test cases to run
            agent_name: Name for tracking purposes

        Returns:
            EvalResult with scores for all dimensions
        """

        # Run test cases first to get sample outputs
        test_results = []
        for tc in test_cases:
            result = self._run_test_case(prompt, tc)
            test_results.append(result)

        # Calculate test pass/fail
        passed = sum(1 for r in test_results if r["passed"])

        # Evaluate each dimension
        dimension_scores = {}
        for dim in EvalDimension:
            score = self._evaluate_dimension(prompt, dim, test_results)
            dimension_scores[dim] = score

        return EvalResult(
            agent_name=agent_name,
            prompt_hash=self._hash_prompt(prompt),
            dimension_scores=dimension_scores,
            test_cases_run=len(test_cases),
            test_cases_passed=passed,
            metadata={
                "dimension_weights": self.config.dimension_weights,
                "test_results": test_results,
            }
        )

    def quick_score(self, output: str, expected_traits: List[str] = None) -> float:
        """
        Quick scoring of a single output without full evaluation.

        Useful for real-time quality checks in pipelines.
        """
        if expected_traits is None:
            expected_traits = []

        system_prompt = """Score this AI output from 0-10 based on:
- Clarity and coherence
- Completeness of answer
- Actionability
- Professional quality

Respond with ONLY a number between 0 and 10."""

        user_prompt = f"""Output to score:
{output}

{"Expected to contain: " + ", ".join(expected_traits) if expected_traits else ""}

Score (0-10):"""

        try:
            response = self._call_llm(system_prompt, user_prompt)
            # Extract number from response
            import re
            numbers = re.findall(r'\d+\.?\d*', response)
            if numbers:
                score = float(numbers[0])
                return min(10.0, max(0.0, score))
            return 5.0
        except Exception:
            return 5.0

    def compare(
        self,
        prompt_a: str,
        prompt_b: str,
        test_cases: List[TestCase],
        agent_name: str = "comparison"
    ) -> Dict[str, Any]:
        """
        Compare two prompts and determine which is better.

        Returns comparison results with winner and score deltas.
        """
        result_a = self.evaluate(prompt_a, test_cases, f"{agent_name}_A")
        result_b = self.evaluate(prompt_b, test_cases, f"{agent_name}_B")

        delta = result_b.overall_score - result_a.overall_score

        dimension_deltas = {}
        for dim in EvalDimension:
            if dim in result_a.dimension_scores and dim in result_b.dimension_scores:
                dimension_deltas[dim.value] = (
                    result_b.dimension_scores[dim].score -
                    result_a.dimension_scores[dim].score
                )

        return {
            "winner": "B" if delta > 0 else "A" if delta < 0 else "tie",
            "score_delta": delta,
            "result_a": result_a,
            "result_b": result_b,
            "dimension_deltas": dimension_deltas,
            "significant_improvement": abs(delta) >= self.config.min_improvement_threshold,
        }
