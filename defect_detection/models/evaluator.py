"""
Modulul evaluator.py conține clase pentru evaluarea modelelor
de detectare a defectelor.
"""

import numpy as np
from typing import Dict, List, Tuple, Any
import logging
from sklearn.metrics import precision_recall_fscore_support, confusion_matrix

logger = logging.getLogger(__name__)

class ModelEvaluator:
    """Clasa pentru evaluarea modelelor de detectare a defectelor"""

    def __init__(self):
        self.true_positives = 0
        self.false_positives = 0
        self.true_negatives = 0
        self.false_negatives = 0
        self.predictions = []

    def reset(self):
        """Resetează toate statisticile"""
        self.true_positives = 0
        self.false_positives = 0
        self.true_negatives = 0
        self.false_negatives = 0
        self.predictions = []

    def add_result(self, predicted: bool, actual: bool, probability: float):
        """
        Adaugă un rezultat la statistici.

        Args:
            predicted: Valoarea prezisă (True pentru defect)
            actual: Valoarea reală (True pentru defect)
            probability: Probabilitatea prezisă
        """
        if predicted and actual:
            self.true_positives += 1
        elif predicted and not actual:
            self.false_positives += 1
        elif not predicted and actual:
            self.false_negatives += 1
        else:  # not predicted and not actual
            self.true_negatives += 1

        self.predictions.append((predicted, actual, probability))

    def evaluate_batch(self, y_pred: List[bool], y_true: List[bool], probabilities: List[float] = None):
        """
        Evaluează un lot de predicții.

        Args:
            y_pred: Lista de predicții (True/False)
            y_true: Lista valorilor reale (True/False)
            probabilities: Lista probabilităților (opțional)
        """
        if probabilities is None:
            probabilities = [0.5] * len(y_pred)

        for pred, true, prob in zip(y_pred, y_true, probabilities):
            self.add_result(pred, true, prob)

    def get_metrics(self) -> Dict[str, float]:
        """
        Calculează și returnează metricile de evaluare.

        Returns:
            Dicționar cu metricile calculate
        """
        total = self.true_positives + self.false_positives + self.true_negatives + self.false_negatives

        if total == 0:
            logger.warning("Nu există date pentru evaluare")
            return {
                "accuracy": 0.0,
                "precision": 0.0,
                "recall": 0.0,
                "f1_score": 0.0,
                "false_positive_rate": 0.0
            }

        # Calculăm metricile
        accuracy = (self.true_positives + self.true_negatives) / total

        precision = self.true_positives / (self.true_positives + self.false_positives) if (self.true_positives + self.false_positives) > 0 else 0.0

        recall = self.true_positives / (self.true_positives + self.false_negatives) if (self.true_positives + self.false_negatives) > 0 else 0.0

        f1_score = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0.0

        false_positive_rate = self.false_positives / (self.false_positives + self.true_negatives) if (self.false_positives + self.true_negatives) > 0 else 0.0

        return {
            "accuracy": accuracy,
            "precision": precision,
            "recall": recall,
            "f1_score": f1_score,
            "false_positive_rate": false_positive_rate
        }

    def get_confusion_matrix(self) -> Dict[str, int]:
        """
        Returnează matricea de confuzie.

        Returns:
            Dicționar cu valorile din matricea de confuzie
        """
        return {
            "true_positives": self.true_positives,
            "false_positives": self.false_positives,
            "true_negatives": self.true_negatives,
            "false_negatives": self.false_negatives
        }

    def get_report(self) -> Dict[str, Any]:
        """
        Generează un raport complet de evaluare.

        Returns:
            Dicționar cu toate metricile și statisticile
        """
        metrics = self.get_metrics()
        confusion = self.get_confusion_matrix()

        return {
            "metrics": metrics,
            "confusion_matrix": confusion,
            "total_samples": len(self.predictions),
            "defective_samples": confusion["true_positives"] + confusion["false_negatives"],
            "predicted_defective": confusion["true_positives"] + confusion["false_positives"]
        }