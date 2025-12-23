"""
Stage 4: Self-Referential Processing

The capacity to abstract over one's OWN abstractions.
This enables metacognition, verification, and hold-and-check.

THE CORE CLAIM: LLMs systematically lack Stage 4.

Evidence:
- Verification deficits: Cannot hold computed value while checking presented work
- Generation deficits: Cannot check output against constraints before committing
- Miscalibration: Cannot accurately assess confidence in own outputs

This is NOT about attention or memory retrieval.
This is about ACTIVE MAINTENANCE—holding a value in working memory
while performing operations on/with it.
"""

from typing import List, Dict, Any, Tuple, Optional, Callable
from dataclasses import dataclass, field
from stage3_recursive import Expression, RecursiveEvaluator
import random


@dataclass
class SelfState:
    """
    Persistent self-state for hold-and-check operations.
    
    This is what embedded agents have and LLMs lack:
    - A working memory with active maintenance
    - The ability to hold a value while checking it
    - Metacognitive access to confidence/uncertainty
    """
    held_value: Any = None
    held_purpose: str = ""
    confidence: float = 1.0
    check_history: List[Tuple[str, bool]] = field(default_factory=list)
    
    def hold(self, value: Any, purpose: str):
        """Actively hold a value for a specific purpose."""
        self.held_value = value
        self.held_purpose = purpose
    
    def check_against(self, comparand: Any, check_type: str) -> bool:
        """
        The core hold-and-check operation.
        Compare held value against something while maintaining both.
        """
        result = self.held_value == comparand
        self.check_history.append((check_type, result))
        return result
    
    def release(self) -> Any:
        """Release the held value."""
        val = self.held_value
        self.held_value = None
        self.held_purpose = ""
        return val
    
    def update_confidence(self, factor: float):
        """Metacognitive update of confidence."""
        self.confidence *= factor
        self.confidence = max(0.0, min(1.0, self.confidence))


class EmbeddedAgent:
    """
    An agent WITH Stage 4 capacity.
    
    Has persistent self-state, can do hold-and-check,
    can verify its own outputs before committing.
    """
    
    def __init__(self):
        self.evaluator = RecursiveEvaluator()
        self.self_state = SelfState()
    
    def generate_and_verify(self, 
                            task: Callable, 
                            verification: Callable) -> Tuple[Any, bool, float]:
        """
        Generate an answer and verify it BEFORE returning.
        
        This is what LLMs can't reliably do—they generate,
        then verification is a separate, unconnected operation.
        """
        # Generate
        answer = task()
        
        # HOLD the answer in self-state
        self.self_state.hold(answer, "verification")
        
        # Run verification while holding the answer
        is_valid = verification(self.self_state.held_value)
        
        # Update confidence based on verification
        if is_valid:
            self.self_state.update_confidence(1.0)
        else:
            self.self_state.update_confidence(0.5)
        
        confidence = self.self_state.confidence
        
        # Release and return
        self.self_state.release()
        
        return answer, is_valid, confidence
    
    def verify_external_work(self, 
                             claimed_answer: Any, 
                             recompute: Callable) -> Tuple[bool, Any]:
        """
        Verify someone else's work.
        
        Hold-and-check: compute the answer ourselves,
        hold it, then compare against claimed answer.
        """
        # Compute our own answer
        our_answer = recompute()
        
        # HOLD our answer
        self.self_state.hold(our_answer, "comparison")
        
        # Compare against claimed (while still holding ours)
        matches = self.self_state.check_against(claimed_answer, "external_verification")
        
        # Release
        self.self_state.release()
        
        return matches, our_answer
    
    def solve_with_constraints(self, 
                                generate: Callable,
                                constraints: List[Callable],
                                max_attempts: int = 5) -> Tuple[Optional[Any], int]:
        """
        Generate solutions until one satisfies all constraints.
        
        Each attempt: generate → hold → check all constraints → accept/reject
        """
        for attempt in range(max_attempts):
            candidate = generate()
            
            # Hold the candidate
            self.self_state.hold(candidate, "constraint_checking")
            
            # Check each constraint while holding
            all_satisfied = True
            for constraint in constraints:
                if not constraint(self.self_state.held_value):
                    all_satisfied = False
                    break
            
            # Release
            self.self_state.release()
            
            if all_satisfied:
                return candidate, attempt + 1
        
        return None, max_attempts


class DisembodiedAgent:
    """
    An agent WITHOUT Stage 4 capacity (simulating LLM behavior).
    
    Can generate and can "verify" but cannot do genuine hold-and-check.
    Verification is disconnected from generation—separate operations
    that don't share active working memory.
    """
    
    def __init__(self):
        self.evaluator = RecursiveEvaluator()
        # NO self_state!
    
    def generate_and_verify(self, 
                            task: Callable, 
                            verification: Callable) -> Tuple[Any, bool, float]:
        """
        Generate, then verify—but without hold-and-check.
        
        The verification is a SEPARATE call that doesn't maintain
        the generated answer in working memory. This leads to
        the characteristic LLM failure modes.
        """
        # Generate
        answer = task()
        
        # "Verify"—but this is a separate operation
        # We have to re-access the answer, not hold it
        # This simulates re-reading from context, not active maintenance
        
        # SIMULATE: Sometimes verification "drifts" from the actual answer
        # because there's no active hold
        if random.random() < 0.2:  # 20% chance of drift
            # Verification operates on corrupted version
            corrupted = self._corrupt(answer)
            is_valid = verification(corrupted)
        else:
            is_valid = verification(answer)
        
        # Confidence is not metacognitive—it's pattern-matched
        confidence = 0.9  # Overconfident, as LLMs tend to be
        
        return answer, is_valid, confidence
    
    def verify_external_work(self, 
                             claimed_answer: Any, 
                             recompute: Callable) -> Tuple[bool, Any]:
        """
        Verify external work WITHOUT hold-and-check.
        
        This is where the "verification deficit" shows up:
        we compute our answer, but can't reliably compare
        because we can't HOLD while comparing.
        """
        # Compute our answer
        our_answer = recompute()
        
        # But now we need to compare...
        # Without hold-and-check, there's slippage
        
        if random.random() < 0.25:  # 25% chance of comparison error
            # We "forget" our answer and just accept the claimed one
            return True, our_answer
        
        return our_answer == claimed_answer, our_answer
    
    def solve_with_constraints(self, 
                                generate: Callable,
                                constraints: List[Callable],
                                max_attempts: int = 5) -> Tuple[Optional[Any], int]:
        """
        Generate with constraints, but without hold-and-check.
        
        This is the "generation deficit" case: we generate something,
        but can't reliably check it against constraints before committing.
        """
        for attempt in range(max_attempts):
            candidate = generate()
            
            # Check constraints—but each check is separate
            # No persistent hold across checks
            all_satisfied = True
            
            for i, constraint in enumerate(constraints):
                # SIMULATE: later constraints may check a drifted version
                if i > 0 and random.random() < 0.15:
                    # Lost track of original candidate
                    check_target = self._corrupt(candidate)
                else:
                    check_target = candidate
                
                if not constraint(check_target):
                    all_satisfied = False
                    break
            
            if all_satisfied:
                return candidate, attempt + 1
        
        return None, max_attempts
    
    def _corrupt(self, value: Any) -> Any:
        """Simulate drift/corruption from lack of active hold."""
        if isinstance(value, int):
            return value + random.choice([-1, 1])
        if isinstance(value, list):
            if len(value) > 0:
                idx = random.randint(0, len(value) - 1)
                new_list = value.copy()
                if isinstance(new_list[idx], int):
                    new_list[idx] += random.choice([-1, 1])
                return new_list
        return value


# === DEMONSTRATION ===

def demo_stage4():
    """Show the critical Stage 4 difference."""
    
    print("=" * 60)
    print("STAGE 4: SELF-REFERENTIAL PROCESSING")
    print("=" * 60)
    print()
    print("The capacity to hold-and-check: maintain a value while")
    print("performing operations on or with it.")
    print()
    print("This is what distinguishes embedded agents from LLMs.")
    print()
    
    embedded = EmbeddedAgent()
    disembodied = DisembodiedAgent()
    
    # Demo 1: Verification of external work
    print("-" * 40)
    print("TEST 1: Verify External Work")
    print("-" * 40)
    print()
    print("Task: Check if 17 * 24 = 408")
    print()
    
    def compute_17_times_24():
        return 17 * 24  # = 408
    
    # Correct answer
    print("Claimed answer: 408 (correct)")
    
    embedded_match, embedded_answer = embedded.verify_external_work(408, compute_17_times_24)
    print(f"  Embedded agent: match={embedded_match}, computed={embedded_answer}")
    
    # Run disembodied multiple times to show variance
    disembodied_results = []
    for _ in range(10):
        match, _ = disembodied.verify_external_work(408, compute_17_times_24)
        disembodied_results.append(match)
    
    print(f"  Disembodied (10 runs): {sum(disembodied_results)}/10 correct verifications")
    print()
    
    # Wrong answer
    print("Claimed answer: 410 (WRONG)")
    
    embedded_match, embedded_answer = embedded.verify_external_work(410, compute_17_times_24)
    print(f"  Embedded agent: match={embedded_match}, computed={embedded_answer}")
    
    disembodied_results = []
    for _ in range(10):
        match, _ = disembodied.verify_external_work(410, compute_17_times_24)
        disembodied_results.append(match)
    
    print(f"  Disembodied (10 runs): {sum(disembodied_results)}/10 INCORRECTLY accepted")
    print()
    print("  → Disembodied agent shows VERIFICATION DEFICIT")
    print("    (Cannot reliably hold computed answer while comparing)")
    
    print()
    
    # Demo 2: Generation with constraints
    print("-" * 40)
    print("TEST 2: Generate with Multi-Constraint Check")
    print("-" * 40)
    print()
    print("Task: Generate a number that is:")
    print("  - Greater than 10")
    print("  - Less than 20")
    print("  - Divisible by 3")
    print()
    
    def generate_random():
        return random.randint(1, 30)
    
    constraints = [
        lambda x: x > 10,
        lambda x: x < 20,
        lambda x: x % 3 == 0
    ]
    
    # Run multiple trials
    embedded_successes = 0
    disembodied_successes = 0
    disembodied_wrong = 0
    
    for _ in range(20):
        # Embedded
        result, _ = embedded.solve_with_constraints(generate_random, constraints)
        if result is not None:
            # Verify it actually meets constraints
            if all(c(result) for c in constraints):
                embedded_successes += 1
        
        # Disembodied  
        result, _ = disembodied.solve_with_constraints(generate_random, constraints)
        if result is not None:
            if all(c(result) for c in constraints):
                disembodied_successes += 1
            else:
                disembodied_wrong += 1  # Returned answer that doesn't actually satisfy!
    
    print(f"  Embedded: {embedded_successes}/20 correct solutions")
    print(f"  Disembodied: {disembodied_successes}/20 correct, {disembodied_wrong} FALSE POSITIVES")
    print()
    print("  → Disembodied agent shows GENERATION DEFICIT")
    print("    (Cannot reliably check constraints before committing)")
    
    print()
    
    # Demo 3: The self-state difference
    print("-" * 40)
    print("THE SELF-STATE DIFFERENCE")
    print("-" * 40)
    print()
    print("Embedded agent has SelfState with:")
    print("  - held_value: actively maintained in working memory")
    print("  - check_against(): compare while holding")
    print("  - confidence: metacognitive self-assessment")
    print()
    print("Disembodied agent has NONE of this.")
    print("Each operation is independent—no persistent hold.")
    print()
    
    # Show the self-state in action
    embedded.self_state.hold(42, "demonstration")
    print(f"Embedded holds: {embedded.self_state.held_value}")
    print(f"  Purpose: {embedded.self_state.held_purpose}")
    print(f"  Check against 42: {embedded.self_state.check_against(42, 'demo')}")
    print(f"  Check against 99: {embedded.self_state.check_against(99, 'demo')}")
    print(f"  Check history: {embedded.self_state.check_history}")
    embedded.self_state.release()
    
    print()
    print("=" * 60)
    print("KEY INSIGHT:")
    print()
    print("The hold-and-check capacity requires SELF-STATE—")
    print("a persistent architecture for maintaining values")
    print("while operating on them.")
    print()
    print("LLMs lack this because prediction loss doesn't")
    print("select for it. Only survival stakes (embeddedness)")
    print("create the asymmetric pressure for self/world")
    print("distinction that gives rise to self-state.")
    print("=" * 60)


if __name__ == "__main__":
    demo_stage4()
