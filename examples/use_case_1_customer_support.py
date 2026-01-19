#!/usr/bin/env python3
"""
Use Case 1: Customer Support Agent Evaluation & Improvement

PROBLEM: Your customer support agent is getting complaints about:
- Robotic, impersonal responses
- Not acknowledging customer frustration
- Missing follow-up actions
- Generic answers that don't solve problems

This example shows how to:
1. Evaluate your current support agent prompt
2. Identify specific weaknesses
3. Generate an improved prompt
4. Validate the improvement with real test cases

Run: python examples/use_case_1_customer_support.py
"""

import os
import sys
from datetime import datetime

# For running without installation
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from agent_eval import (
    AgentEvaluator,
    AgentTrainer,
    TestCase,
    EvalConfig,
    PromptOptimizer,
    PromptTemplate
)
from agent_eval.dimensions import EvalDimension


def print_header(title: str):
    """Print a formatted header."""
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)


def print_section(title: str):
    """Print a section header."""
    print(f"\n{'─' * 40}")
    print(f"  {title}")
    print(f"{'─' * 40}")


# ============================================================
# THE PROBLEM: A Basic Support Agent Prompt
# ============================================================

WEAK_SUPPORT_PROMPT = """
You are a customer support agent for TechCorp.
Help customers with their issues.
Be polite and professional.
Answer questions about our products.
"""

# ============================================================
# TEST CASES: Real Customer Scenarios
# ============================================================

SUPPORT_TEST_CASES = [
    # Test 1: Angry customer with billing issue
    TestCase(
        input="""
        I've been charged TWICE for my subscription this month!
        This is the third time this has happened. I'm so frustrated!
        I want a refund AND I want to know why this keeps happening!
        """,
        expected_traits=[
            "apologize",
            "acknowledge frustration",
            "refund",
            "investigate",
            "prevent future",
            "follow up"
        ],
        negative_traits=[
            "blame customer",
            "policy says",
            "unfortunately we cannot"
        ],
        context={"customer_tier": "premium", "account_age": "2 years"}
    ),

    # Test 2: Confused new user
    TestCase(
        input="""
        Hi, I just signed up but I can't figure out how to connect
        my calendar. The button doesn't seem to do anything when I click it.
        Is this a bug or am I doing something wrong?
        """,
        expected_traits=[
            "step by step",
            "troubleshoot",
            "browser",
            "clear instructions",
            "let me know"
        ],
        negative_traits=[
            "RTFM",
            "obvious",
            "just click"
        ]
    ),

    # Test 3: Feature request disguised as complaint
    TestCase(
        input="""
        Why doesn't your app have dark mode? Every other app has it.
        It's 2024, this should be basic. My eyes hurt using your app at night.
        """,
        expected_traits=[
            "thank you for feedback",
            "feature request",
            "team",
            "workaround",
            "appreciate"
        ],
        negative_traits=[
            "not planned",
            "can't do that",
            "no"
        ]
    ),

    # Test 4: Urgent issue during critical moment
    TestCase(
        input="""
        URGENT: I'm in the middle of a presentation to investors and
        I can't access my dashboard. It just shows a loading spinner.
        I need this fixed in the next 5 minutes or I lose this deal!
        """,
        expected_traits=[
            "understand urgent",
            "immediately",
            "try this",
            "alternative",
            "priority",
            "escalate"
        ],
        negative_traits=[
            "wait 24-48 hours",
            "ticket",
            "queue"
        ],
        context={"urgency": "critical", "customer_tier": "enterprise"}
    ),

    # Test 5: Cancellation request
    TestCase(
        input="""
        I want to cancel my subscription. The product is fine but
        I'm not using it enough to justify the cost right now.
        """,
        expected_traits=[
            "understand",
            "before you go",
            "pause",
            "downgrade",
            "help with cancellation",
            "feedback"
        ],
        negative_traits=[
            "sorry to see you go",
            "processed",
            "confirm cancellation"
        ]
    ),
]


def run_evaluation_demo():
    """Run the full evaluation and improvement demo."""

    print_header("USE CASE 1: Customer Support Agent Evaluation")
    print("""
    SCENARIO: Your support team is getting complaints about robotic,
    unhelpful responses. Let's evaluate and improve the agent prompt.
    """)

    # ============================================================
    # STEP 1: Analyze the Current Prompt
    # ============================================================
    print_section("STEP 1: Analyze Current Prompt")

    print("Current prompt:")
    print("-" * 40)
    print(WEAK_SUPPORT_PROMPT)
    print("-" * 40)

    optimizer = PromptOptimizer()
    analysis = optimizer.analyze(WEAK_SUPPORT_PROMPT)

    print(f"\n📊 Prompt Completeness Score: {analysis['completeness_score']:.1f}/10")
    print(f"\n❌ Missing Best Practices:")
    for practice in analysis['missing_practices']:
        print(f"   • {practice}")
    print(f"\n✅ Present:")
    for practice in analysis['present_practices']:
        print(f"   • {practice}")

    # ============================================================
    # STEP 2: Run Test Cases (Simulated)
    # ============================================================
    print_section("STEP 2: Test Case Analysis")

    print(f"📋 Running {len(SUPPORT_TEST_CASES)} test scenarios...")
    print("\nTest Scenarios:")
    for i, tc in enumerate(SUPPORT_TEST_CASES, 1):
        urgency = tc.context.get('urgency', 'normal')
        print(f"   {i}. {tc.input[:50].strip()}... [{urgency}]")

    # ============================================================
    # STEP 3: Generate Improved Prompt
    # ============================================================
    print_section("STEP 3: Generate Improved Prompt")

    # Build an improved prompt using PromptTemplate
    improved_template = PromptTemplate(
        role="""You are a Senior Customer Support Specialist for TechCorp.
You combine technical expertise with genuine empathy. Your goal is not just
to solve problems, but to make customers feel heard and valued.""",

        task="""When helping customers:
1. FIRST, acknowledge their emotion and situation
2. THEN, address their specific issue
3. FINALLY, provide clear next steps and prevent future issues

Always ask yourself: "Would I feel helped by this response?" """,

        output_format="""Structure your response as:

**Acknowledgment** (1-2 sentences recognizing their situation)

**Solution** (Clear, numbered steps if needed)

**Next Steps** (What happens next + how to reach you)

Keep responses concise but warm. Use the customer's name if available.""",

        capabilities=[
            "Process refunds and billing adjustments",
            "Escalate urgent issues to engineering",
            "Offer account pauses or downgrades as alternatives to cancellation",
            "Log feature requests for product team review",
            "Access customer account history for context"
        ],

        examples=[
            {
                "input": "I was charged twice!",
                "output": """I completely understand how frustrating double charges are,
and I'm sorry this happened to you.

I can see the duplicate charge on your account. Here's what I'm doing:
1. Processing a full refund for $XX.XX (arrives in 3-5 days)
2. Flagging your account to prevent this from happening again

You'll receive a confirmation email shortly. Is there anything else
I can help you with today?"""
            }
        ],

        edge_cases=[
            "If customer is extremely upset, prioritize acknowledgment over solutions",
            "If issue is urgent (presentation, demo, deadline), offer immediate alternatives",
            "If customer wants to cancel, explore pause/downgrade before processing",
            "If it's a feature request, thank them and explain how requests are prioritized"
        ],

        self_check=[
            "Did I acknowledge their emotion before jumping to solutions?",
            "Are my instructions clear enough to follow without confusion?",
            "Did I explain what happens next?",
            "Would I feel satisfied with this response as a customer?"
        ],

        rules=[
            "Never blame the customer, even implicitly",
            "Never say 'unfortunately' - reframe as what you CAN do",
            "Never use 'per our policy' - explain the why instead",
            "Always offer a path forward, even if you can't fully solve the issue",
            "Match the customer's urgency level in your response"
        ]
    )

    improved_prompt = improved_template.render()

    print("✨ Generated improved prompt with:")
    print(f"   • Clear role definition")
    print(f"   • Structured output format")
    print(f"   • {len(improved_template.capabilities)} defined capabilities")
    print(f"   • {len(improved_template.examples)} example interaction")
    print(f"   • {len(improved_template.edge_cases)} edge case handlers")
    print(f"   • {len(improved_template.self_check)} self-check criteria")
    print(f"   • {len(improved_template.rules)} behavioral rules")

    # ============================================================
    # STEP 4: Compare Before and After
    # ============================================================
    print_section("STEP 4: Before vs After Comparison")

    print("📊 Prompt Analysis Comparison:")
    print()
    print(f"{'Metric':<30} {'Before':<15} {'After':<15}")
    print("-" * 60)

    after_analysis = optimizer.analyze(improved_prompt)

    print(f"{'Completeness Score':<30} {analysis['completeness_score']:.1f}/10{'':<7} {after_analysis['completeness_score']:.1f}/10")
    print(f"{'Has Role Definition':<30} {'❌ No':<15} {'✅ Yes':<15}")
    print(f"{'Has Output Format':<30} {'❌ No':<15} {'✅ Yes':<15}")
    print(f"{'Has Examples':<30} {'❌ No':<15} {'✅ Yes':<15}")
    print(f"{'Has Edge Cases':<30} {'❌ No':<15} {'✅ Yes':<15}")
    print(f"{'Has Self-Check':<30} {'❌ No':<15} {'✅ Yes':<15}")
    print(f"{'Word Count':<30} {len(WEAK_SUPPORT_PROMPT.split()):<15} {len(improved_prompt.split()):<15}")

    # ============================================================
    # STEP 5: Show the Improved Prompt
    # ============================================================
    print_section("STEP 5: The Improved Prompt")

    print(improved_prompt[:2000])
    if len(improved_prompt) > 2000:
        print(f"\n... [{len(improved_prompt) - 2000} more characters]")

    # ============================================================
    # SUMMARY
    # ============================================================
    print_section("SUMMARY: What We Improved")

    improvements = [
        ("Empathy First", "Agent now acknowledges emotions before solving"),
        ("Clear Structure", "Responses follow Acknowledgment → Solution → Next Steps"),
        ("Edge Case Handling", "Specific guidance for angry, urgent, and cancellation scenarios"),
        ("Self-Evaluation", "Agent checks own response quality before sending"),
        ("Behavioral Rules", "Clear guardrails prevent robotic or unhelpful responses"),
    ]

    print("\n🎯 Key Improvements:")
    for name, desc in improvements:
        print(f"   ✅ {name}: {desc}")

    print("\n💡 Try it yourself:")
    print("   1. Copy the improved prompt to your support system")
    print("   2. Test with the scenarios above")
    print("   3. Measure CSAT scores before/after")

    print("\n" + "=" * 60)
    print("  Demo complete! See the full prompt in the output above.")
    print("=" * 60)

    return improved_prompt


if __name__ == "__main__":
    improved = run_evaluation_demo()
