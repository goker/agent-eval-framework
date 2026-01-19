"""
Continuous Training Example

Demonstrates the full training loop that automatically improves agent prompts.
"""

from agent_eval import AgentTrainer, TestCase, train_all


def single_agent_training():
    """Train a single agent and see the improvement."""

    print("=" * 60)
    print("SINGLE AGENT TRAINING")
    print("=" * 60)

    # A prompt that needs improvement (intentionally basic)
    weak_prompt = """
    You are a customer support agent.
    Help customers with their questions.
    Be polite.
    """

    # Test cases for the support agent
    test_cases = [
        TestCase(
            input="I can't log into my account",
            expected_traits=["steps", "password", "help"],
        ),
        TestCase(
            input="I want a refund",
            expected_traits=["policy", "process", "assist"],
        ),
        TestCase(
            input="This is ridiculous! Your product broke!",
            expected_traits=["apologize", "understand", "resolve"],
            negative_traits=["blame", "fault"],
        ),
    ]

    # Create trainer and run training
    trainer = AgentTrainer()
    improved_prompt, report = trainer.train(
        agent_name="customer_support",
        current_prompt=weak_prompt,
        test_cases=test_cases,
        apply_if_improved=True,
        min_improvement=0.3,
    )

    # Print the report
    print(report.to_markdown())

    if improved_prompt:
        print("\n" + "=" * 60)
        print("IMPROVED PROMPT:")
        print("=" * 60)
        print(improved_prompt)

    return improved_prompt, report


def multi_agent_training():
    """Train multiple agents in batch."""

    print("\n" + "=" * 60)
    print("MULTI-AGENT TRAINING")
    print("=" * 60)

    # Multiple agents to train
    agents = {
        "email_writer": """
            Write professional emails.
            Be concise and clear.
        """,
        "code_reviewer": """
            Review code for bugs and improvements.
            Be constructive.
        """,
        "meeting_summarizer": """
            Summarize meeting transcripts.
            Extract action items.
        """,
    }

    # Shared test cases (basic quality checks)
    shared_tests = [
        TestCase(
            input="Do your job",
            expected_traits=["structured", "clear"],
        ),
    ]

    # Agent-specific test cases
    specific_tests = {
        "email_writer": [
            TestCase(
                input="Write an email declining a meeting",
                expected_traits=["subject", "polite", "alternative"],
            ),
        ],
        "code_reviewer": [
            TestCase(
                input="Review: def foo(): pass",
                expected_traits=["feedback", "suggestion"],
            ),
        ],
        "meeting_summarizer": [
            TestCase(
                input="John said we need to ship by Friday. Mary agreed.",
                expected_traits=["decision", "deadline", "Friday"],
            ),
        ],
    }

    # Run batch training
    results = train_all(
        agents=agents,
        shared_test_suite=shared_tests,
        agent_test_suites=specific_tests,
    )

    # Print summary
    print("\nTraining Summary:")
    print("-" * 40)
    for agent_name, report in results.items():
        status = "" if report.validation_passed else ""
        print(f"{status} {agent_name}: {report.original_score:.1f} -> {report.improved_score:.1f} "
              f"({'+' if report.improvement_delta > 0 else ''}{report.improvement_delta:.2f})")
        print(f"   Recommendation: {report.recommendation}")

    # Identify agents needing most work
    worst_agents = sorted(
        results.items(),
        key=lambda x: x[1].improved_score
    )[:3]

    print("\nAgents needing most attention:")
    for name, report in worst_agents:
        print(f"  - {name}: {report.improved_score:.1f}/10")


def main():
    # Run single agent training
    single_agent_training()

    # Run multi-agent training
    multi_agent_training()


if __name__ == "__main__":
    main()
