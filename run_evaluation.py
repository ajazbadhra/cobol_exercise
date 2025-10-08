#!/usr/bin/env python3
"""
Main evaluation runner - executes full test suite and displays results.
"""

import sys
from evaluate_refactor import RefactorEvaluator
from modern_app import UserManagementSystem


def main():
    """Run complete evaluation and display results."""
    print("\n" + "=" * 70)
    print("COBOL-TO-PYTHON MIGRATION VALIDATOR")
    print("=" * 70)
    print("\nRunning comprehensive behavioral tests...")
    print("This validates that the Python implementation preserves")
    print("exact COBOL behavior from the 1987 mainframe system.")
    print("\n" + "-" * 70 + "\n")

    # Create evaluator
    evaluator = RefactorEvaluator(UserManagementSystem)

    # Run evaluation
    results = evaluator.run_evaluation(verbose=True)

    # Print summary
    evaluator.print_summary()

    # Generate detailed report
    evaluator.generate_report("evaluation_report.txt")

    # Return exit code based on results
    if results['success_rate'] >= 95:
        print("✅ VALIDATION PASSED! Implementation is highly accurate.\n")
        return 0
    elif results['success_rate'] >= 80:
        print("⚠️  VALIDATION WARNING! Implementation has some issues.\n")
        return 1
    else:
        print("❌ VALIDATION FAILED! Implementation has significant issues.\n")
        return 2


if __name__ == "__main__":
    sys.exit(main())
