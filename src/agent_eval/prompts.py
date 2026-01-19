"""
Prompt Optimization Utilities

Tools for improving and templating agent prompts.
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from enum import Enum


class PromptSection(Enum):
    """Standard sections for well-structured prompts."""
    ROLE = "role"
    CAPABILITIES = "capabilities"
    TASK = "task"
    OUTPUT_FORMAT = "output_format"
    EXAMPLES = "examples"
    EDGE_CASES = "edge_cases"
    SELF_CHECK = "self_check"
    RULES = "rules"


@dataclass
class PromptTemplate:
    """
    A structured template for building agent prompts.

    Ensures prompts have all the elements needed for high evaluation scores.
    """

    role: str
    task: str
    output_format: str
    capabilities: List[str] = field(default_factory=list)
    examples: List[Dict[str, str]] = field(default_factory=list)
    edge_cases: List[str] = field(default_factory=list)
    self_check: List[str] = field(default_factory=list)
    rules: List[str] = field(default_factory=list)
    custom_sections: Dict[str, str] = field(default_factory=dict)

    def render(self) -> str:
        """Render the template into a complete prompt."""
        sections = []

        # ROLE
        sections.append(f"# ROLE\n{self.role}")

        # CAPABILITIES
        if self.capabilities:
            caps = "\n".join(f"- {c}" for c in self.capabilities)
            sections.append(f"# CAPABILITIES\n{caps}")

        # TASK
        sections.append(f"# TASK\n{self.task}")

        # OUTPUT FORMAT
        sections.append(f"# OUTPUT FORMAT\n{self.output_format}")

        # EXAMPLES
        if self.examples:
            examples_text = []
            for i, ex in enumerate(self.examples, 1):
                examples_text.append(f"## Example {i}")
                examples_text.append(f"**Input:** {ex.get('input', '')}")
                examples_text.append(f"**Output:** {ex.get('output', '')}")
            sections.append("# EXAMPLES\n" + "\n\n".join(examples_text))

        # EDGE CASES
        if self.edge_cases:
            cases = "\n".join(f"- {c}" for c in self.edge_cases)
            sections.append(f"# EDGE CASES\n{cases}")

        # RULES
        if self.rules:
            rules_text = "\n".join(f"{i}. {r}" for i, r in enumerate(self.rules, 1))
            sections.append(f"# RULES\n{rules_text}")

        # SELF-CHECK
        if self.self_check:
            checks = "\n".join(f"- [ ] {c}" for c in self.self_check)
            sections.append(f"# SELF-CHECK\nBefore responding, verify:\n{checks}")

        # Custom sections
        for name, content in self.custom_sections.items():
            sections.append(f"# {name.upper()}\n{content}")

        return "\n\n".join(sections)

    @classmethod
    def from_prompt(cls, prompt: str) -> "PromptTemplate":
        """
        Parse an existing prompt into a template structure.

        Best-effort parsing - may not capture all nuances.
        """
        # Simple section detection
        role = ""
        task = ""
        output_format = ""
        capabilities = []
        rules = []

        lines = prompt.split("\n")
        current_section = None

        for line in lines:
            line_lower = line.lower().strip()

            # Detect section headers
            if line_lower.startswith("# role") or line_lower.startswith("## role"):
                current_section = "role"
                continue
            elif line_lower.startswith("# task") or line_lower.startswith("## task"):
                current_section = "task"
                continue
            elif "output" in line_lower and ("format" in line_lower or "template" in line_lower):
                current_section = "output_format"
                continue
            elif line_lower.startswith("# capabilities") or line_lower.startswith("## capabilities"):
                current_section = "capabilities"
                continue
            elif line_lower.startswith("# rules") or line_lower.startswith("## rules"):
                current_section = "rules"
                continue

            # Collect content
            if current_section == "role":
                role += line + "\n"
            elif current_section == "task":
                task += line + "\n"
            elif current_section == "output_format":
                output_format += line + "\n"
            elif current_section == "capabilities" and line.strip().startswith("-"):
                capabilities.append(line.strip()[1:].strip())
            elif current_section == "rules" and line.strip():
                rules.append(line.strip().lstrip("0123456789.-) "))

        return cls(
            role=role.strip() or "You are a helpful AI assistant.",
            task=task.strip() or prompt[:500],
            output_format=output_format.strip() or "Provide a clear, structured response.",
            capabilities=capabilities,
            rules=rules,
        )


class PromptOptimizer:
    """
    Optimizes prompts based on best practices and evaluation feedback.
    """

    # Best practices that consistently improve scores
    BEST_PRACTICES = [
        ("Add explicit role definition", lambda p: "# ROLE" not in p.upper()),
        ("Add output format template", lambda p: "OUTPUT FORMAT" not in p.upper()),
        ("Add reasoning framework", lambda p: "step" not in p.lower() and "first" not in p.lower()),
        ("Add self-check criteria", lambda p: "self-check" not in p.lower() and "verify" not in p.lower()),
        ("Add edge case handling", lambda p: "edge case" not in p.lower() and "error" not in p.lower()),
    ]

    def __init__(self):
        self.optimizations_applied: List[str] = []

    def analyze(self, prompt: str) -> Dict[str, Any]:
        """Analyze a prompt for missing best practices."""
        missing = []
        present = []

        for name, check_fn in self.BEST_PRACTICES:
            if check_fn(prompt):
                missing.append(name)
            else:
                present.append(name)

        return {
            "missing_practices": missing,
            "present_practices": present,
            "completeness_score": len(present) / len(self.BEST_PRACTICES) * 10,
            "recommendations": missing[:3],  # Top 3 recommendations
        }

    def add_role_section(self, prompt: str, role: str) -> str:
        """Add or improve the role section."""
        if "# ROLE" in prompt.upper():
            return prompt

        return f"# ROLE\n{role}\n\n{prompt}"

    def add_output_format(self, prompt: str, format_template: str) -> str:
        """Add an output format section."""
        if "OUTPUT FORMAT" in prompt.upper():
            return prompt

        return f"{prompt}\n\n# OUTPUT FORMAT\n{format_template}"

    def add_self_check(self, prompt: str, checks: List[str]) -> str:
        """Add self-check criteria."""
        if "SELF-CHECK" in prompt.upper():
            return prompt

        checks_text = "\n".join(f"- [ ] {c}" for c in checks)
        return f"{prompt}\n\n# SELF-CHECK\nBefore responding, verify:\n{checks_text}"

    def add_examples(self, prompt: str, examples: List[Dict[str, str]]) -> str:
        """Add examples section."""
        if "# EXAMPLES" in prompt.upper():
            return prompt

        examples_text = []
        for i, ex in enumerate(examples, 1):
            examples_text.append(f"## Example {i}")
            examples_text.append(f"**Input:** {ex.get('input', '')}")
            examples_text.append(f"**Output:** {ex.get('output', '')}")

        return f"{prompt}\n\n# EXAMPLES\n" + "\n\n".join(examples_text)

    def optimize(
        self,
        prompt: str,
        role: Optional[str] = None,
        output_format: Optional[str] = None,
        self_checks: Optional[List[str]] = None,
        examples: Optional[List[Dict[str, str]]] = None
    ) -> str:
        """
        Apply multiple optimizations to a prompt.

        Returns the optimized prompt.
        """
        result = prompt
        self.optimizations_applied = []

        if role and "# ROLE" not in prompt.upper():
            result = self.add_role_section(result, role)
            self.optimizations_applied.append("Added role section")

        if output_format and "OUTPUT FORMAT" not in prompt.upper():
            result = self.add_output_format(result, output_format)
            self.optimizations_applied.append("Added output format")

        if self_checks and "SELF-CHECK" not in prompt.upper():
            result = self.add_self_check(result, self_checks)
            self.optimizations_applied.append("Added self-check criteria")

        if examples and "# EXAMPLES" not in prompt.upper():
            result = self.add_examples(result, examples)
            self.optimizations_applied.append("Added examples")

        return result
