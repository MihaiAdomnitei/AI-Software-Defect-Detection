"""
Modulul app.py conține clasele principale pentru aplicația de detectare a defectelor.
Acest modul funcționează ca punct de intrare pentru utilizarea sistemului.
"""

import os
import ast
import logging
from typing import List, Optional, Dict, Any
from pathlib import Path

from .core.analyzer import CodeAnalyzer, ClassAnalysis
from .core.metrics import CodeMetrics, ComplexityCalculator
from .core.patterns import DefectPattern
from .models.ai_detector import AIDefectDetector
from .utils.report import ReportGenerator

# Configurare logging
logging.basicConfig(level=logging.INFO,
                   format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)


class DefectDetectionApp:
    """
    Clasa principală a aplicației de detectare a defectelor.
    Oferă funcționalități pentru analiza codului și generarea de rapoarte.
    """

    def __init__(self):
        """Inițializează aplicația cu analizorul de cod și generatorul de rapoarte."""
        self.analyzer = CodeAnalyzer()
        self.report_generator = ReportGenerator()
        logger.info("Aplicația de detectare a defectelor a fost inițializată")

    def analyze_file(self, file_path: str, class_name: Optional[str] = None) -> Optional[ClassAnalysis]:
        """
        Analizează un fișier Python pentru detectarea defectelor.

        Args:
            file_path: Calea către fișierul de analizat
            class_name: Numele clasei specifice de analizat (opțional)

        Returns:
            Rezultatul analizei sau None în caz de eroare
        """
        try:
            if not os.path.exists(file_path):
                logger.error(f"Fișierul {file_path} nu există")
                return None

            with open(file_path, 'r', encoding='utf-8') as file:
                code = file.read()

            if class_name:
                # Analizăm doar o clasă specifică din fișier
                return self.analyzer.analyze_class(code, class_name)
            else:
                # Analizăm prima clasă găsită în fișier
                return self.analyzer.analyze_class(code)

        except Exception as e:
            logger.error(f"Eroare la analiza fișierului {file_path}: {e}")
            return None

    def analyze_directory(self, directory_path: str) -> List[ClassAnalysis]:
        """
        Analizează toate fișierele Python dintr-un director.

        Args:
            directory_path: Calea către directorul de analizat

        Returns:
            Lista de rezultate ale analizei
        """
        results = []

        try:
            # Verificăm dacă directorul există
            if not os.path.isdir(directory_path):
                logger.error(f"Directorul {directory_path} nu există")
                return []

            # Parcurgem recursiv toate fișierele Python din director
            for root, _, files in os.walk(directory_path):
                for file in files:
                    if file.endswith('.py'):
                        file_path = os.path.join(root, file)
                        logger.info(f"Analizăm fișierul: {file_path}")

                        # Citim codul sursă
                        with open(file_path, 'r', encoding='utf-8') as f:
                            code = f.read()

                        # Folosim AST pentru a găsi toate clasele din fișier
                        try:
                            tree = ast.parse(code)
                            for node in ast.iter_child_nodes(tree):
                                if isinstance(node, ast.ClassDef):
                                    class_name = node.name
                                    result = self.analyzer.analyze_class(code, class_name)
                                    if result:
                                        results.append(result)
                        except SyntaxError:
                            logger.warning(f"Eroare de sintaxă în {file_path}")
                        except Exception as e:
                            logger.error(f"Eroare la analiza {file_path}: {e}")

            logger.info(f"S-au analizat {len(results)} clase din directorul {directory_path}")
            return results

        except Exception as e:
            logger.error(f"Eroare la analiza directorului {directory_path}: {e}")
            return []

    def generate_report(self, results: List[ClassAnalysis],
                       format: str = 'json',
                       output_file: Optional[str] = None) -> Dict[str, Any]:
        """
        Generează un raport cu rezultatele analizei.

        Args:
            results: Lista de rezultate ale analizei
            format: Formatul raportului ('json', 'html', 'csv')
            output_file: Numele fișierului de ieșire (opțional)

        Returns:
            Un dicționar cu sumarul raportului
        """
        if not results:
            logger.warning("Nu există rezultate pentru generarea raportului")
            return {'error': 'Nu există rezultate pentru raport'}

        # Generăm raportul în formatul cerut
        if format == 'html':
            self.report_generator.generate_html_report(results, output_file)
        elif format == 'csv':
            self.report_generator.generate_csv_report(results, output_file)
        else:  # default: json
            self.report_generator.generate_json_report(results, output_file)

        # Calculăm sumarul pentru a-l returna
        total_classes = len(results)
        defective_classes = sum(1 for r in results if r.has_defects)

        # Numărăm tipurile de defecte
        defect_types = {}
        for result in results:
            for defect_type in result.defect_types:
                defect_types[defect_type] = defect_types.get(defect_type, 0) + 1

        # Calculăm media complexității
        avg_complexity = sum(r.metrics.cyclomatic_complexity for r in results) / total_classes if total_classes > 0 else 0

        return {
            'summary': {
                'total_classes': total_classes,
                'defective_classes': defective_classes,
                'defect_rate': defective_classes / total_classes if total_classes > 0 else 0,
                'average_complexity': avg_complexity
            },
            'defect_types': defect_types,
            'format': format
        }


class AIEnabledDefectDetector(DefectDetectionApp):
    """
    Extinde aplicația de bază cu capabilități de detectare bazate pe AI.
    """

    def __init__(self):
        """Inițializează detectorul cu suport pentru AI."""
        super().__init__()
        self.ai_detector = AIDefectDetector()
        self.ai_enabled = False
        logger.info("Detector de defecte cu AI inițializat")

    def enable_ai(self) -> bool:
        """
        Activează detectarea bazată pe AI.

        Returns:
            True dacă activarea a reușit, False în caz contrar
        """
        success = self.ai_detector.enable()
        self.ai_enabled = success

        if success:
            # Integrăm detectorul AI cu analizorul de cod
            self.analyzer._predict_defects = self._ai_predict_defects
            logger.info("Detectarea bazată pe AI a fost activată cu succes")
        else:
            logger.warning("Nu s-a putut activa detectarea bazată pe AI")

        return success

    def _ai_predict_defects(self, metrics, patterns):
        """
        Metodă pentru predicția defectelor folosind AI.
        Înlocuiește metoda originală din analizor atunci când AI este activat.
        """
        if not self.ai_enabled:
            # Revenire la metoda originală dacă AI nu este activ
            return self.analyzer._predict_defects(metrics, patterns)

        # Creăm un obiect ClassAnalysis temporar pentru a-l trimite detectorului AI
        temp_analysis = ClassAnalysis(
            class_name="temp",
            source_code="",
            metrics=metrics,
            parent_classes=[],
            detected_patterns=patterns,
            has_defects=False,
            defect_probability=0.0,
            defect_types=[]
        )

        # Folosim detectorul AI pentru predicție
        has_defects, defect_probability, defect_types = self.ai_detector.predict(temp_analysis)

        return has_defects, defect_probability, defect_types