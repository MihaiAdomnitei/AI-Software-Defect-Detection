"""
Modulul data_analyzer.py conține funcții pentru analiza statistică a
rezultatelor detectării defectelor și extragerea pattern-urilor.
"""

import pandas as pd
import numpy as np
from typing import List, Dict, Any, Optional
import logging
from collections import Counter
from datetime import datetime

from ..core.analyzer import ClassAnalysis

logger = logging.getLogger(__name__)

class DefectDataAnalyzer:
    """Analizor pentru pattern-uri și tendințe în datele de defecte"""

    def __init__(self):
        self.analysis_data = []

    def add_analysis_results(self, results: List[ClassAnalysis]):
        """
        Adaugă rezultate de analiză pentru procesare ulterioară

        Args:
            results: Lista de rezultate ClassAnalysis
        """
        for result in results:
            self.analysis_data.append({
                'class_name': result.class_name,
                'has_defects': result.has_defects,
                'defect_probability': result.defect_probability,
                'defect_types': result.defect_types,
                'cyclomatic_complexity': result.metrics.cyclomatic_complexity,
                'cognitive_complexity': result.metrics.cognitive_complexity,
                'lines_of_code': result.metrics.lines_of_code,
                'timestamp': datetime.now().isoformat(),
                'patterns': result.detected_patterns
            })

        logger.info(f"Adăugate {len(results)} rezultate pentru analiză")

    def get_defect_distribution(self) -> Dict[str, int]:
        """
        Returnează distribuția tipurilor de defecte

        Returns:
            Dicționar cu numărul de apariții pentru fiecare tip de defect
        """
        defect_counter = Counter()

        for item in self.analysis_data:
            for defect_type in item.get('defect_types', []):
                defect_counter[defect_type] += 1

        return dict(defect_counter)

    def get_complexity_vs_defects(self) -> Dict[str, List]:
        """
        Analizează relația dintre complexitate și prezența defectelor

        Returns:
            Dicționar cu date pentru vizualizarea relației
        """
        complexity_bins = [0, 5, 10, 15, 20, 30, 50, 100]
        complexity_labels = ['0-5', '6-10', '11-15', '16-20', '21-30', '31-50', '50+']

        complexity_defects = {label: 0 for label in complexity_labels}
        complexity_total = {label: 0 for label in complexity_labels}

        for item in self.analysis_data:
            cc = item.get('cyclomatic_complexity', 0)
            bin_idx = min(len(complexity_labels) - 1, next(i for i, v in enumerate(complexity_bins[1:]) if cc < v))
            label = complexity_labels[bin_idx]

            complexity_total[label] += 1
            if item.get('has_defects', False):
                complexity_defects[label] += 1

        # Calculăm ratele
        defect_rates = {}
        for label in complexity_labels:
            if complexity_total[label] > 0:
                defect_rates[label] = complexity_defects[label] / complexity_total[label]
            else:
                defect_rates[label] = 0

        return {
            'labels': complexity_labels,
            'defect_counts': [complexity_defects[label] for label in complexity_labels],
            'total_counts': [complexity_total[label] for label in complexity_labels],
            'defect_rates': [defect_rates[label] for label in complexity_labels]
        }

    def get_top_defective_patterns(self, top_n: int = 10) -> List[Dict[str, Any]]:
        """
        Identifică cele mai frecvente pattern-uri asociate cu defecte

        Args:
            top_n: Numărul de pattern-uri de returnat

        Returns:
            Lista de pattern-uri cu statistici
        """
        pattern_stats = {}

        for item in self.analysis_data:
            if not item.get('has_defects', False):
                continue

            for pattern_name, count in item.get('patterns', {}).items():
                if count > 0:
                    if pattern_name not in pattern_stats:
                        pattern_stats[pattern_name] = {'count': 0, 'occurrences': 0}

                    pattern_stats[pattern_name]['count'] += 1
                    pattern_stats[pattern_name]['occurrences'] += count

        # Sortăm și returnăm top N
        sorted_patterns = sorted(
            [{'pattern': k, **v} for k, v in pattern_stats.items()],
            key=lambda x: x['count'],
            reverse=True
        )

        return sorted_patterns[:top_n]

    def get_correlation_matrix(self) -> Dict[str, Any]:
        """
        Calculează matricea de corelație între metrici și prezența defectelor

        Returns:
            Dicționar cu matricea de corelație
        """
        if not self.analysis_data:
            return {'error': 'Nu există date suficiente pentru analiză'}

        try:
            # Convertim datele într-un DataFrame pandas
            metrics = ['cyclomatic_complexity', 'cognitive_complexity', 'lines_of_code']
            data = []

            for item in self.analysis_data:
                row = {metric: item.get(metric, 0) for metric in metrics}
                row['defect_probability'] = item.get('defect_probability', 0)
                row['has_defects'] = 1 if item.get('has_defects', False) else 0
                data.append(row)

            df = pd.DataFrame(data)

            # Calculăm matricea de corelație
            corr_matrix = df.corr().round(2).to_dict()

            return {
                'correlation_matrix': corr_matrix,
                'metrics': metrics + ['defect_probability', 'has_defects']
            }

        except Exception as e:
            logger.error(f"Eroare la calculul corelațiilor: {e}")
            return {'error': str(e)}

    def get_summary_statistics(self) -> Dict[str, Any]:
        """
        Calculează statistici sumare pentru toate rezultatele analizei

        Returns:
            Dicționar cu statistici sumare
        """
        if not self.analysis_data:
            return {
                'total_classes': 0,
                'defective_classes': 0,
                'defect_rate': 0,
                'avg_metrics': {}
            }

        total = len(self.analysis_data)
        defective = sum(1 for item in self.analysis_data if item.get('has_defects', False))

        # Calculăm mediile pentru metrici
        metrics = ['cyclomatic_complexity', 'cognitive_complexity', 'lines_of_code']
        avg_metrics = {}

        for metric in metrics:
            values = [item.get(metric, 0) for item in self.analysis_data]
            avg_metrics[metric] = {
                'mean': np.mean(values),
                'median': np.median(values),
                'min': min(values),
                'max': max(values),
                'std': np.std(values)
            }

        return {
            'total_classes': total,
            'defective_classes': defective,
            'defect_rate': defective / total if total > 0 else 0,
            'avg_metrics': avg_metrics
        }