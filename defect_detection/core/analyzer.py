"""
Modulul analyzer.py conține clasele pentru analiza codului sursă
și identificarea defectelor.
"""

import ast
import logging
from typing import Dict, List, Tuple, Optional
from dataclasses import dataclass, field

from .metrics import CodeMetrics, ComplexityCalculator
from .patterns import DefectPattern

# Configurare logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class ClassAnalysis:
    """Rezultatul analizei unei clase"""
    class_name: str
    source_code: str
    metrics: CodeMetrics
    parent_classes: List[str]
    detected_patterns: Dict[str, int]
    has_defects: bool = False
    defect_probability: float = 0.0
    defect_types: List[str] = field(default_factory=list)

    def __post_init__(self):
        if self.defect_types is None:
            self.defect_types = []


class CodeAnalyzer:
    """Analizor principal pentru cod Python"""

    def __init__(self):
        self.calculator = ComplexityCalculator()

    def analyze_class(self, source_code: str, class_name: str = None) -> Optional[ClassAnalysis]:
        """
        Analizează codul sursă pentru a extrage metrici și a detecta defecte.

        Args:
            source_code: Codul sursă Python de analizat
            class_name: Numele clasei de analizat (opțional)

        Returns:
            ClassAnalysis sau None dacă nu s-a putut analiza codul
        """
        try:
            # Parsăm codul sursă
            tree = ast.parse(source_code)

            # Găsim clasa specificată sau prima clasă din cod
            class_node = None
            target_class_name = class_name

            for node in ast.walk(tree):
                if isinstance(node, ast.ClassDef):
                    if class_name is None or node.name == class_name:
                        class_node = node
                        target_class_name = node.name
                        break

            if class_node is None:
                logger.warning(f"Nu s-a găsit nicio clasă{' cu numele ' + class_name if class_name else ''} în codul sursă")
                return None

            # Calculăm metricile
            metrics = self._calculate_metrics(class_node, source_code)

            # Obținem clasele părinte
            parent_classes = self._get_parent_classes(class_node)

            # Detectăm pattern-uri de defecte
            # Pentru simplificare, extragem doar codul clasei
            class_lines = source_code.split('\n')
            class_start = class_node.lineno - 1
            class_end = class_node.end_lineno if hasattr(class_node, 'end_lineno') else len(class_lines)
            class_code = '\n'.join(class_lines[class_start:class_end])

            detected_patterns = DefectPattern.detect_patterns(class_code)

            # Determinăm dacă clasa are defecte
            has_defects, defect_probability, defect_types = self._predict_defects(metrics, detected_patterns)

            # Creăm și returnăm rezultatul analizei
            return ClassAnalysis(
                class_name=target_class_name,
                source_code=class_code,
                metrics=metrics,
                parent_classes=parent_classes,
                detected_patterns=detected_patterns,
                has_defects=has_defects,
                defect_probability=defect_probability,
                defect_types=defect_types
            )

        except SyntaxError as e:
            logger.error(f"Eroare de sintaxă în codul analizat: {e}")
            return None
        except Exception as e:
            logger.error(f"Eroare la analiza codului: {e}")
            return None

    def _calculate_metrics(self, node: ast.AST, source_code: str) -> CodeMetrics:
        """Calculează toate metricile pentru un nod AST"""
        metrics = CodeMetrics()

        # Complexitate ciclomatică
        metrics.cyclomatic_complexity = self.calculator.calculate_cyclomatic_complexity(node)

        # Complexitate cognitivă
        metrics.cognitive_complexity = self.calculator.calculate_cognitive_complexity(node)

        # Linii de cod
        metrics.lines_of_code = self.calculator.calculate_lines_of_code(source_code)

        # Weighted Methods per Class (suma complexităților metodelor)
        method_complexities = []
        for child in ast.iter_child_nodes(node):
            if isinstance(child, ast.FunctionDef):
                method_complexities.append(self.calculator.calculate_cyclomatic_complexity(child))

        metrics.weighted_methods_per_class = sum(method_complexities)

        # Depth of Inheritance (simplificat - doar prima clasă părinte)
        metrics.depth_of_inheritance = len(self._get_parent_classes(node))

        # Metrici Halstead
        metrics.halstead_volume, metrics.halstead_difficulty = self.calculator.calculate_halstead_metrics(node)

        return metrics

    def _get_parent_classes(self, node: ast.ClassDef) -> List[str]:
        """Extrage lista claselor părinte"""
        parent_classes = []

        for base in node.bases:
            if isinstance(base, ast.Name):
                parent_classes.append(base.id)
            elif isinstance(base, ast.Attribute):
                # Pentru cazuri ca module.ClassName
                parent_classes.append(base.attr)

        return parent_classes

    def _predict_defects(self, metrics: CodeMetrics, patterns: Dict[str, int]) -> Tuple[bool, float, List[str]]:
        """
        Prezice dacă codul conține defecte pe baza metricilor și pattern-urilor.

        Notă: Aceasta este o implementare simplificată bazată pe reguli.
        Un model AI ar putea înlocui această logică.
        """
        defect_types = []
        probability_factors = []

        # Reguli pentru complexitate
        if metrics.cyclomatic_complexity > 10:
            defect_types.append('high_complexity')
            # Cu cât complexitatea e mai mare, cu atât probabilitatea crește
            factor = min(0.9, 0.5 + (metrics.cyclomatic_complexity - 10) * 0.02)
            probability_factors.append(factor)

        if metrics.cognitive_complexity > 15:
            defect_types.append('cognitive_overload')
            factor = min(0.9, 0.5 + (metrics.cognitive_complexity - 15) * 0.02)
            probability_factors.append(factor)

        # Reguli pentru metrici Halstead
        if metrics.halstead_difficulty > 30:
            defect_types.append('maintenance_difficulty')
            factor = min(0.8, 0.4 + (metrics.halstead_difficulty - 30) * 0.01)
            probability_factors.append(factor)

        # Reguli pentru pattern-uri de defecte
        for pattern, count in patterns.items():
            if count > 0:
                defect_types.append(pattern)
                # Probabilitatea crește cu numărul de apariții ale pattern-ului
                factor = min(0.95, 0.6 + count * 0.05)
                probability_factors.append(factor)

        # Reguli pentru dimensiune
        if metrics.lines_of_code > 200:
            defect_types.append('large_class')
            factor = min(0.7, 0.3 + (metrics.lines_of_code - 200) * 0.001)
            probability_factors.append(factor)

        # Calculăm probabilitatea finală
        if probability_factors:
            # Folosim media celor mai mari 3 factori pentru a evita diluarea
            top_factors = sorted(probability_factors, reverse=True)[:3]
            final_probability = sum(top_factors) / len(top_factors)
        else:
            final_probability = 0.1  # Probabilitate de bază

        # Decidem dacă există defecte
        has_defects = final_probability > 0.5 or len(defect_types) >= 2

        return has_defects, final_probability, defect_types