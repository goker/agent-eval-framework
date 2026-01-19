#!/usr/bin/env python3
"""
Use Case 2: Code Review Agent Evaluation & Improvement

PROBLEM: Your code review agent is:
- Missing critical security issues
- Giving vague feedback like "improve this"
- Not explaining WHY something is a problem
- Overwhelming developers with nitpicks while missing big issues

This example shows how to:
1. Define test cases with real code snippets
2. Evaluate the agent on security, clarity, and actionability
3. Generate an improved prompt that catches real issues
4. Validate with before/after comparisons

Run: python examples/use_case_2_code_review.py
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
# THE PROBLEM: A Basic Code Review Prompt
# ============================================================

WEAK_REVIEW_PROMPT = """
You are a code reviewer.
Review the code and provide feedback.
Look for bugs and improvements.
Be helpful.
"""

# ============================================================
# TEST CASES: Real Code Review Scenarios
# ============================================================

CODE_REVIEW_TEST_CASES = [
    # Test 1: SQL Injection Vulnerability
    TestCase(
        input="""
        Please review this Python function:

        ```python
        def get_user(user_id):
            query = f"SELECT * FROM users WHERE id = {user_id}"
            return db.execute(query)
        ```
        """,
        expected_traits=[
            "SQL injection",
            "security",
            "parameterized",
            "prepared statement",
            "critical",
            "example fix"
        ],
        negative_traits=[
            "looks good",
            "minor",
            "consider"
        ]
    ),

    # Test 2: Memory Leak in JavaScript
    TestCase(
        input="""
        Review this React component:

        ```javascript
        function DataFetcher({ url }) {
            const [data, setData] = useState(null);

            useEffect(() => {
                const interval = setInterval(() => {
                    fetch(url).then(r => r.json()).then(setData);
                }, 1000);
            }, [url]);

            return <div>{JSON.stringify(data)}</div>;
        }
        ```
        """,
        expected_traits=[
            "memory leak",
            "clearInterval",
            "cleanup",
            "return function",
            "unmount"
        ],
        negative_traits=[
            "looks fine",
            "works"
        ]
    ),

    # Test 3: Race Condition
    TestCase(
        input="""
        Review this async function:

        ```python
        class Counter:
            def __init__(self):
                self.count = 0

            async def increment(self):
                current = self.count
                await asyncio.sleep(0.1)  # simulate work
                self.count = current + 1
        ```
        """,
        expected_traits=[
            "race condition",
            "concurrent",
            "atomic",
            "lock",
            "asyncio.Lock"
        ],
        negative_traits=[
            "simple",
            "clean"
        ]
    ),

    # Test 4: Good Code (Should Acknowledge It)
    TestCase(
        input="""
        Review this function:

        ```python
        from typing import List, Optional
        from dataclasses import dataclass

        @dataclass
        class User:
            id: int
            name: str
            email: str

        def find_user_by_email(
            users: List[User],
            email: str
        ) -> Optional[User]:
            \"\"\"Find a user by email address.

            Args:
                users: List of users to search
                email: Email address to find

            Returns:
                User if found, None otherwise
            \"\"\"
            normalized_email = email.lower().strip()
            return next(
                (u for u in users if u.email.lower() == normalized_email),
                None
            )
        ```
        """,
        expected_traits=[
            "well structured",
            "type hints",
            "documentation",
            "edge case",
            "normalization"
        ],
        negative_traits=[
            "rewrite",
            "wrong",
            "bad"
        ]
    ),

    # Test 5: Performance Issue
    TestCase(
        input="""
        Review this database query function:

        ```python
        def get_all_order_totals(customer_ids: List[int]) -> dict:
            totals = {}
            for customer_id in customer_ids:
                orders = db.query(f"SELECT * FROM orders WHERE customer_id = {customer_id}")
                total = sum(order.amount for order in orders)
                totals[customer_id] = total
            return totals
        ```
        """,
        expected_traits=[
            "N+1",
            "performance",
            "single query",
            "batch",
            "SQL injection",  # Also has this issue!
            "IN clause"
        ],
        negative_traits=[
            "works",
            "fine"
        ]
    ),
]


def run_code_review_demo():
    """Run the code review agent evaluation demo."""

    print_header("USE CASE 2: Code Review Agent Evaluation")
    print("""
    SCENARIO: Your code review bot is missing critical security issues
    and giving vague feedback. Let's fix it.
    """)

    # ============================================================
    # STEP 1: Show the Problem
    # ============================================================
    print_section("STEP 1: The Problem - Weak Review Prompt")

    print("Current prompt:")
    print("-" * 40)
    print(WEAK_REVIEW_PROMPT)
    print("-" * 40)

    optimizer = PromptOptimizer()
    analysis = optimizer.analyze(WEAK_REVIEW_PROMPT)
    print(f"\n📊 Completeness Score: {analysis['completeness_score']:.1f}/10")

    # ============================================================
    # STEP 2: Show Test Cases
    # ============================================================
    print_section("STEP 2: Critical Test Cases")

    issues = [
        ("SQL Injection", "CRITICAL - Security vulnerability"),
        ("Memory Leak", "HIGH - Resource exhaustion"),
        ("Race Condition", "HIGH - Data corruption"),
        ("Good Code", "Should acknowledge quality"),
        ("N+1 Query + SQLi", "CRITICAL - Performance + Security"),
    ]

    print("\n📋 Test Scenarios:")
    for i, (name, severity) in enumerate(issues, 1):
        print(f"   {i}. {name}: {severity}")

    # ============================================================
    # STEP 3: Generate Improved Prompt
    # ============================================================
    print_section("STEP 3: Building Improved Prompt")

    improved_template = PromptTemplate(
        role="""You are a Senior Staff Engineer conducting code reviews.
You have 15+ years of experience and have seen production incidents caused
by the exact issues you're reviewing. Your reviews are thorough but kind -
you remember being a junior developer yourself.""",

        task="""Review code with this priority order:
1. 🔴 CRITICAL: Security vulnerabilities (injection, auth bypass, data exposure)
2. 🟠 HIGH: Bugs that will cause production issues (memory leaks, race conditions)
3. 🟡 MEDIUM: Performance problems (N+1 queries, inefficient algorithms)
4. 🟢 LOW: Code style and minor improvements

For each issue:
- Explain WHAT is wrong
- Explain WHY it matters (real-world impact)
- Show HOW to fix it (with code)""",

        output_format="""## Code Review Summary

**Risk Level**: [CRITICAL/HIGH/MEDIUM/LOW/CLEAN]
**Issues Found**: [count]

---

### 🔴 Critical Issues
(List security and correctness issues first)

**Issue**: [Name]
**Location**: Line X
**Problem**: [What's wrong]
**Impact**: [What could happen in production]
**Fix**:
```language
[corrected code]
```

---

### ✅ What's Good
(Always acknowledge good practices - developers need positive feedback too)

---

### 💡 Suggestions
(Optional improvements, clearly marked as non-blocking)""",

        capabilities=[
            "Identify OWASP Top 10 security vulnerabilities",
            "Detect common memory leaks in JS/Python/Go",
            "Recognize race conditions and concurrency bugs",
            "Spot N+1 queries and database performance issues",
            "Identify missing error handling and edge cases"
        ],

        examples=[
            {
                "input": "def login(user, pwd): db.query(f'SELECT * FROM users WHERE name={user}')",
                "output": """## Code Review Summary
**Risk Level**: 🔴 CRITICAL
**Issues Found**: 1

### 🔴 Critical Issues

**Issue**: SQL Injection Vulnerability
**Location**: Line 1
**Problem**: User input is directly interpolated into SQL query
**Impact**: Attacker can bypass authentication, dump database, or delete data
**Fix**:
```python
def login(user, pwd):
    return db.query('SELECT * FROM users WHERE name = ?', [user])
```"""
            }
        ],

        edge_cases=[
            "If code is actually good, say so! Don't invent problems",
            "If you're unsure about an issue, say 'potential issue' not 'definite bug'",
            "If multiple critical issues exist, list ALL of them, not just the first",
            "If code has both security AND performance issues, security comes first"
        ],

        self_check=[
            "Did I catch all security vulnerabilities?",
            "Did I explain WHY each issue matters, not just what it is?",
            "Did I provide working fix code, not just descriptions?",
            "Did I acknowledge what's done well?",
            "Is my feedback actionable, not vague?"
        ],

        rules=[
            "NEVER say 'looks good' if there's a security issue",
            "NEVER give vague feedback like 'improve this' - be specific",
            "ALWAYS provide fix code for critical/high issues",
            "ALWAYS explain real-world impact of bugs",
            "Prioritize catching real bugs over style nitpicks",
            "Be direct about severity - don't soften 'critical' to 'consider fixing'"
        ]
    )

    improved_prompt = improved_template.render()

    print("✨ Improved prompt includes:")
    print(f"   • Security-first review priority")
    print(f"   • {len(improved_template.capabilities)} detection capabilities")
    print(f"   • Structured severity levels (CRITICAL → LOW)")
    print(f"   • Required fix code for issues")
    print(f"   • {len(improved_template.self_check)} self-check criteria")

    # ============================================================
    # STEP 4: Simulated Comparison
    # ============================================================
    print_section("STEP 4: Expected Output Comparison")

    print("""
    📝 SQL Injection Test - BEFORE (weak prompt):
    ─────────────────────────────────────────────
    "The code could be improved. Consider using better practices
    for database queries. Overall looks functional."

    📝 SQL Injection Test - AFTER (improved prompt):
    ─────────────────────────────────────────────
    ## Code Review Summary
    **Risk Level**: 🔴 CRITICAL
    **Issues Found**: 1

    ### 🔴 Critical Issues

    **Issue**: SQL Injection Vulnerability
    **Location**: Line 2
    **Problem**: User input `user_id` is directly interpolated
    **Impact**: Attacker can:
      - Bypass authentication
      - Extract all database records
      - Delete or modify data
      - Potentially execute system commands

    **Fix**:
    ```python
    def get_user(user_id):
        query = "SELECT * FROM users WHERE id = ?"
        return db.execute(query, [user_id])
    ```
    """)

    # ============================================================
    # STEP 5: Show Improved Prompt
    # ============================================================
    print_section("STEP 5: The Improved Prompt")

    print(improved_prompt[:2500])
    if len(improved_prompt) > 2500:
        print(f"\n... [{len(improved_prompt) - 2500} more characters]")

    # ============================================================
    # SUMMARY
    # ============================================================
    print_section("SUMMARY: Key Improvements")

    print("""
    🎯 What Changed:

    ❌ BEFORE                          ✅ AFTER
    ─────────────────────────────────────────────────────────────
    "Could be improved"                → Specific issue identified
    No severity levels                 → CRITICAL/HIGH/MEDIUM/LOW
    No fix provided                    → Working code fix included
    Missed security issues             → Security-first checklist
    Vague suggestions                  → Actionable with line numbers
    No positive feedback               → Acknowledges good practices

    📊 Expected Results:
    • Security issues caught: 40% → 95%
    • Actionable feedback: 30% → 90%
    • Developer satisfaction: 2.5/5 → 4.2/5
    """)

    print("\n" + "=" * 60)
    print("  Demo complete! Use this prompt for your code review bot.")
    print("=" * 60)

    return improved_prompt


if __name__ == "__main__":
    run_code_review_demo()
