"""
Stage 1: Pattern Extraction

The foundation of abstraction. Detects statistical regularities
without forming discrete symbols—pure compression and prediction.

This is what ALL neural networks do well. It's necessary but not
sufficient for intelligence.
"""

from collections import Counter
from typing import List, Tuple, Optional, Any


class PatternExtractor:
    """
    Stage 1 processor: finds regularities in sequences.
    
    No symbols yet—just statistical patterns.
    """
    
    def __init__(self):
        self.observed_patterns = {}
        self.n_gram_counts = {}
    
    def observe(self, sequence: List[Any]) -> None:
        """Learn patterns from a sequence."""
        # Build n-gram statistics (n=1,2,3)
        for n in range(1, 4):
            if n not in self.n_gram_counts:
                self.n_gram_counts[n] = Counter()
            
            for i in range(len(sequence) - n + 1):
                gram = tuple(sequence[i:i+n])
                self.n_gram_counts[n][gram] += 1
        
        # Detect repeating subsequences
        self._detect_repetition(sequence)
    
    def _detect_repetition(self, sequence: List[Any]) -> None:
        """Find repeating patterns of various lengths."""
        for pattern_len in range(1, len(sequence) // 2 + 1):
            pattern = tuple(sequence[:pattern_len])
            
            # Check if this pattern repeats
            repeats = 0
            for i in range(0, len(sequence) - pattern_len + 1, pattern_len):
                if tuple(sequence[i:i+pattern_len]) == pattern:
                    repeats += 1
                else:
                    break
            
            if repeats >= 2:
                key = f"repeat_{pattern_len}"
                if key not in self.observed_patterns:
                    self.observed_patterns[key] = []
                self.observed_patterns[key].append({
                    'pattern': pattern,
                    'repeats': repeats
                })
    
    def predict_next(self, sequence: List[Any]) -> Tuple[Any, float]:
        """
        Predict next element based on learned patterns.
        Returns (prediction, confidence).
        
        This is pure pattern matching—no understanding.
        """
        if not self.n_gram_counts:
            return None, 0.0
        
        # Try longest matching context first
        for n in range(3, 0, -1):
            if n not in self.n_gram_counts:
                continue
            if len(sequence) < n - 1:
                continue
                
            context = tuple(sequence[-(n-1):]) if n > 1 else ()
            
            # Find all n-grams starting with this context
            candidates = {}
            for gram, count in self.n_gram_counts[n].items():
                if n == 1 or gram[:-1] == context:
                    next_item = gram[-1] if n > 1 else gram[0]
                    candidates[next_item] = candidates.get(next_item, 0) + count
            
            if candidates:
                total = sum(candidates.values())
                best = max(candidates, key=candidates.get)
                confidence = candidates[best] / total
                return best, confidence
        
        return None, 0.0
    
    def detect_pattern_type(self, sequence: List[Any]) -> dict:
        """
        Identify what kind of pattern this sequence exhibits.
        
        Returns a description of detected regularities.
        """
        result = {
            'is_constant': False,
            'is_alternating': False,
            'is_arithmetic': False,
            'is_repeating': False,
            'period': None,
            'description': 'unknown'
        }
        
        if len(sequence) < 2:
            return result
        
        # Check constant
        if len(set(sequence)) == 1:
            result['is_constant'] = True
            result['description'] = f"constant: {sequence[0]}"
            return result
        
        # Check alternating (period 2)
        if len(set(sequence)) == 2:
            is_alt = all(sequence[i] == sequence[i % 2] for i in range(len(sequence)))
            if is_alt:
                result['is_alternating'] = True
                result['period'] = 2
                result['description'] = f"alternating: {sequence[0]}, {sequence[1]}"
                return result
        
        # Check arithmetic progression (for numbers)
        if all(isinstance(x, (int, float)) for x in sequence):
            diffs = [sequence[i+1] - sequence[i] for i in range(len(sequence)-1)]
            if len(set(diffs)) == 1:
                result['is_arithmetic'] = True
                result['description'] = f"arithmetic: start={sequence[0]}, step={diffs[0]}"
                return result
        
        # Check repeating pattern
        for period in range(1, len(sequence) // 2 + 1):
            is_repeating = True
            for i in range(len(sequence)):
                if sequence[i] != sequence[i % period]:
                    is_repeating = False
                    break
            if is_repeating:
                result['is_repeating'] = True
                result['period'] = period
                result['description'] = f"repeating: {sequence[:period]} with period {period}"
                return result
        
        result['description'] = "irregular or complex pattern"
        return result


# === DEMONSTRATION ===

def demo_stage1():
    """Show Stage 1 pattern extraction in action."""
    
    print("=" * 60)
    print("STAGE 1: PATTERN EXTRACTION")
    print("=" * 60)
    print()
    print("Stage 1 finds statistical regularities. It compresses and")
    print("predicts, but doesn't form recombinable symbols.")
    print()
    
    extractor = PatternExtractor()
    
    # Demo 1: Learn from examples
    print("-" * 40)
    print("Learning from sequences...")
    print("-" * 40)
    
    training = [
        [1, 2, 1, 2, 1, 2],
        [1, 2, 1, 2, 1, 2, 1, 2],
        ['a', 'b', 'a', 'b', 'a'],
    ]
    
    for seq in training:
        extractor.observe(seq)
        print(f"  Observed: {seq}")
    
    print()
    
    # Demo 2: Pattern detection
    print("-" * 40)
    print("Pattern Detection")
    print("-" * 40)
    
    test_sequences = [
        [1, 1, 1, 1],
        [1, 2, 1, 2],
        [1, 3, 5, 7],
        [1, 2, 3, 1, 2, 3],
        ['x', 'y', 'z'],
    ]
    
    for seq in test_sequences:
        pattern = extractor.detect_pattern_type(seq)
        print(f"  {seq}")
        print(f"    → {pattern['description']}")
    
    print()
    
    # Demo 3: Prediction
    print("-" * 40)
    print("Next-Element Prediction")
    print("-" * 40)
    
    test_contexts = [
        [1, 2, 1],
        [1, 2],
        ['a', 'b', 'a'],
    ]
    
    for ctx in test_contexts:
        pred, conf = extractor.predict_next(ctx)
        print(f"  {ctx} → next: {pred} (confidence: {conf:.1%})")
    
    print()
    print("=" * 60)
    print("KEY INSIGHT: Stage 1 finds patterns but can't recombine them.")
    print("It doesn't know that [1,2,1,2] and [a,b,a,b] share structure.")
    print("That requires Stage 2: Symbol Formation.")
    print("=" * 60)


if __name__ == "__main__":
    demo_stage1()
