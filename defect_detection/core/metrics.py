"""
Modulul metrics.py conține clasele și funcțiile pentru calcularea
metricilor de complexitate a codului.
"""

import ast
from dataclasses import dataclass
from typing import Tuple, Set
import math

@dataclass
class CodeMetrics:
    """Clasa pentru stocarea metricilor de complexitate ale codului"""
    cyclomatic_complexity: int = 0
    cognitive_complexity: int = 0
    lines_of_code: int = 0
    weighted_methods_per_class: int = 0
    lack_of_cohesion: float = 0.0
    depth_of_inheritance: int = 0
    halstead_volume: float = 0.0
    halstead_difficulty: float = 0.0


class ComplexityCalculator:
    """Calculator pentru diverse metrici de complexitate"""

    @staticmethod
    def calculate_cyclomatic_complexity(node: ast.AST) -> int:
        """
        Calculează complexitatea ciclomatică pentru un nod AST.

        Complexitatea ciclomatică McCabe este o măsură a numărului de căi
        independente liniar în codul sursă. Se calculează ca numărul de
        decizii + 1.
        """
        class CCVisitor(ast.NodeVisitor):
            def __init__(self):
                self.complexity = 1  # Începem de la 1

            def visit_If(self, node):
                self.complexity += 1
                self.generic_visit(node)

            def visit_For(self, node):
                self.complexity += 1
                self.generic_visit(node)

            def visit_While(self, node):
                self.complexity += 1
                self.generic_visit(node)

            def visit_Try(self, node):
                self.complexity += len(node.handlers)  # Adăugăm câte un punct pentru fiecare except
                self.generic_visit(node)

            def visit_ExceptHandler(self, node):
                # Nu incrementăm aici pentru că am făcut-o deja în visit_Try
                self.generic_visit(node)

            def visit_With(self, node):
                self.complexity += 1
                self.generic_visit(node)

            def visit_Assert(self, node):
                self.complexity += 1
                self.generic_visit(node)

            def visit_BoolOp(self, node):
                # Adăugăm puncte pentru operatori booleeni
                if isinstance(node.op, ast.And) or isinstance(node.op, ast.Or):
                    self.complexity += len(node.values) - 1
                self.generic_visit(node)

        visitor = CCVisitor()
        visitor.visit(node)
        return visitor.complexity

    @staticmethod
    def calculate_cognitive_complexity(node: ast.AST) -> int:
        """
        Calculează complexitatea cognitivă pentru un nod AST.

        Complexitatea cognitivă măsoară cât de dificil este de înțeles codul.
        """
        class CognitiveVisitor(ast.NodeVisitor):
            def __init__(self):
                self.complexity = 0
                self.nesting_level = 0

            def visit_If(self, node):
                self.complexity += 1 + self.nesting_level

                # Crește nivelul de imbricare pentru ramurile if/else
                self.nesting_level += 1
                for child in ast.iter_child_nodes(node):
                    if isinstance(child, ast.If) and child is not node.orelse:
                        # Vizităm manual nodurile if din blocuri
                        self.visit(child)
                    elif not isinstance(child, ast.If):
                        self.visit(child)

                # Dacă avem else, adăugăm complexitate suplimentară
                if node.orelse:
                    self.complexity += 1
                    for child in node.orelse:
                        self.visit(child)

                self.nesting_level -= 1

            def visit_For(self, node):
                self.complexity += 1 + self.nesting_level

                self.nesting_level += 1
                self.generic_visit(node)
                self.nesting_level -= 1

                # Else pentru bucle
                if node.orelse:
                    self.complexity += 1
                    for child in node.orelse:
                        self.visit(child)

            def visit_While(self, node):
                self.complexity += 1 + self.nesting_level

                self.nesting_level += 1
                self.generic_visit(node)
                self.nesting_level -= 1

                # Else pentru bucle
                if node.orelse:
                    self.complexity += 1
                    for child in node.orelse:
                        self.visit(child)

            def visit_Try(self, node):
                self.complexity += 1 + self.nesting_level

                self.nesting_level += 1

                # Vizităm blocul try
                for child in node.body:
                    self.visit(child)

                # Adăugăm pentru fiecare except
                for handler in node.handlers:
                    self.complexity += 1
                    self.visit(handler)

                # Finally
                if node.finalbody:
                    self.complexity += 1
                    for child in node.finalbody:
                        self.visit(child)

                self.nesting_level -= 1

            def visit_BoolOp(self, node):
                # Adăugăm complexitate pentru operații booleene complexe
                self.complexity += len(node.values) - 1
                self.generic_visit(node)

            def visit_BinOp(self, node):
                # Operatori binari nu adaugă complexitate cognitivă
                self.generic_visit(node)

            def visit_Compare(self, node):
                # Comparațiile multiple adaugă complexitate
                self.complexity += len(node.ops) - 1
                self.generic_visit(node)

        visitor = CognitiveVisitor()
        visitor.visit(node)
        return visitor.complexity

    @staticmethod
    def calculate_lines_of_code(source_code: str) -> int:
        """Calculează numărul de linii de cod non-goale și non-comentarii"""
        lines = source_code.strip().split('\n')
        non_empty_lines = 0

        for line in lines:
            line = line.strip()
            if line and not line.startswith('#'):
                non_empty_lines += 1

        return non_empty_lines

    @staticmethod
    def calculate_halstead_metrics(node: ast.AST) -> Tuple[float, float]:
        """
        Calculează metricile Halstead: volum și dificultate.

        Aceste metrici oferă o estimare a dimensiunii și complexității programului.
        """
        class HalsteadVisitor(ast.NodeVisitor):
            def __init__(self):
                self.operators = set()
                self.operands = set()
                self.operator_count = 0
                self.operand_count = 0

            def visit_BinOp(self, node):
                self.operators.add(type(node.op).__name__)
                self.operator_count += 1
                self.generic_visit(node)

            def visit_UnaryOp(self, node):
                self.operators.add(type(node.op).__name__)
                self.operator_count += 1
                self.generic_visit(node)

            def visit_Compare(self, node):
                for op in node.ops:
                    self.operators.add(type(op).__name__)
                    self.operator_count += 1
                self.generic_visit(node)

            def visit_Name(self, node):
                self.operands.add(node.id)
                self.operand_count += 1
                self.generic_visit(node)

            def visit_Constant(self, node):
                # For Python 3.8+
                self.operands.add(str(node.value))
                self.operand_count += 1
                self.generic_visit(node)

        visitor = HalsteadVisitor()
        visitor.visit(node)

        # Calculate Halstead metrics
        n1 = len(visitor.operators)  # unique operators
        n2 = len(visitor.operands)   # unique operands
        N1 = visitor.operator_count  # total operators
        N2 = visitor.operand_count   # total operands

        # Prevent division by zero
        if n1 == 0 or n2 == 0:
            return 0.0, 0.0

        # Calculate volume and difficulty
        N = N1 + N2
        n = n1 + n2
        volume = N * (math.log2(n) if n > 0 else 0)
        difficulty = (n1 / 2) * (N2 / n2 if n2 > 0 else 0)

        return volume, difficulty
