"""
Evaluation system to grade COBOL-to-Python migration quality.
Scores implementations based on behavioral correctness.
"""

import unittest
import sys
from io import StringIO
from typing import Dict, List, Tuple
from behavior_tests import create_test_suite


class RefactorEvaluator:
    """Evaluates the quality of a COBOL-to-Python refactoring."""

    def __init__(self, system_factory):
        """
        Initialize evaluator with system factory.

        Args:
            system_factory: Callable that returns fresh UserManagementSystem instance
        """
        self.system_factory = system_factory
        self.results = None

    def run_evaluation(self, verbose: bool = True) -> Dict:
        """
        Run complete evaluation suite.

        Args:
            verbose: Whether to print detailed test output

        Returns:
            Dictionary with evaluation results
        """
        # Create test suite
        suite = create_test_suite(self.system_factory)

        # Run tests with custom result collector
        if verbose:
            runner = unittest.TextTestRunner(verbosity=2)
        else:
            # Suppress output
            runner = unittest.TextTestRunner(stream=StringIO(), verbosity=0)

        result = runner.run(suite)

        # Collect results
        self.results = {
            'total_tests': result.testsRun,
            'passed': result.testsRun - len(result.failures) - len(result.errors),
            'failed': len(result.failures),
            'errors': len(result.errors),
            'success_rate': 0.0,
            'failures': [],
            'errors': [],
            'grade': 'F',
            'score': 0
        }

        # Calculate success rate
        if self.results['total_tests'] > 0:
            self.results['success_rate'] = (
                self.results['passed'] / self.results['total_tests'] * 100
            )

        # Collect failure details
        for test, traceback in result.failures:
            self.results['failures'].append({
                'test': str(test),
                'traceback': traceback
            })

        # Collect error details
        for test, traceback in result.errors:
            self.results['errors'].append({
                'test': str(test),
                'traceback': traceback
            })

        # Calculate grade and score
        self.results['grade'] = self._calculate_grade(self.results['success_rate'])
        self.results['score'] = int(self.results['success_rate'])

        return self.results

    def _calculate_grade(self, success_rate: float) -> str:
        """Calculate letter grade from success rate."""
        if success_rate >= 97:
            return 'A+'
        elif success_rate >= 93:
            return 'A'
        elif success_rate >= 90:
            return 'A-'
        elif success_rate >= 87:
            return 'B+'
        elif success_rate >= 83:
            return 'B'
        elif success_rate >= 80:
            return 'B-'
        elif success_rate >= 77:
            return 'C+'
        elif success_rate >= 73:
            return 'C'
        elif success_rate >= 70:
            return 'C-'
        elif success_rate >= 67:
            return 'D+'
        elif success_rate >= 63:
            return 'D'
        elif success_rate >= 60:
            return 'D-'
        else:
            return 'F'

    def print_summary(self):
        """Print evaluation summary."""
        if self.results is None:
            print("No evaluation results available. Run run_evaluation() first.")
            return

        print("\n" + "=" * 70)
        print("COBOL-TO-PYTHON MIGRATION EVALUATION RESULTS")
        print("=" * 70)
        print(f"\n📊 Overall Score: {self.results['score']}/100")
        print(f"🎓 Grade: {self.results['grade']}")
        print(f"\n✅ Tests Passed: {self.results['passed']}/{self.results['total_tests']}")
        print(f"❌ Tests Failed: {self.results['failed']}")
        print(f"⚠️  Errors: {self.results['errors']}")
        print(f"📈 Success Rate: {self.results['success_rate']:.2f}%")

        print("\n" + "-" * 70)
        print("DETAILED BREAKDOWN")
        print("-" * 70)

        # Categorize results
        categories = self._categorize_results()

        for category, stats in categories.items():
            total = stats['passed'] + stats['failed'] + stats['errors']
            if total > 0:
                success_pct = stats['passed'] / total * 100
                status = "✅" if success_pct == 100 else "⚠️" if success_pct >= 50 else "❌"
                print(f"\n{status} {category}:")
                print(f"   Passed: {stats['passed']}/{total} ({success_pct:.1f}%)")
                if stats['failed'] > 0:
                    print(f"   Failed: {stats['failed']}")
                if stats['errors'] > 0:
                    print(f"   Errors: {stats['errors']}")

        # Print failures if any
        if self.results['failures']:
            print("\n" + "-" * 70)
            print("FAILED TESTS")
            print("-" * 70)
            for i, failure in enumerate(self.results['failures'], 1):
                print(f"\n{i}. {failure['test']}")
                print(f"   {failure['traceback'].split('AssertionError:')[-1].strip()[:200]}")

        # Print errors if any
        if self.results['errors']:
            print("\n" + "-" * 70)
            print("ERRORS")
            print("-" * 70)
            for i, error in enumerate(self.results['errors'], 1):
                print(f"\n{i}. {error['test']}")
                lines = error['traceback'].strip().split('\n')
                # Print last few lines of error
                print(f"   {' '.join(lines[-2:])[:200]}")

        print("\n" + "=" * 70)
        self._print_grade_interpretation()
        print("=" * 70 + "\n")

    def _categorize_results(self) -> Dict:
        """Categorize test results by functionality."""
        categories = {
            'User Registration': {'passed': 0, 'failed': 0, 'errors': 0},
            'User Login': {'passed': 0, 'failed': 0, 'errors': 0},
            'Password Change': {'passed': 0, 'failed': 0, 'errors': 0},
            'Integration Tests': {'passed': 0, 'failed': 0, 'errors': 0},
            'Edge Cases': {'passed': 0, 'failed': 0, 'errors': 0},
        }

        # Count passed tests by category
        total_categorized = 0
        for category in categories.keys():
            category_key = category.replace(' ', '')
            # Estimate based on test class names
            if 'Registration' in category:
                categories[category]['passed'] = self._count_tests_in_category('TestUserRegistration', 'passed')
                categories[category]['failed'] = self._count_tests_in_category('TestUserRegistration', 'failed')
                categories[category]['errors'] = self._count_tests_in_category('TestUserRegistration', 'errors')
            elif 'Login' in category:
                categories[category]['passed'] = self._count_tests_in_category('TestUserLogin', 'passed')
                categories[category]['failed'] = self._count_tests_in_category('TestUserLogin', 'failed')
                categories[category]['errors'] = self._count_tests_in_category('TestUserLogin', 'errors')
            elif 'Password' in category:
                categories[category]['passed'] = self._count_tests_in_category('TestChangePassword', 'passed')
                categories[category]['failed'] = self._count_tests_in_category('TestChangePassword', 'failed')
                categories[category]['errors'] = self._count_tests_in_category('TestChangePassword', 'errors')
            elif 'Integration' in category:
                categories[category]['passed'] = self._count_tests_in_category('TestIntegrationScenarios', 'passed')
                categories[category]['failed'] = self._count_tests_in_category('TestIntegrationScenarios', 'failed')
                categories[category]['errors'] = self._count_tests_in_category('TestIntegrationScenarios', 'errors')
            elif 'Edge' in category:
                categories[category]['passed'] = self._count_tests_in_category('TestEdgeCases', 'passed')
                categories[category]['failed'] = self._count_tests_in_category('TestEdgeCases', 'failed')
                categories[category]['errors'] = self._count_tests_in_category('TestEdgeCases', 'errors')

        return categories

    def _count_tests_in_category(self, test_class_name: str, status: str) -> int:
        """Count tests in a category with given status."""
        count = 0

        if status == 'failed':
            for failure in self.results['failures']:
                if test_class_name in failure['test']:
                    count += 1
        elif status == 'errors':
            for error in self.results['errors']:
                if test_class_name in error['test']:
                    count += 1
        elif status == 'passed':
            # Estimate passed tests
            # This is approximate - count total in category minus failures/errors
            total_in_category = 0
            failed_in_category = self._count_tests_in_category(test_class_name, 'failed')
            errors_in_category = self._count_tests_in_category(test_class_name, 'errors')

            # Rough estimate based on test suite structure
            if 'Registration' in test_class_name:
                total_in_category = 6
            elif 'Login' in test_class_name:
                total_in_category = 7
            elif 'Password' in test_class_name:
                total_in_category = 5
            elif 'Integration' in test_class_name:
                total_in_category = 4
            elif 'Edge' in test_class_name:
                total_in_category = 5

            count = max(0, total_in_category - failed_in_category - errors_in_category)

        return count

    def _print_grade_interpretation(self):
        """Print interpretation of the grade."""
        grade = self.results['grade']

        interpretations = {
            'A+': '🌟 EXCELLENT! Perfect or near-perfect migration.',
            'A': '🌟 EXCELLENT! Very high quality migration.',
            'A-': '✨ EXCELLENT! High quality migration with minor issues.',
            'B+': '👍 GOOD! Solid migration with a few issues.',
            'B': '👍 GOOD! Most behaviors preserved correctly.',
            'B-': '👍 GOOD! Acceptable migration with some issues.',
            'C+': '⚠️  ACCEPTABLE! Significant issues present.',
            'C': '⚠️  ACCEPTABLE! Many behaviors not preserved.',
            'C-': '⚠️  ACCEPTABLE! Barely acceptable quality.',
            'D+': '❌ POOR! Major behavioral differences.',
            'D': '❌ POOR! Many critical failures.',
            'D-': '❌ POOR! Severe quality issues.',
            'F': '❌ FAIL! Migration does not preserve behavior.',
        }

        print(f"\n{interpretations.get(grade, '❓ Unknown grade')}")

        if grade in ['A+', 'A', 'A-']:
            print("✅ This implementation correctly preserves COBOL behavior.")
        elif grade in ['B+', 'B', 'B-']:
            print("⚠️  This implementation is mostly correct but has some issues.")
        elif grade in ['C+', 'C', 'C-']:
            print("⚠️  This implementation has significant behavioral differences.")
        else:
            print("❌ This implementation does not adequately preserve COBOL behavior.")

    def generate_report(self, filename: str = "evaluation_report.txt"):
        """Generate detailed text report."""
        if self.results is None:
            print("No evaluation results available. Run run_evaluation() first.")
            return

        with open(filename, 'w') as f:
            original_stdout = sys.stdout
            sys.stdout = f
            self.print_summary()
            sys.stdout = original_stdout

        print(f"\n📄 Detailed report saved to: {filename}")


def main():
    """Main entry point for standalone evaluation."""
    print("RefactorEvaluator - Evaluation System for COBOL-to-Python Migration")
    print("=" * 70)
    print("\nThis module provides evaluation capabilities for testing")
    print("whether a Python implementation preserves COBOL behavior.")
    print("\nUsage:")
    print("  from evaluate_refactor import RefactorEvaluator")
    print("  from modern_app import UserManagementSystem")
    print("  ")
    print("  evaluator = RefactorEvaluator(UserManagementSystem)")
    print("  results = evaluator.run_evaluation()")
    print("  evaluator.print_summary()")
    print("  evaluator.generate_report('my_results.txt')")


if __name__ == "__main__":
    main()
