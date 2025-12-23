"""
Stage 2: Symbol Formation

The critical transition: patterns become discrete, recombinable symbols.
This enables compositional generalization—using known components in 
novel combinations.

Key distinction from Stage 1:
- Stage 1: [1,2,1,2] and [a,b,a,b] are separate patterns
- Stage 2: Both instantiate ALTERNATING(x, y)—a recombinable symbol
"""

from typing import List, Dict, Any, Tuple, Optional, Callable
from dataclasses import dataclass
from stage1_pattern import PatternExtractor


@dataclass
class Symbol:
    """
    A discrete, recombinable representation.
    
    Symbols have:
    - A name (the abstraction)
    - Parameters (slots that can be filled)
    - A grounding (how to instantiate it)
    """
    name: str
    parameters: Tuple[str, ...]
    generator: Callable  # Takes params, returns sequence
    
    def instantiate(self, *args) -> List[Any]:
        """Fill the slots and generate a concrete sequence."""
        if len(args) != len(self.parameters):
            raise ValueError(f"{self.name} requires {len(self.parameters)} args, got {len(args)}")
        return self.generator(*args)
    
    def __repr__(self):
        params = ", ".join(self.parameters)
        return f"Symbol({self.name}({params}))"


class SymbolLibrary:
    """
    Stage 2 processor: forms and manages recombinable symbols.
    
    Can recognize when a pattern matches a known symbol,
    and can instantiate symbols with novel arguments.
    """
    
    def __init__(self):
        self.symbols: Dict[str, Symbol] = {}
        self.pattern_extractor = PatternExtractor()
        self._init_base_symbols()
    
    def _init_base_symbols(self):
        """Create foundational symbols."""
        
        # CONSTANT(x, n): repeat x, n times
        self.symbols['CONSTANT'] = Symbol(
            name='CONSTANT',
            parameters=('x', 'n'),
            generator=lambda x, n: [x] * n
        )
        
        # ALTERNATE(a, b, n): alternate between a and b, n times total
        self.symbols['ALTERNATE'] = Symbol(
            name='ALTERNATE',
            parameters=('a', 'b', 'n'),
            generator=lambda a, b, n: [a if i % 2 == 0 else b for i in range(n)]
        )
        
        # ARITHMETIC(start, step, n): arithmetic sequence
        self.symbols['ARITHMETIC'] = Symbol(
            name='ARITHMETIC',
            parameters=('start', 'step', 'n'),
            generator=lambda start, step, n: [start + i * step for i in range(n)]
        )
        
        # REPEAT(pattern, n): repeat a pattern n times
        self.symbols['REPEAT'] = Symbol(
            name='REPEAT',
            parameters=('pattern', 'n'),
            generator=lambda pattern, n: list(pattern) * n
        )
        
        # CONCAT(a, b): concatenate two sequences
        self.symbols['CONCAT'] = Symbol(
            name='CONCAT',
            parameters=('seq_a', 'seq_b'),
            generator=lambda a, b: list(a) + list(b)
        )
    
    def recognize(self, sequence: List[Any]) -> Optional[Tuple[str, Dict]]:
        """
        Given a sequence, recognize which symbol generated it.
        Returns (symbol_name, {param: value}) or None.
        
        This is the inverse of instantiation—abstraction from concrete.
        """
        if len(sequence) == 0:
            return None
        
        # Check CONSTANT
        if len(set(sequence)) == 1:
            return ('CONSTANT', {'x': sequence[0], 'n': len(sequence)})
        
        # Check ALTERNATE
        if len(sequence) >= 2:
            a, b = sequence[0], sequence[1]
            expected = [a if i % 2 == 0 else b for i in range(len(sequence))]
            if sequence == expected:
                return ('ALTERNATE', {'a': a, 'b': b, 'n': len(sequence)})
        
        # Check ARITHMETIC (for numeric sequences)
        if all(isinstance(x, (int, float)) for x in sequence) and len(sequence) >= 2:
            diffs = [sequence[i+1] - sequence[i] for i in range(len(sequence)-1)]
            if len(set(diffs)) == 1:
                return ('ARITHMETIC', {'start': sequence[0], 'step': diffs[0], 'n': len(sequence)})
        
        # Check REPEAT
        for period in range(1, len(sequence) // 2 + 1):
            if len(sequence) % period == 0:
                pattern = tuple(sequence[:period])
                repeats = len(sequence) // period
                expected = list(pattern) * repeats
                if sequence == expected:
                    return ('REPEAT', {'pattern': pattern, 'n': repeats})
        
        return None
    
    def instantiate(self, symbol_name: str, **kwargs) -> List[Any]:
        """Create a sequence from a symbol and parameters."""
        if symbol_name not in self.symbols:
            raise ValueError(f"Unknown symbol: {symbol_name}")
        
        symbol = self.symbols[symbol_name]
        args = [kwargs[p] for p in symbol.parameters]
        return symbol.instantiate(*args)
    
    def compose_type_a(self, seq1: List[Any], seq2: List[Any]) -> List[Any]:
        """
        Type A composition: Concatenation
        Simple juxtaposition: A + B → AB
        """
        return seq1 + seq2
    
    def compose_type_b(self, 
                       structure: str, 
                       fillers: Dict[str, Any]) -> List[Any]:
        """
        Type B composition: Role-filler
        Structure with slots: R(x) where x is filled by filler
        
        Example: AGENT(dog) + ACTION(chase) + PATIENT(cat)
        """
        # For this demo, we'll use a simple template system
        if structure not in self.symbols:
            raise ValueError(f"Unknown structure: {structure}")
        
        return self.instantiate(structure, **fillers)


class SymbolProcessor:
    """
    Higher-level Stage 2 operations.
    
    Demonstrates compositional generalization:
    using known symbols in novel combinations.
    """
    
    def __init__(self):
        self.library = SymbolLibrary()
    
    def novel_combination(self, 
                          symbol_name: str, 
                          novel_args: Dict) -> List[Any]:
        """
        The key test: can we use a known symbol with never-seen arguments?
        
        If we learned ALTERNATE from (1,2) and (a,b), can we do ALTERNATE(🌟,🌙)?
        Stage 2 says yes—the symbol is abstract over its fillers.
        """
        return self.library.instantiate(symbol_name, **novel_args)
    
    def structural_analogy(self, 
                           source_seq: List[Any], 
                           target_elements: Dict[str, Any]) -> Optional[List[Any]]:
        """
        Given a source sequence, extract its structure and apply to new elements.
        
        Example:
          source: [1, 2, 1, 2]
          target_elements: {'a': 'x', 'b': 'y'}
          result: ['x', 'y', 'x', 'y']
        
        This is a limited form of analogy—full analogy requires Stage 3.
        """
        recognized = self.library.recognize(source_seq)
        if recognized is None:
            return None
        
        symbol_name, _ = recognized
        return self.library.instantiate(symbol_name, **target_elements)


# === DEMONSTRATION ===

def demo_stage2():
    """Show Stage 2 symbol formation and composition."""
    
    print("=" * 60)
    print("STAGE 2: SYMBOL FORMATION")
    print("=" * 60)
    print()
    print("Stage 2 forms discrete symbols from patterns.")
    print("Crucially: symbols are RECOMBINABLE with novel arguments.")
    print()
    
    lib = SymbolLibrary()
    proc = SymbolProcessor()
    
    # Demo 1: Recognition (concrete → abstract)
    print("-" * 40)
    print("Recognition: Sequence → Symbol")
    print("-" * 40)
    
    test_sequences = [
        [5, 5, 5, 5],
        [1, 2, 1, 2, 1, 2],
        [10, 20, 30, 40],
        ['a', 'b', 'c', 'a', 'b', 'c'],
    ]
    
    for seq in test_sequences:
        result = lib.recognize(seq)
        if result:
            name, params = result
            print(f"  {seq}")
            print(f"    → {name}({params})")
        else:
            print(f"  {seq} → (not recognized)")
    
    print()
    
    # Demo 2: Instantiation (abstract → concrete)
    print("-" * 40)
    print("Instantiation: Symbol → Sequence")
    print("-" * 40)
    
    examples = [
        ('CONSTANT', {'x': '★', 'n': 4}),
        ('ALTERNATE', {'a': '🌙', 'b': '☀️', 'n': 6}),
        ('ARITHMETIC', {'start': 100, 'step': -10, 'n': 5}),
    ]
    
    for symbol_name, params in examples:
        result = lib.instantiate(symbol_name, **params)
        print(f"  {symbol_name}({params})")
        print(f"    → {result}")
    
    print()
    
    # Demo 3: Novel combination (the key test!)
    print("-" * 40)
    print("CRITICAL TEST: Novel Combinations")
    print("-" * 40)
    print()
    print("If we learned ALTERNATE from (1,2) examples...")
    print("Can we do ALTERNATE with never-seen arguments?")
    print()
    
    novel_result = proc.novel_combination(
        'ALTERNATE', 
        {'a': 'NEVER', 'b': 'SEEN', 'n': 4}
    )
    print(f"  ALTERNATE(NEVER, SEEN, 4) = {novel_result}")
    print()
    print("  ✓ YES! The symbol generalizes beyond training examples.")
    print("  This is compositional generalization—Stage 2's key capacity.")
    
    print()
    
    # Demo 4: Type A and B composition
    print("-" * 40)
    print("Composition Types A & B")
    print("-" * 40)
    
    seq1 = lib.instantiate('CONSTANT', x='A', n=3)
    seq2 = lib.instantiate('CONSTANT', x='B', n=3)
    concat = lib.compose_type_a(seq1, seq2)
    print(f"  Type A (concat): {seq1} + {seq2} = {concat}")
    
    role_filled = lib.compose_type_b('ALTERNATE', {'a': 'SUBJ', 'b': 'PRED', 'n': 4})
    print(f"  Type B (role-filler): ALTERNATE(SUBJ, PRED, 4) = {role_filled}")
    
    print()
    print("=" * 60)
    print("KEY INSIGHT: Stage 2 enables novel combinations of known parts.")
    print("But it can't yet do recursive composition—applying abstraction")
    print("to the outputs of abstraction. That requires Stage 3.")
    print("=" * 60)


if __name__ == "__main__":
    demo_stage2()
