"""
Basic Evaluation Example

Demonstrates how to evaluate an agent prompt across all 5 dimensions.
"""

from agent_eval import AgentEvaluator, TestCase, EvalConfig


def main():
    # Create evaluator with default config
    evaluator = AgentEvaluator()

    # Define a simple agent prompt
    agent_prompt = """
    You are a helpful Python coding assistant.
    Answer programming questions clearly and provide code examples.
    """

    # Define test cases
    test_cases = [
        TestCase(
            input="How do I read a file in Python?",
            expected_traits=["open()", "with statement", "read()"],
            negative_traits=["deprecated", "unsafe"],
        ),
        TestCase(
            input="Explain list comprehensions",
            expected_traits=["[", "for", "in"],
            negative_traits=["complex", "advanced only"],
        ),
        TestCase(
            input="How do I handle errors?",
            expected_traits=["try", "except", "error handling"],
        ),
    ]

    # Run evaluation
    print("Evaluating agent prompt...")
    result = evaluator.evaluate(
        prompt=agent_prompt,
        test_cases=test_cases,
        agent_name="python_assistant"
    )

    # Print results
    print("\n" + "=" * 50)
    print(result.to_report())
    print("=" * 50)

    # Check if improvement is needed
    if result.dimensions_needing_work:
        print("\nDimensions needing improvement:")
        for dim in result.dimensions_needing_work:
            score = result.dimension_scores[dim]
            print(f"  - {dim.value}: {score.score}/10")
            for suggestion in score.suggestions[:2]:
                print(f"    -> {suggestion}")


if __name__ == "__main__":
    main()
