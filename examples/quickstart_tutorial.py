#!/usr/bin/env python3
"""
🚀 Agent Eval Framework - Interactive Quickstart Tutorial

This tutorial walks you through the core concepts in 5 minutes.
Run it to see how the framework works, then adapt for your own agents.

Run: python examples/quickstart_tutorial.py
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from agent_eval import (
    TestCase,
    PromptTemplate,
    PromptOptimizer,
    EvalDimension
)


def print_header(title):
    """Print a section header."""
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60 + "\n")


def print_section(title):
    """Print a subsection."""
    print(f"\n{'─' * 50}")
    print(f"  {title}")
    print(f"{'─' * 50}\n")


def run_tutorial():
    """Run the quickstart tutorial."""

    print("""
    ╔═══════════════════════════════════════════════════════════╗
    ║                                                           ║
    ║   🎓 AGENT EVAL FRAMEWORK - QUICKSTART TUTORIAL          ║
    ║                                                           ║
    ║   Learn to evaluate and improve AI agents in 5 minutes   ║
    ║                                                           ║
    ╚═══════════════════════════════════════════════════════════╝
    """)

    # =========================================================
    # LESSON 1: The Problem
    # =========================================================
    print_header("LESSON 1: Why Agent Evaluation Matters")

    print("""
    Most AI agents work great in demos but fail in production.
    Why? Because we build them with vibes, not metrics.

    ❌ Typical approach:
       1. Write a prompt
       2. Test it once or twice
       3. Ship it
       4. Wonder why users complain

    ✅ Better approach:
       1. Define what "good" looks like (test cases)
       2. Measure your prompt against criteria
       3. Systematically improve
       4. Validate before shipping
    """)

    # =========================================================
    # LESSON 2: The 5 Dimensions
    # =========================================================
    print_header("LESSON 2: The 5 Evaluation Dimensions")

    print("    We evaluate every agent on 5 dimensions:\n")

    for dim in EvalDimension:
        print(f"    📊 {dim.value.upper()}")
        print(f"       {dim.description}\n")

    print("""
    Each dimension is scored 0-10. Most prompts score 5-7.
    Scores above 8 require exceptional quality.
    """)

    # =========================================================
    # LESSON 3: Test Cases
    # =========================================================
    print_header("LESSON 3: Writing Test Cases")

    print("    Test cases define what good output looks like:\n")

    example_test = TestCase(
        input="How do I reset my password?",
        expected_traits=["step-by-step", "link", "security"],
        negative_traits=["contact support", "can't help"],
        context={"user_tier": "premium"}
    )

    print("""
    ```python
    test = TestCase(
        input="How do I reset my password?",

        # What the response SHOULD contain:
        expected_traits=["step-by-step", "link", "security"],

        # What the response should NOT contain:
        negative_traits=["contact support", "can't help"],

        # Additional context for the test:
        context={"user_tier": "premium"}
    )
    ```
    """)

    print(f"    ✅ Created test case: '{example_test.input}'")
    print(f"       Expected: {example_test.expected_traits}")
    print(f"       Avoid: {example_test.negative_traits}")

    # =========================================================
    # LESSON 4: Analyzing Prompts
    # =========================================================
    print_header("LESSON 4: Analyzing Your Prompt")

    weak_prompt = """
    You are a helpful assistant.
    Answer user questions.
    Be nice.
    """

    print("    Let's analyze this typical prompt:\n")
    print("    ```")
    for line in weak_prompt.strip().split('\n'):
        print(f"    {line}")
    print("    ```\n")

    optimizer = PromptOptimizer()
    analysis = optimizer.analyze(weak_prompt)

    print(f"    📊 Completeness Score: {analysis['completeness_score']:.1f}/10\n")
    print("    ❌ Missing best practices:")
    for practice in analysis['missing_practices']:
        print(f"       • {practice}")

    # =========================================================
    # LESSON 5: Building Better Prompts
    # =========================================================
    print_header("LESSON 5: Building Better Prompts with Templates")

    print("    Use PromptTemplate to build structured prompts:\n")

    template = PromptTemplate(
        role="You are a Senior Customer Support Agent.",
        task="Help customers resolve issues quickly and empathetically.",
        output_format="Acknowledgment → Solution → Next Steps",
        capabilities=["Process refunds", "Reset passwords", "Escalate issues"],
        self_check=["Did I acknowledge their frustration?", "Is my solution clear?"],
        rules=["Never blame the customer", "Always offer a path forward"]
    )

    print("""
    ```python
    template = PromptTemplate(
        role="You are a Senior Customer Support Agent.",
        task="Help customers resolve issues quickly...",
        output_format="Acknowledgment → Solution → Next Steps",
        capabilities=["Process refunds", "Reset passwords"...],
        self_check=["Did I acknowledge their frustration?"...],
        rules=["Never blame the customer"...]
    )
    ```
    """)

    improved = template.render()
    after_analysis = optimizer.analyze(improved)

    print(f"    📊 New Score: {after_analysis['completeness_score']:.1f}/10")
    print(f"       (Was: {analysis['completeness_score']:.1f}/10)\n")
    print(f"    📝 Generated prompt: {len(improved)} characters")

    # =========================================================
    # LESSON 6: The Training Loop
    # =========================================================
    print_header("LESSON 6: The Continuous Training Loop")

    print("""
    The framework implements a 6-step improvement cycle:

           ┌─────────┐
           │ ANALYZE │ ← Read prompt, find assumptions
           └────┬────┘
                ▼
          ┌──────────┐
          │ EVALUATE │ ← Score on 5 dimensions
          └────┬─────┘
               ▼
          ┌──────────┐
          │ DIAGNOSE │ ← Find root causes
          └────┬─────┘
               ▼
         ┌───────────┐
         │ PRESCRIBE │ ← Generate improvements
         └─────┬─────┘
               ▼
          ┌──────────┐
          │ VALIDATE │ ← Test improved vs original
          └────┬─────┘
               ▼
           ┌───────┐
           │ TRACK │ ← Save results, monitor trends
           └───┬───┘
               │
               └──────────→ Loop back with new baseline
    """)

    # =========================================================
    # SUMMARY
    # =========================================================
    print("""
    ╔═══════════════════════════════════════════════════════════╗
    ║   🎉 TUTORIAL COMPLETE!                                   ║
    ╚═══════════════════════════════════════════════════════════╝

    What you learned:

    ✅ Why systematic evaluation beats "vibes-based" testing
    ✅ The 5 dimensions: Clarity, Completeness, Reasoning,
       Actionability, Alignment
    ✅ How to write test cases with expected/negative traits
    ✅ How to analyze prompts for missing best practices
    ✅ How to use PromptTemplate for structured prompts
    ✅ The 6-step training loop for continuous improvement

    📚 Next steps:

    1. Run the use case examples:
       python examples/use_case_1_customer_support.py
       python examples/use_case_2_code_review.py
       python examples/use_case_3_sales_email.py

    2. Evaluate your own agent:
       from agent_eval import AgentEvaluator, TestCase
       evaluator = AgentEvaluator()
       result = evaluator.evaluate(your_prompt, your_tests)

    3. Star the repo if this helped! ⭐
    """)


if __name__ == "__main__":
    run_tutorial()
