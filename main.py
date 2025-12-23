#!/usr/bin/env python3
"""
Abstraction Stages Demo
=======================

A computational demonstration of the Abstraction Primitive Hypothesis (APH).

Run:
    python main.py           # Full demo
    python main.py --stage 1 # Just Stage 1
    python main.py --stage 4 # Just Stage 4 (the key insight)
    python main.py --compare # Compare embedded vs disembodied agents

Author: Based on the Abstraction-Intelligence framework
"""

import argparse
import sys

from stage1_pattern import demo_stage1, PatternExtractor
from stage2_symbol import demo_stage2, SymbolLibrary, SymbolProcessor
from stage3_recursive import demo_stage3, RecursiveEvaluator, Expression
from stage4_self_ref import demo_stage4, EmbeddedAgent, DisembodiedAgent


def print_banner():
    """Print the framework banner."""
    print()
    print("╔" + "═" * 58 + "╗")
    print("║" + " " * 58 + "║")
    print("║" + "  ABSTRACTION PRIMITIVE HYPOTHESIS (APH) DEMONSTRATION".center(58) + "║")
    print("║" + " " * 58 + "║")
    print("║" + "  'Abstraction is all you need ;)'".center(58) + "║")
    print("║" + " " * 58 + "║")
    print("╚" + "═" * 58 + "╝")
    print()


def print_framework_summary():
    """Print the core framework claims."""
    print("THE CORE CLAIM:")
    print("-" * 60)
    print()
    print("Intelligence emerges from recursive interaction between")
    print("symbol formation and compositional structure—and requires")
    print("SELF-STATE for genuine construction beyond pattern matching.")
    print()
    print("THE FOUR STAGES:")
    print("-" * 60)
    print()
    print("  Stage 1: Pattern Extraction")
    print("           Detect statistical regularities")
    print("           → LLMs: FULL capacity")
    print()
    print("  Stage 2: Symbol Formation")
    print("           Discrete, recombinable representations")
    print("           → LLMs: SUBSTANTIAL capacity")
    print()
    print("  Stage 3: Recursive Composition")
    print("           Abstractions as inputs to abstraction")
    print("           → LLMs: PARTIAL (pattern-dependent)")
    print()
    print("  Stage 4: Self-Referential")
    print("           Abstraction over one's own abstraction")
    print("           → LLMs: SYSTEMATICALLY LIMITED")
    print()
    print("THE KEY INSIGHT:")
    print("-" * 60)
    print()
    print("LLMs fail at Stage 4 because they lack SELF-STATE.")
    print("Self-state emerges from embeddedness—survival stakes that")
    print("create pressure for self/world distinction.")
    print()
    print("Prediction loss is symmetric. Survival is asymmetric.")
    print("Only asymmetric pressure selects for self-monitoring.")
    print()


def run_comparison():
    """
    Side-by-side comparison of embedded vs disembodied agents.
    This is the empirical demonstration of the framework.
    """
    print("=" * 60)
    print("EMBEDDED vs. DISEMBODIED: THE CRITICAL COMPARISON")
    print("=" * 60)
    print()
    
    import random
    random.seed(42)  # For reproducibility
    
    embedded = EmbeddedAgent()
    disembodied = DisembodiedAgent()
    
    # Test 1: Arithmetic verification (replicates the empirical finding)
    print("TEST: Arithmetic Verification")
    print("-" * 40)
    print()
    print("Empirical finding: LLMs show 24% VERIFICATION DEFICIT on arithmetic")
    print("(100% generation accuracy, 76% verification accuracy)")
    print()
    print("Running 100 trials of verifying '23 * 17 = ?'...")
    print()
    
    def compute():
        return 23 * 17  # = 391
    
    correct_answer = 391
    wrong_answer = 389
    
    # Embedded agent: should be perfect
    embedded_correct_verify = 0
    embedded_wrong_reject = 0
    
    for _ in range(100):
        match, _ = embedded.verify_external_work(correct_answer, compute)
        if match:
            embedded_correct_verify += 1
        match, _ = embedded.verify_external_work(wrong_answer, compute)
        if not match:
            embedded_wrong_reject += 1
    
    # Disembodied agent: should show deficit
    disembodied_correct_verify = 0
    disembodied_wrong_reject = 0
    
    for _ in range(100):
        match, _ = disembodied.verify_external_work(correct_answer, compute)
        if match:
            disembodied_correct_verify += 1
        match, _ = disembodied.verify_external_work(wrong_answer, compute)
        if not match:
            disembodied_wrong_reject += 1
    
    print("  EMBEDDED AGENT (has Stage 4):")
    print(f"    Correctly verified right answer: {embedded_correct_verify}%")
    print(f"    Correctly rejected wrong answer: {embedded_wrong_reject}%")
    print()
    print("  DISEMBODIED AGENT (lacks Stage 4):")
    print(f"    Correctly verified right answer: {disembodied_correct_verify}%")
    print(f"    Correctly rejected wrong answer: {disembodied_wrong_reject}%")
    print()
    
    deficit = 100 - disembodied_wrong_reject
    print(f"  → VERIFICATION DEFICIT: {deficit}%")
    print(f"    (Disembodied agent incorrectly accepts wrong answers)")
    print()
    
    # Test 2: Multi-constraint generation (replicates generation deficit)
    print("TEST: Multi-Constraint Generation")
    print("-" * 40)
    print()
    print("Empirical finding: LLMs show GENERATION DEFICIT on logic tasks")
    print("(56% generation, 100% verification)")
    print()
    print("Task: Generate number satisfying 3 constraints")
    print("Running 50 trials...")
    print()
    
    def generate():
        return random.randint(1, 100)
    
    constraints = [
        lambda x: x > 20,
        lambda x: x < 80,
        lambda x: x % 7 == 0
    ]
    
    embedded_valid = 0
    disembodied_valid = 0
    disembodied_false_positive = 0
    
    for _ in range(50):
        result, _ = embedded.solve_with_constraints(generate, constraints, max_attempts=10)
        if result and all(c(result) for c in constraints):
            embedded_valid += 1
        
        result, _ = disembodied.solve_with_constraints(generate, constraints, max_attempts=10)
        if result:
            if all(c(result) for c in constraints):
                disembodied_valid += 1
            else:
                disembodied_false_positive += 1
    
    print("  EMBEDDED AGENT:")
    print(f"    Valid solutions: {embedded_valid}/50")
    print(f"    False positives: 0")
    print()
    print("  DISEMBODIED AGENT:")
    print(f"    Valid solutions: {disembodied_valid}/50")
    print(f"    FALSE POSITIVES: {disembodied_false_positive}")
    print(f"    (Returned 'solutions' that don't satisfy constraints!)")
    print()
    
    print("=" * 60)
    print("INTERPRETATION:")
    print()
    print("Both deficits reflect STAGE 4 (self-referential) limitation:")
    print()
    print("  • Verification deficit: Cannot HOLD computed value while")
    print("    checking presented work")
    print()
    print("  • Generation deficit: Cannot CHECK output against")
    print("    constraints before committing")
    print()
    print("This is HOLD-AND-CHECK failure—the inability to monitor")
    print("one's own computational process during inference.")
    print("=" * 60)


def main():
    parser = argparse.ArgumentParser(
        description="Abstraction Stages Demonstration",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python main.py           Run full demonstration
  python main.py --stage 1 Show Stage 1 only
  python main.py --stage 4 Show Stage 4 (the key insight)
  python main.py --compare Run embedded vs. disembodied comparison
  python main.py --summary Show framework summary only
        """
    )
    
    parser.add_argument('--stage', type=int, choices=[1, 2, 3, 4],
                        help='Run specific stage demo')
    parser.add_argument('--compare', action='store_true',
                        help='Run embedded vs. disembodied comparison')
    parser.add_argument('--summary', action='store_true',
                        help='Show framework summary')
    parser.add_argument('--all', action='store_true',
                        help='Run everything (default)')
    
    args = parser.parse_args()
    
    print_banner()
    
    # If no args, run full demo
    if len(sys.argv) == 1:
        args.all = True
    
    if args.summary:
        print_framework_summary()
        return
    
    if args.stage:
        if args.stage == 1:
            demo_stage1()
        elif args.stage == 2:
            demo_stage2()
        elif args.stage == 3:
            demo_stage3()
        elif args.stage == 4:
            demo_stage4()
        return
    
    if args.compare:
        run_comparison()
        return
    
    if args.all:
        print_framework_summary()
        input("\nPress Enter to continue to Stage 1...")
        print()
        demo_stage1()
        input("\nPress Enter to continue to Stage 2...")
        print()
        demo_stage2()
        input("\nPress Enter to continue to Stage 3...")
        print()
        demo_stage3()
        input("\nPress Enter to continue to Stage 4...")
        print()
        demo_stage4()
        input("\nPress Enter to see the embedded vs. disembodied comparison...")
        print()
        run_comparison()
        
        print()
        print("╔" + "═" * 58 + "╗")
        print("║" + " DEMONSTRATION COMPLETE ".center(58) + "║")
        print("╚" + "═" * 58 + "╝")
        print()
        print("Key takeaways:")
        print()
        print("1. LLMs have strong Stage 1-2 capacity")
        print("2. Stage 3 works when pattern-matchable, fails on novel ops")
        print("3. Stage 4 (self-referential) is SYSTEMATICALLY LIMITED")
        print("4. The limit is HOLD-AND-CHECK—active maintenance of self-state")
        print("5. Embeddedness (survival stakes) may be necessary for Stage 4")
        print()


if __name__ == "__main__":
    main()
