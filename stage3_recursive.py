"""
Stage 3: Recursive Composition

Abstractions become inputs to other abstractions.
This enables hierarchical depth, nested structures, and analogy.

Key distinction from Stage 2:
- Stage 2: ALTERNATE(a, b) where a,b are concrete elements
- Stage 3: ALTERNATE(ARITHMETIC(1,1,3), CONSTANT(0,3)) 
           → [[1,2,3], [0,0,0], [1,2,3], [0,0,0]]

Stage 3 is where LLMs start to show cracks—they can do it when
pattern-matchable, but fail on genuinely novel recursive operations.
"""

from typing import List, Dict, Any, Tuple, Optional, Union, Callable
from dataclasses import dataclass
from stage2_symbol import SymbolLibrary, Symbol


@dataclass
class Expression:
    """
    A recursive expression tree.
    
    Can be:
    - A literal value
    - A symbol application with arguments (which are themselves expressions)
    """
    def __init__(self, value: Any = None, symbol: str = None, args: List['Expression'] = None):
        self.value = value  # For literals
        self.symbol = symbol  # For symbol applications
        self.args = args or []  # Arguments (which are expressions)
    
    @property
    def is_literal(self) -> bool:
        return self.symbol is None
    
    def depth(self) -> int:
        """How deeply nested is this expression?"""
        if self.is_literal:
            return 0
        if not self.args:
            return 1
        return 1 + max(arg.depth() for arg in self.args)
    
    def __repr__(self):
        if self.is_literal:
            return f"Lit({self.value})"
        args_str = ", ".join(str(a) for a in self.args)
        return f"{self.symbol}({args_str})"


class RecursiveEvaluator:
    """
    Stage 3 processor: evaluates recursive expression trees.
    
    This is where the framework predicts LLM limitations:
    - Pattern-cached recursive operations: succeed
    - Novel operators requiring true recursion: fail
    """
    
    def __init__(self):
        self.library = SymbolLibrary()
        self.operations = self._init_operations()
        self.eval_trace = []  # Track evaluation for debugging
    
    def _init_operations(self) -> Dict[str, Callable]:
        """
        Define recursive operations.
        Some are "pattern-cacheable" (LLMs can learn them).
        Some require genuine recursive evaluation (LLMs fail).
        """
        return {
            # Basic sequence operations
            'CONST': lambda x, n: [x] * n,
            'ALT': lambda a, b, n: [a if i % 2 == 0 else b for i in range(n)],
            'ARITH': lambda start, step, n: [start + i * step for i in range(n)],
            
            # Higher-order: apply operation to each element
            'MAP': lambda fn, seq: [self._apply_fn(fn, x) for x in seq],
            
            # Recursive: flatten nested structure
            'FLATTEN': lambda nested: self._flatten(nested),
            
            # Composition: sequence of operations
            'COMPOSE': lambda f, g, x: self._apply_fn(f, self._apply_fn(g, x)),
            
            # Conditional
            'IF': lambda cond, then_val, else_val: then_val if cond else else_val,
            
            # Novel operator (to test true recursive capacity)
            'INTERLEAVE': lambda seq1, seq2: self._interleave(seq1, seq2),
            
            # The tricky one: evaluate a symbolic expression
            'EVAL': lambda expr: self.evaluate(expr),
        }
    
    def _apply_fn(self, fn_name: str, arg: Any) -> Any:
        """Apply a named function to an argument."""
        simple_fns = {
            'double': lambda x: x * 2,
            'inc': lambda x: x + 1,
            'square': lambda x: x ** 2,
            'negate': lambda x: -x,
        }
        if fn_name in simple_fns:
            return simple_fns[fn_name](arg)
        raise ValueError(f"Unknown function: {fn_name}")
    
    def _flatten(self, nested: Any) -> List:
        """Recursively flatten a nested structure."""
        if not isinstance(nested, (list, tuple)):
            return [nested]
        result = []
        for item in nested:
            result.extend(self._flatten(item))
        return result
    
    def _interleave(self, seq1: List, seq2: List) -> List:
        """Interleave two sequences."""
        result = []
        for a, b in zip(seq1, seq2):
            result.extend([a, b])
        # Handle unequal lengths
        longer = seq1 if len(seq1) > len(seq2) else seq2
        result.extend(longer[min(len(seq1), len(seq2)):])
        return result
    
    def evaluate(self, expr: Expression) -> Any:
        """
        Recursively evaluate an expression tree.
        
        This is genuine recursive evaluation—the kind LLMs struggle with
        when they can't pattern-match to a cached solution.
        """
        self.eval_trace.append(f"Evaluating: {expr}")
        
        if expr.is_literal:
            return expr.value
        
        # Recursively evaluate all arguments first
        evaluated_args = [self.evaluate(arg) for arg in expr.args]
        
        # Apply the operation
        if expr.symbol in self.operations:
            result = self.operations[expr.symbol](*evaluated_args)
            self.eval_trace.append(f"  {expr.symbol}({evaluated_args}) → {result}")
            return result
        
        raise ValueError(f"Unknown symbol: {expr.symbol}")
    
    def clear_trace(self):
        self.eval_trace = []


class AnalogicalMapper:
    """
    Stage 3 capacity: structural analogy.
    
    Given: Structure(A) and elements of B
    Produce: Structure(B)
    
    This is Type D composition in the framework.
    """
    
    def __init__(self):
        self.evaluator = RecursiveEvaluator()
    
    def extract_structure(self, expr: Expression) -> Tuple[str, List[str]]:
        """
        Extract the structural skeleton of an expression.
        Returns (structure_template, [slot_names])
        """
        slots = []
        
        def extract(e: Expression, path: str = "") -> str:
            if e.is_literal:
                slot = f"SLOT_{len(slots)}"
                slots.append(slot)
                return slot
            
            arg_structures = [extract(arg, f"{path}.{i}") for i, arg in enumerate(e.args)]
            return f"{e.symbol}({', '.join(arg_structures)})"
        
        template = extract(expr)
        return template, slots
    
    def apply_structure(self, 
                        source_expr: Expression, 
                        target_values: List[Any]) -> Expression:
        """
        Take structure from source, fill with target values.
        
        Example:
          source: ALT(1, 2, 4) → structure is ALT(_, _, _)
          target: ['a', 'b', 6]
          result: ALT('a', 'b', 6)
        """
        value_iter = iter(target_values)
        
        def rebuild(e: Expression) -> Expression:
            if e.is_literal:
                return Expression(value=next(value_iter))
            
            new_args = [rebuild(arg) for arg in e.args]
            return Expression(symbol=e.symbol, args=new_args)
        
        return rebuild(source_expr)


# === DEMONSTRATION ===

def demo_stage3():
    """Show Stage 3 recursive composition."""
    
    print("=" * 60)
    print("STAGE 3: RECURSIVE COMPOSITION")
    print("=" * 60)
    print()
    print("Stage 3: abstractions as inputs to other abstractions.")
    print("This enables nesting, hierarchy, and structural analogy.")
    print()
    
    evaluator = RecursiveEvaluator()
    mapper = AnalogicalMapper()
    
    # Demo 1: Nested evaluation
    print("-" * 40)
    print("Nested Expression Evaluation")
    print("-" * 40)
    
    # ARITH(1, 1, 3) → [1, 2, 3]
    simple_expr = Expression(
        symbol='ARITH',
        args=[Expression(value=1), Expression(value=1), Expression(value=3)]
    )
    result = evaluator.evaluate(simple_expr)
    print(f"  ARITH(1, 1, 3) = {result}")
    
    # MAP(double, ARITH(1, 1, 3)) → [2, 4, 6]
    nested_expr = Expression(
        symbol='MAP',
        args=[
            Expression(value='double'),
            Expression(
                symbol='ARITH',
                args=[Expression(value=1), Expression(value=1), Expression(value=3)]
            )
        ]
    )
    evaluator.clear_trace()
    result = evaluator.evaluate(nested_expr)
    print(f"  MAP(double, ARITH(1, 1, 3)) = {result}")
    print(f"    Depth: {nested_expr.depth()}")
    
    # Deeper nesting
    deep_expr = Expression(
        symbol='MAP',
        args=[
            Expression(value='inc'),
            Expression(
                symbol='MAP',
                args=[
                    Expression(value='double'),
                    Expression(
                        symbol='ARITH',
                        args=[Expression(value=1), Expression(value=1), Expression(value=4)]
                    )
                ]
            )
        ]
    )
    result = evaluator.evaluate(deep_expr)
    print(f"  MAP(inc, MAP(double, ARITH(1,1,4))) = {result}")
    print(f"    Depth: {deep_expr.depth()}")
    
    print()
    
    # Demo 2: The LLM failure case
    print("-" * 40)
    print("THE LLM FAILURE CASE")
    print("-" * 40)
    print()
    print("LLMs succeed on pattern-cached recursive operations.")
    print("But novel operators requiring true recursion → failure.")
    print()
    
    # This should work (pattern-cacheable)
    standard = Expression(
        symbol='MAP',
        args=[
            Expression(value='double'),
            Expression(
                symbol='CONST',
                args=[Expression(value=5), Expression(value=3)]
            )
        ]
    )
    print(f"  Standard: MAP(double, CONST(5, 3))")
    print(f"    Result: {evaluator.evaluate(standard)}")
    print(f"    LLM: ✓ (pattern-cached)")
    
    # Novel operation requiring true recursion
    print()
    print("  Novel: INTERLEAVE(ARITH(1,1,3), ARITH(10,10,3))")
    novel = Expression(
        symbol='INTERLEAVE',
        args=[
            Expression(
                symbol='ARITH',
                args=[Expression(value=1), Expression(value=1), Expression(value=3)]
            ),
            Expression(
                symbol='ARITH',
                args=[Expression(value=10), Expression(value=10), Expression(value=3)]
            )
        ]
    )
    print(f"    Result: {evaluator.evaluate(novel)}")
    print(f"    LLM: ✗ (no cached pattern—requires true recursive eval)")
    
    print()
    
    # Demo 3: Structural analogy (Type D composition)
    print("-" * 40)
    print("Type D: Structural Analogy")
    print("-" * 40)
    
    source = Expression(
        symbol='ALT',
        args=[Expression(value=1), Expression(value=2), Expression(value=4)]
    )
    
    structure, slots = mapper.extract_structure(source)
    print(f"  Source: ALT(1, 2, 4)")
    print(f"  Structure: {structure}")
    print(f"  Slots: {slots}")
    
    new_expr = mapper.apply_structure(source, ['X', 'Y', 6])
    new_result = evaluator.evaluate(new_expr)
    print(f"  Target values: ['X', 'Y', 6]")
    print(f"  Result: {new_result}")
    print()
    print("  atom:nucleus :: solar_system:?")
    print("  → Extract structure from atom, apply to solar_system")
    
    print()
    print("=" * 60)
    print("KEY INSIGHT: Stage 3 enables recursive depth and analogy.")
    print("LLMs PARTIALLY succeed here—when operations are pattern-cached.")
    print("Novel recursive operations expose the limit.")
    print()
    print("But the REAL limit is Stage 4: self-referential processing.")
    print("Can the system check its OWN recursive evaluation?")
    print("=" * 60)


if __name__ == "__main__":
    demo_stage3()
