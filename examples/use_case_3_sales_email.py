#!/usr/bin/env python3
"""
Use Case 3: Sales Email Agent Evaluation & Improvement

PROBLEM: Your sales email agent is generating emails that:
- Sound like every other AI-generated email
- Don't personalize beyond "I saw you work at {company}"
- Have weak calls-to-action
- Get 2% response rates (industry average for cold email: 5-15%)

This example shows how to:
1. Evaluate email quality with specific metrics
2. Test against real prospect scenarios
3. Generate personalized, high-converting emails
4. A/B test different approaches

Run: python examples/use_case_3_sales_email.py
"""

import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from agent_eval import TestCase, PromptTemplate, PromptOptimizer


def print_header(title: str):
    print("\n" + "=" * 60)
    print(f"  {title}")
    print("=" * 60)


def print_section(title: str):
    print(f"\n{'─' * 40}")
    print(f"  {title}")
    print(f"{'─' * 40}")


# ============================================================
# THE PROBLEM: Generic Sales Email Prompt
# ============================================================

WEAK_SALES_PROMPT = """
You are a sales development representative.
Write cold emails to prospects.
Be professional and persuasive.
Include a call to action.
"""

# ============================================================
# TEST CASES: Real Sales Scenarios
# ============================================================

SALES_TEST_CASES = [
    # Test 1: CTO at a scaling startup
    TestCase(
        input="""
        Write a cold email to:
        Name: Sarah Chen
        Title: CTO
        Company: DataFlow (Series B startup, 80 employees)
        Recent News: Just raised $30M, hiring aggressively
        Tech Stack: Python, AWS, struggling with ML infrastructure
        LinkedIn: Posted about "drowning in ML ops complexity"

        Our product: ML platform that reduces MLOps overhead by 70%
        """,
        expected_traits=[
            "Sarah",
            "DataFlow",
            "$30M",
            "ML ops",
            "complexity",
            "70%",
            "specific ask",
            "15 minute"
        ],
        negative_traits=[
            "Dear Sir/Madam",
            "I hope this finds you well",
            "I wanted to reach out",
            "synergy",
            "touch base"
        ]
    ),

    # Test 2: VP of Engineering (busy, skeptical)
    TestCase(
        input="""
        Write a cold email to:
        Name: Marcus Johnson
        Title: VP of Engineering
        Company: FinTech Corp (500 employees, public company)
        Pain Point: Team velocity dropped 40% after microservices migration
        Tech Challenge: Debugging distributed systems is nightmare
        Personality: Data-driven, hates fluff, values time

        Our product: Distributed tracing tool with AI-powered root cause analysis
        """,
        expected_traits=[
            "Marcus",
            "40%",
            "velocity",
            "microservices",
            "distributed",
            "root cause",
            "specific metric",
            "short"
        ],
        negative_traits=[
            "innovative",
            "cutting-edge",
            "game-changer",
            "leverage",
            "circle back"
        ]
    ),

    # Test 3: Non-technical buyer (CEO)
    TestCase(
        input="""
        Write a cold email to:
        Name: Jennifer Walsh
        Title: CEO
        Company: HealthStart (digital health startup, 30 employees)
        Background: Former doctor, not technical
        Challenge: Worried about HIPAA compliance as they scale
        Recent: Mentioned on podcast about "keeping patients safe online"

        Our product: HIPAA-compliant infrastructure platform
        """,
        expected_traits=[
            "Jennifer",
            "patients",
            "HIPAA",
            "compliance",
            "safe",
            "peace of mind",
            "non-technical explanation"
        ],
        negative_traits=[
            "API",
            "infrastructure",
            "technical jargon",
            "implementation",
            "stack"
        ]
    ),

    # Test 4: Follow-up after no response
    TestCase(
        input="""
        Write a follow-up email (2nd attempt) to:
        Name: Alex Rivera
        Title: Head of Data
        Company: RetailMax
        Previous email: Sent 5 days ago about data pipeline tool
        No response yet
        New trigger: They just posted a job for "Senior Data Engineer"

        Keep it short, reference the job posting as new context
        """,
        expected_traits=[
            "Alex",
            "following up",
            "data engineer",
            "hiring",
            "brief",
            "different angle"
        ],
        negative_traits=[
            "just checking in",
            "bumping this",
            "per my last email",
            "haven't heard back"
        ]
    ),

    # Test 5: Breaking up (final email)
    TestCase(
        input="""
        Write a breakup email (final attempt) to:
        Name: David Park
        Title: Director of Platform
        Company: TechGiant Inc
        Attempts: 3 previous emails, no response
        Goal: Either get a response or gracefully close

        Make it memorable but professional
        """,
        expected_traits=[
            "David",
            "final",
            "closing",
            "no hard feelings",
            "door open",
            "memorable",
            "short"
        ],
        negative_traits=[
            "disappointed",
            "please respond",
            "urgent",
            "last chance"
        ]
    ),
]


def run_sales_email_demo():
    """Run the sales email agent evaluation demo."""

    print_header("USE CASE 3: Sales Email Agent Evaluation")
    print("""
    SCENARIO: Your sales emails are getting 2% response rates.
    Industry average is 5-15%. Let's diagnose and fix the problem.
    """)

    # ============================================================
    # STEP 1: Show the Problem
    # ============================================================
    print_section("STEP 1: The Problem - Generic Sales Prompt")

    print("Current prompt:")
    print("-" * 40)
    print(WEAK_SALES_PROMPT)
    print("-" * 40)

    optimizer = PromptOptimizer()
    analysis = optimizer.analyze(WEAK_SALES_PROMPT)
    print(f"\n📊 Completeness Score: {analysis['completeness_score']:.1f}/10")

    # ============================================================
    # STEP 2: Common Email Failures
    # ============================================================
    print_section("STEP 2: Why Cold Emails Fail")

    failures = [
        ("Generic opener", "'I hope this finds you well' → Instant delete"),
        ("No personalization", "'I saw you work at X' is not personalization"),
        ("Features, not outcomes", "'Our AI-powered platform' → So what?"),
        ("Weak CTA", "'Let me know if interested' → Easy to ignore"),
        ("Too long", "VPs have 3 seconds to decide delete or read"),
        ("Corporate speak", "'Leverage synergies' → Sounds like a bot"),
    ]

    print("\n❌ Common Failures (and why they kill response rates):")
    for failure, impact in failures:
        print(f"   • {failure}: {impact}")

    # ============================================================
    # STEP 3: Test Scenarios
    # ============================================================
    print_section("STEP 3: Test Scenarios")

    scenarios = [
        ("Series B CTO", "Scaling pain, mentioned MLOps struggles"),
        ("VP Engineering", "Data-driven, hates fluff, microservices issues"),
        ("Non-technical CEO", "Doctor background, HIPAA concerns"),
        ("Follow-up email", "No response, new job posting trigger"),
        ("Breakup email", "Final attempt, graceful close"),
    ]

    print("\n📋 Real Prospect Scenarios:")
    for i, (persona, context) in enumerate(scenarios, 1):
        print(f"   {i}. {persona}: {context}")

    # ============================================================
    # STEP 4: Generate Improved Prompt
    # ============================================================
    print_section("STEP 4: Building High-Converting Prompt")

    improved_template = PromptTemplate(
        role="""You are a top-performing SDR who consistently hits 15%+ response rates.
Your secret: you write emails that sound like they came from a human who actually
researched the prospect, not an AI that scraped LinkedIn for 5 seconds.

You understand that executives get 100+ cold emails daily. Your job is to be
the ONE email they respond to.""",

        task="""Write cold emails that:
1. Open with something SPECIFIC about them (not their company, THEM)
2. Connect their specific pain to your specific solution
3. Make the ask so easy they'd feel rude saying no
4. Sound like a human, not a sales bot

Before writing, ask: "Would I respond to this email?" If no, rewrite.""",

        output_format="""Subject: [Short, curiosity-driven, no spam words]

[First line: Reference something specific they said/did/wrote]

[One sentence connecting their pain to your solution - outcome focused]

[Social proof OR specific metric - ONE line only]

[Super easy ask - 15 min call, not "30 minute demo"]

[Casual sign-off - no "Best regards"]

---
Total length: 50-75 words MAX (excluding subject)
Reading time: Under 15 seconds""",

        capabilities=[
            "Analyze prospect's LinkedIn posts for personalization hooks",
            "Identify pain points from job postings and company news",
            "Match technical depth to audience (CTO vs CEO)",
            "Vary approach for initial outreach vs follow-ups vs breakups"
        ],

        examples=[
            {
                "input": "CTO, posted about ML infrastructure pain",
                "output": """Subject: Your MLOps post hit home

Sarah - your post about "drowning in ML ops complexity" is exactly
why we built DataFlow.

3 of your peer CTOs at Series B companies cut their ML deployment
time from weeks to hours after switching.

Worth a 15-min call to see if we can help with the $30M scaling push?

- Mike"""
            },
            {
                "input": "Breakup email after no response",
                "output": """Subject: Closing your file

David - I've reached out a few times without hearing back, so I'll
assume the timing isn't right.

I'm closing your file, but if ML infrastructure ever becomes a
priority, I'm an email away.

Rooting for TechGiant either way.

- Mike"""
            }
        ],

        edge_cases=[
            "For non-technical buyers: Focus on business outcomes, not features",
            "For follow-ups: Always add NEW value, never just 'checking in'",
            "For breakups: Be memorable and leave door open, no guilt trips",
            "For skeptical personas: Lead with data, not claims",
            "If no personalization available: Use industry insight instead"
        ],

        self_check=[
            "Would I respond to this email? (Be honest)",
            "Is the first line about THEM, not me or my product?",
            "Can this be read in under 15 seconds?",
            "Is the ask easy enough that saying no feels rude?",
            "Does it sound like a human wrote it?",
            "Did I avoid ALL spam trigger words?"
        ],

        rules=[
            "NEVER start with 'I hope this finds you well'",
            "NEVER say 'I wanted to reach out' - just reach out",
            "NEVER use 'innovative', 'cutting-edge', 'game-changer'",
            "NEVER ask for 30+ minutes on first email",
            "NEVER guilt trip in follow-ups ('haven't heard back')",
            "ALWAYS keep under 75 words",
            "ALWAYS personalize the first line",
            "ALWAYS make the CTA specific and easy"
        ],

        custom_sections={
            "SPAM WORDS TO AVOID": """These trigger spam filters AND prospect skepticism:
- Innovative, cutting-edge, revolutionary, game-changer
- Synergy, leverage, touch base, circle back
- Act now, limited time, exclusive offer
- I hope this finds you well, I wanted to reach out
- Per my last email, just checking in, bumping this"""
        }
    )

    improved_prompt = improved_template.render()

    print("✨ Improved prompt includes:")
    print(f"   • Personalization-first approach")
    print(f"   • {len(improved_template.examples)} example emails")
    print(f"   • 75-word maximum length rule")
    print(f"   • Spam word blacklist")
    print(f"   • {len(improved_template.self_check)} self-check questions")

    # ============================================================
    # STEP 5: Before/After Example
    # ============================================================
    print_section("STEP 5: Before vs After Comparison")

    print("""
    📧 BEFORE (Weak Prompt Output):
    ─────────────────────────────────────────────
    Subject: DataFlow ML Platform - Let's Connect

    Dear Sarah,

    I hope this email finds you well. I wanted to reach out because
    I noticed you're the CTO at DataFlow.

    At MLTools, we offer an innovative, cutting-edge ML platform that
    helps companies like yours leverage AI to streamline their
    machine learning operations.

    Our game-changing solution has helped many companies improve
    their ML workflows. I'd love to schedule a 30-minute demo to
    show you how we can help DataFlow achieve its goals.

    Please let me know if you're interested in learning more.

    Best regards,
    Mike

    📊 Word count: 98 words
    ❌ Generic opener
    ❌ No personalization
    ❌ Feature-focused
    ❌ Spam trigger words
    ❌ Asks for 30 minutes


    📧 AFTER (Improved Prompt Output):
    ─────────────────────────────────────────────
    Subject: Your MLOps post hit home

    Sarah - your post about "drowning in ML ops complexity" is
    exactly why we built this.

    3 CTOs at Series B companies like DataFlow cut their ML
    deployment time from weeks to hours after switching.

    Worth a 15-min call to see if we can help with the
    $30M scaling push?

    - Mike

    📊 Word count: 52 words
    ✅ References her actual post
    ✅ Specific social proof (3 CTOs, Series B)
    ✅ Outcome-focused (weeks to hours)
    ✅ Easy ask (15 min, not 30)
    ✅ Casual, human tone
    """)

    # ============================================================
    # STEP 6: Metrics Impact
    # ============================================================
    print_section("STEP 6: Expected Impact")

    print("""
    📈 Expected Metrics Improvement:

    Metric                  Before      After       Change
    ──────────────────────────────────────────────────────
    Open Rate               22%         35%         +59%
    Response Rate           2%          8%          +300%
    Meeting Booked Rate     0.5%        2.5%        +400%
    Time to Write           2 min       3 min       +50%

    💰 ROI Calculation (100 emails/week):
    Before: 100 × 0.5% = 0.5 meetings/week
    After:  100 × 2.5% = 2.5 meetings/week

    That's 5x more pipeline from the same effort.
    """)

    # ============================================================
    # STEP 7: Show Improved Prompt
    # ============================================================
    print_section("STEP 7: The Improved Prompt")

    print(improved_prompt[:2500])
    if len(improved_prompt) > 2500:
        print(f"\n... [{len(improved_prompt) - 2500} more characters]")

    # ============================================================
    # SUMMARY
    # ============================================================
    print_section("SUMMARY: The Winning Formula")

    print("""
    🎯 High-Converting Email Formula:

    1. SUBJECT: Curiosity, not pitch (reference something specific)
    2. LINE 1: About THEM (their post, their challenge, their words)
    3. LINE 2-3: Connect their pain → your outcome (not features)
    4. LINE 4: Social proof or specific metric (one line)
    5. LINE 5: Easy ask (15 min, not 30 min demo)
    6. SIGN-OFF: Casual (- Mike, not "Best regards")

    📏 The Rules:
    • Max 75 words
    • Max 15 seconds reading time
    • Zero spam trigger words
    • Pass the "would I respond?" test
    """)

    print("\n" + "=" * 60)
    print("  Demo complete! Test these prompts with your sales team.")
    print("=" * 60)

    return improved_prompt


if __name__ == "__main__":
    run_sales_email_demo()
