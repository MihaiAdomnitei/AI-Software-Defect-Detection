"""
Modulul ai_detector.py conține implementarea detectorului de defecte
bazat pe inteligență artificială.
"""

import numpy as np
from typing import List, Dict, Tuple, Optional
import logging
from pathlib import Path
import joblib
import os
from dataclasses import asdict

from ..core.analyzer import ClassAnalysis
from ..core.metrics import CodeMetrics

logger = logging.getLogger(__name__)

class AIDefectDetector:
    """Detector de defecte bazat pe algoritmi de învățare automată"""

    def __init__(self):
        self.model = None
        self.vectorizer = None
        self.enabled = False
        self.model_path = Path(__file__).parent / "models"

    def enable(self) -> bool:
        """Activează detectorul AI încărcând modelele necesare"""
        try:
            # Verificăm dacă există directorul și modelele
            if not self.model_path.exists():
                logger.warning(f"Directorul de modele nu există: {self.model_path}")
                return False

            model_file = self.model_path / "defect_model.joblib"
            vectorizer_file = self.model_path / "vectorizer.joblib"

            if not model_file.exists() or not vectorizer_file.exists():
                logger.warning("Fișierele modelului nu există. Folosim un model simulat.")
                # Pentru demo, vom folosi un model simulat
                self._create_dummy_model()
            else:
                # Încărcăm modelul și vectorizatorul
                self.model = joblib.load(model_file)
                self.vectorizer = joblib.load(vectorizer_file)

            self.enabled = True
            logger.info("Detector AI activat cu succes")
            return True

        except Exception as e:
            logger.error(f"Eroare la activarea detectorului AI: {e}")
            self.enabled = False
            return False

    def _create_dummy_model(self):
        """Creează un model simplu pentru demo"""
        class DummyModel:
            def predict_proba(self, X):
                # Simulează probabilități bazate pe valorile de intrare
                # Presupunem că prima coloană e complexitatea ciclomatică
                result = []
                for features in X:
                    if len(features) > 0:
                        # Mai mare complexitatea, mai mare probabilitatea de defecte
                        prob = min(0.9, 0.3 + (features[0] / 20))
                        result.append([1 - prob, prob])
                    else:
                        result.append([0.7, 0.3])
                return np.array(result)

        class DummyVectorizer:
            def transform(self, data):
                # Transformă datele într-un format pe care îl poate folosi modelul
                result = []
                for item in data:
                    # Extragem metrici relevante
                    cc = item.get('cyclomatic_complexity', 5)
                    cog = item.get('cognitive_complexity', 5)
                    loc = item.get('lines_of_code', 50)

                    # Creăm vectorul de features
                    result.append([cc, cog, loc])
                return np.array(result)

        self.model = DummyModel()
        self.vectorizer = DummyVectorizer()

    def predict(self, analysis: ClassAnalysis) -> Tuple[bool, float, List[str]]:
        """
        Prezice dacă o clasă conține defecte folosind modelul AI.

        Args:
            analysis: Rezultatul analizei clasei

        Returns:
            Tuple cu: (are_defecte, probabilitate, tipuri_defecte)
        """
        if not self.enabled:
            logger.warning("Detectorul AI nu este activat. Se returnează predicția euristică.")
            return False, 0.0, []

        try:
            # Pregătim datele pentru model
            metrics_dict = asdict(analysis.metrics)
            metrics_dict.update(analysis.detected_patterns)

            # Vectorizăm datele
            X = self.vectorizer.transform([metrics_dict])

            # Obținem predicția
            probabilities = self.model.predict_proba(X)[0]

            # Probabilitatea pentru clasa pozitivă (cu defecte)
            defect_probability = probabilities[1]

            # Decidem dacă există defecte
            has_defects = defect_probability > 0.5

            # Determinăm tipurile de defecte
            defect_types = self._determine_defect_types(analysis, defect_probability)

            return has_defects, defect_probability, defect_types

        except Exception as e:
            logger.error(f"Eroare la predicția AI: {e}")
            return False, 0.0, []

    def _determine_defect_types(self, analysis: ClassAnalysis, probability: float) -> List[str]:
        """Determină tipurile probabile de defecte bazate pe analiză și probabilitate"""
        defect_types = []

        # Adăugăm defecte bazate pe pattern-uri detectate
        for pattern_type, count in analysis.detected_patterns.items():
            if count > 0:
                defect_types.append(pattern_type)

        # Adăugăm defecte bazate pe metrici
        metrics = analysis.metrics

        if metrics.cyclomatic_complexity > 10:
            defect_types.append("high_complexity")

        if metrics.cognitive_complexity > 15:
            defect_types.append("cognitive_overload")

        if metrics.lines_of_code > 200:
            defect_types.append("large_class")

        if metrics.depth_of_inheritance > 3:
            defect_types.append("deep_inheritance")

        if probability > 0.8:
            defect_types.append("high_defect_risk")

        return defect_types