#!/usr/bin/env python
import argparse
import json
import logging
from datetime import datetime

from defect_detection.app import DefectDetectionApp, AIEnabledDefectDetector

logging.basicConfig(level=logging.INFO,
                    format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

def main():
    """Punctul principal de intrare în aplicația de detectare defecte"""

    parser = argparse.ArgumentParser(description='Software Defect Detection Tool')
    parser.add_argument('--file', type=str, help='Calea către fișierul Python de analizat')
    parser.add_argument('--directory', type=str, help='Calea către directorul de analizat')
    parser.add_argument('--class-name', type=str, help='Numele specific al clasei de analizat')
    parser.add_argument('--ai', action='store_true', help='Folosește detecție bazată pe AI')
    parser.add_argument('--output', type=str, help='Fișierul de ieșire pentru rezultate (JSON)')
    parser.add_argument('--demo', action='store_true', help='Rulează demo-ul aplicației')

    args = parser.parse_args()

    # Inițializăm aplicația potrivită (cu sau fără AI)
    if args.ai:
        app = AIEnabledDefectDetector()
        app.enable_ai()
        logger.info("Detecție bazată pe AI activată")
    else:
        app = DefectDetectionApp()
        logger.info("Detecție bazată pe reguli standard activată")

    results = []

    # Analizăm fie un fișier specific, fie un director, fie rulăm demo-ul
    if args.file:
        logger.info(f"Analizare fișier: {args.file}")
        result = app.analyze_file(args.file, args.class_name)
        if result:
            results.append(result)
            _print_analysis_result(result)
        else:
            logger.warning(f"Nu s-a putut analiza fișierul {args.file}")

    elif args.directory:
        logger.info(f"Analizare director: {args.directory}")
        results = app.analyze_directory(args.directory)
        report = app.generate_report(results)
        _print_directory_report(report)

    elif args.demo:
        logger.info("Rulare demo aplicație")
        run_demo(app)

    else:
        logger.info("Nu s-a specificat niciun fișier sau director. Rulare demo...")
        run_demo(app)

    # Salvare rezultate în fișier dacă s-a specificat
    if args.output and results:
        _save_results(results, args.output)

def _print_analysis_result(result):
    """Afișează rezultatul analizei unui fișier"""
    print("\n=== REZULTAT ANALIZĂ ===")
    print(f"Clasa: {result.class_name}")
    print(f"Are defecte: {'DA' if result.has_defects else 'NU'}")
    print(f"Probabilitate defecte: {result.defect_probability:.2f}")
    print(f"Tipuri de defecte: {', '.join(result.defect_types) if result.defect_types else 'Niciun defect detectat'}")
    print(f"Complexitate ciclomatică: {result.metrics.cyclomatic_complexity}")
    print(f"Complexitate cognitivă: {result.metrics.cognitive_complexity}")
    print(f"Linii de cod: {result.metrics.lines_of_code}")

def _print_directory_report(report):
    """Afișează raportul pentru analiza unui director"""
    print("\n=== RAPORT DIRECTOR ===")
    print(f"Clase analizate: {report['summary']['total_classes']}")
    print(f"Clase cu defecte: {report['summary']['defective_classes']}")
    print(f"Rata defectelor: {report['summary']['defect_rate']:.2f}")

    print("\nTop defecte detectate:")
    for defect, count in sorted(report['defect_types'].items(), key=lambda x: x[1], reverse=True)[:5]:
        print(f"  - {defect}: {count}")

    print("\nClase cu risc ridicat:")
    for cls in report['high_risk_classes'][:3]:
        print(f"  - {cls['class_name']} (prob: {cls['defect_probability']:.2f})")

def _save_results(results, output_file):
    """Salvează rezultatele analizei în format JSON"""
    output_data = {
        'timestamp': datetime.now().isoformat(),
        'analyses': []
    }

    for result in results:
        output_data['analyses'].append({
            'class_name': result.class_name,
            'has_defects': result.has_defects,
            'defect_probability': result.defect_probability,
            'defect_types': result.defect_types,
            'metrics': {
                'cyclomatic_complexity': result.metrics.cyclomatic_complexity,
                'cognitive_complexity': result.metrics.cognitive_complexity,
                'lines_of_code': result.metrics.lines_of_code,
                'halstead_volume': result.metrics.halstead_volume,
                'halstead_difficulty': result.metrics.halstead_difficulty
            },
            'detected_patterns': result.detected_patterns
        })

    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(output_data, f, indent=2, ensure_ascii=False)

    logger.info(f"Rezultate salvate în {output_file}")

def run_demo(app):
    """Rulează un demo cu cod predefinit"""
    sample_code = '''
class BuggyCalculator:
    def __init__(self):
        self.history = []

    def divide(self, a, b):
        # Defect: Nu verifică împărțirea la zero
        result = a / b
        self.history.append(result)
        return result

    def complex_calculation(self, numbers):
        # Defect: Complexitate ciclomatică mare
        result = 0
        for num in numbers:
            if num > 0:
                if num % 2 == 0:
                    if num % 3 == 0:
                        result += num * 3
                    else:
                        result += num * 2
                else:
                    if num % 3 == 0:
                        result += num * 1.5
                    else:
                        result += num
            else:
                result += num * 0.5
        return result

    def process_file(self, filename):
        # Defect: Resource leak - fișierul nu se închide
        file = open(filename, 'r')
        data = file.read()
        return data.upper()
'''

    try:
        # Analizăm codul de exemplu
        result = app.analyzer.analyze_class(sample_code, "BuggyCalculator")
        if result:
            _print_analysis_result(result)

            # Compară rezultatele (dacă avem AI activat)
            if hasattr(app, 'ai_detector') and app.ai_enabled:
                print("\n=== COMPARAȚIE METODE DE DETECTARE ===")
                # Folosim detectorul AI pentru comparație directă
                has_defects_ai, probability_ai, defect_types_ai = app.ai_detector.predict(result)

                print(f"Metoda heuristică: {'DA' if result.has_defects else 'NU'} (prob: {result.defect_probability:.2f})")
                print(f"Modelul AI: {'DA' if has_defects_ai else 'NU'} (prob: {probability_ai:.2f})")

                if result.has_defects == has_defects_ai:
                    print("✓ Metodele sunt de acord asupra rezultatului")
                else:
                    print("⚠️ Metodele oferă rezultate diferite!")
        else:
            print("Nu s-a putut analiza codul de exemplu")

    except Exception as e:
        logger.error(f"Eroare în demo: {e}")
        print(f"A apărut o eroare în timpul rulării demo-ului: {e}")

if __name__ == "__main__":
    main()