"""
Modulul report.py conține funcții pentru generarea de rapoarte
și vizualizări din rezultatele detectării defectelor.
"""

import json
import os
import logging
from datetime import datetime
from typing import List, Dict, Any, Optional
import matplotlib.pyplot as plt
import pandas as pd
from pathlib import Path

from ..core.analyzer import ClassAnalysis

logger = logging.getLogger(__name__)

class ReportGenerator:
    """Generator de rapoarte pentru rezultatele analizei de defecte"""

    def __init__(self, output_dir: str = "reports"):
        self.output_dir = output_dir
        # Creăm directorul pentru rapoarte dacă nu există
        os.makedirs(output_dir, exist_ok=True)

    def generate_json_report(self, analyses: List[ClassAnalysis], filename: str = None) -> str:
        """
        Generează un raport în format JSON.

        Args:
            analyses: Lista rezultatelor analizei
            filename: Numele fișierului (opțional)

        Returns:
            Calea către fișierul generat
        """
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"defect_report_{timestamp}.json"

        output_path = os.path.join(self.output_dir, filename)

        # Creăm structura raportului
        report_data = {
            'generated_at': datetime.now().isoformat(),
            'summary': self._generate_summary(analyses),
            'defect_types': self._count_defect_types(analyses),
            'classes': [
                {
                    'class_name': analysis.class_name,
                    'has_defects': analysis.has_defects,
                    'defect_probability': analysis.defect_probability,
                    'defect_types': analysis.defect_types,
                    'metrics': {
                        'cyclomatic_complexity': analysis.metrics.cyclomatic_complexity,
                        'cognitive_complexity': analysis.metrics.cognitive_complexity,
                        'lines_of_code': analysis.metrics.lines_of_code,
                        'halstead_volume': analysis.metrics.halstead_volume,
                        'halstead_difficulty': analysis.metrics.halstead_difficulty
                    },
                    'detected_patterns': analysis.detected_patterns
                }
                for analysis in analyses
            ]
        }

        # Scriem în fișier
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(report_data, f, indent=2, ensure_ascii=False)

            logger.info(f"Raport JSON generat: {output_path}")
            return output_path

        except Exception as e:
            logger.error(f"Eroare la generarea raportului JSON: {e}")
            return ""

    def generate_html_report(self, analyses: List[ClassAnalysis], filename: str = None) -> str:
        """
        Generează un raport în format HTML.

        Args:
            analyses: Lista rezultatelor analizei
            filename: Numele fișierului (opțional)

        Returns:
            Calea către fișierul generat
        """
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"defect_report_{timestamp}.html"

        output_path = os.path.join(self.output_dir, filename)

        # Generăm structura raportului HTML
        summary = self._generate_summary(analyses)
        defect_types = self._count_defect_types(analyses)

        # Generăm grafice și le salvăm
        chart_file = self._generate_charts(analyses)

        # Construim template-ul HTML
        html_content = f"""
        <!DOCTYPE html>
        <html lang="ro">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>Raport Detecție Defecte</title>
            <style>
                body {{ font-family: Arial, sans-serif; margin: 20px; }}
                h1, h2, h3 {{ color: #2c3e50; }}
                table {{ border-collapse: collapse; width: 100%; }}
                th, td {{ padding: 8px; text-align: left; border-bottom: 1px solid #ddd; }}
                th {{ background-color: #f2f2f2; }}
                .danger {{ color: #e74c3c; }}
                .warning {{ color: #f39c12; }}
                .success {{ color: #27ae60; }}
                .metrics {{ display: flex; flex-wrap: wrap; gap: 20px; }}
                .metric-card {{ background-color: #f9f9f9; padding: 15px; border-radius: 5px; flex: 1; }}
                .chart-container {{ margin: 20px 0; text-align: center; }}
            </style>
        </head>
        <body>
            <h1>Raport Detecție Defecte</h1>
            <p>Generat la: {datetime.now().strftime("%d.%m.%Y %H:%M:%S")}</p>
            
            <h2>Sumar</h2>
            <div class="metrics">
                <div class="metric-card">
                    <h3>Total clase</h3>
                    <p>{summary['total_classes']}</p>
                </div>
                <div class="metric-card">
                    <h3>Clase cu defecte</h3>
                    <p>{summary['defective_classes']} ({summary['defect_rate']:.1%})</p>
                </div>
                <div class="metric-card">
                    <h3>Complexitate medie</h3>
                    <p>{summary['average_cyclomatic_complexity']:.1f}</p>
                </div>
                <div class="metric-card">
                    <h3>Linii de cod medii</h3>
                    <p>{summary['average_lines_of_code']:.1f}</p>
                </div>
            </div>
            
            <h2>Tipuri de defecte</h2>
            <table>
                <tr>
                    <th>Tip defect</th>
                    <th>Număr apariții</th>
                </tr>
        """

        # Adăugăm rânduri pentru fiecare tip de defect
        for defect_type, count in sorted(defect_types.items(), key=lambda x: x[1], reverse=True):
            html_content += f"""
                <tr>
                    <td>{defect_type}</td>
                    <td>{count}</td>
                </tr>
            """

        html_content += """
            </table>
            
            <h2>Distribuția defectelor</h2>
            <div class="chart-container">
        """

        # Adăugăm imaginea cu grafice dacă există
        if chart_file:
            html_content += f'<img src="{os.path.basename(chart_file)}" alt="Grafice distribuție defecte" style="max-width: 100%;">'

        html_content += """
            </div>
            
            <h2>Detalii clase</h2>
            <table>
                <tr>
                    <th>Clasă</th>
                    <th>Defecte</th>
                    <th>Probabilitate</th>
                    <th>Complexitate</th>
                    <th>Linii de cod</th>
                    <th>Tipuri defecte</th>
                </tr>
        """

        # Adăugăm rânduri pentru fiecare clasă
        for analysis in sorted(analyses, key=lambda x: x.defect_probability, reverse=True):
            defect_class = "danger" if analysis.defect_probability > 0.7 else "warning" if analysis.defect_probability > 0.5 else "success"

            html_content += f"""
                <tr>
                    <td>{analysis.class_name}</td>
                    <td class="{defect_class}">{"DA" if analysis.has_defects else "NU"}</td>
                    <td class="{defect_class}">{analysis.defect_probability:.1%}</td>
                    <td>{analysis.metrics.cyclomatic_complexity}</td>
                    <td>{analysis.metrics.lines_of_code}</td>
                    <td>{", ".join(analysis.defect_types) if analysis.defect_types else "-"}</td>
                </tr>
            """

        html_content += """
            </table>
            
            <footer style="margin-top: 30px; border-top: 1px solid #ddd; padding-top: 10px;">
                <p>Sistem de Detectare Defecte Software - Raport Generat Automat</p>
            </footer>
        </body>
        </html>
        """

        # Scriem în fișier
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(html_content)

            logger.info(f"Raport HTML generat: {output_path}")
            return output_path

        except Exception as e:
            logger.error(f"Eroare la generarea raportului HTML: {e}")
            return ""

    def generate_csv_report(self, analyses: List[ClassAnalysis], filename: str = None) -> str:
        """
        Generează un raport în format CSV.

        Args:
            analyses: Lista rezultatelor analizei
            filename: Numele fișierului (opțional)

        Returns:
            Calea către fișierul generat
        """
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"defect_report_{timestamp}.csv"

        output_path = os.path.join(self.output_dir, filename)

        # Convertim datele în format pandas DataFrame
        data = []
        for analysis in analyses:
            data.append({
                'class_name': analysis.class_name,
                'has_defects': analysis.has_defects,
                'defect_probability': analysis.defect_probability,
                'cyclomatic_complexity': analysis.metrics.cyclomatic_complexity,
                'cognitive_complexity': analysis.metrics.cognitive_complexity,
                'lines_of_code': analysis.metrics.lines_of_code,
                'defect_types': '; '.join(analysis.defect_types) if analysis.defect_types else '',
                'resource_leak': analysis.detected_patterns.get('resource_leak', 0),
                'logic_error': analysis.detected_patterns.get('logic_error', 0),
                'performance_issue': analysis.detected_patterns.get('performance_issue', 0),
                'null_pointer': analysis.detected_patterns.get('null_pointer', 0)
            })

        df = pd.DataFrame(data)

        # Scriem în fișier
        try:
            df.to_csv(output_path, index=False, encoding='utf-8')
            logger.info(f"Raport CSV generat: {output_path}")
            return output_path

        except Exception as e:
            logger.error(f"Eroare la generarea raportului CSV: {e}")
            return ""

    def _generate_summary(self, analyses: List[ClassAnalysis]) -> Dict[str, Any]:
        """Generează sumar din rezultatele analizei"""
        total_classes = len(analyses)
        defective_classes = sum(1 for a in analyses if a.has_defects)

        avg_cc = sum(a.metrics.cyclomatic_complexity for a in analyses) / total_classes if total_classes > 0 else 0
        avg_cog = sum(a.metrics.cognitive_complexity for a in analyses) / total_classes if total_classes > 0 else 0
        avg_loc = sum(a.metrics.lines_of_code for a in analyses) / total_classes if total_classes > 0 else 0

        return {
            'total_classes': total_classes,
            'defective_classes': defective_classes,
            'defect_rate': defective_classes / total_classes if total_classes > 0 else 0,
            'average_cyclomatic_complexity': avg_cc,
            'average_cognitive_complexity': avg_cog,
            'average_lines_of_code': avg_loc
        }

    def _count_defect_types(self, analyses: List[ClassAnalysis]) -> Dict[str, int]:
        """Numără tipurile de defecte din toate analizele"""
        defect_types = {}

        for analysis in analyses:
            for defect_type in analysis.defect_types:
                defect_types[defect_type] = defect_types.get(defect_type, 0) + 1

        return defect_types

    def _generate_charts(self, analyses: List[ClassAnalysis]) -> str:
        """
        Generează grafice pentru raport și returnează calea fișierului

        Returns:
            Calea către fișierul imagine generat
        """
        try:
            # Creem un figura cu 2 grafice
            fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(12, 5))

            # Grafic 1: Distribuția claselor cu/fără defecte
            defective = sum(1 for a in analyses if a.has_defects)
            non_defective = len(analyses) - defective

            ax1.pie([defective, non_defective],
                    labels=['Cu defecte', 'Fără defecte'],
                    autopct='%1.1f%%',
                    colors=['#e74c3c', '#2ecc71'])
            ax1.set_title('Distribuția claselor')

            # Grafic 2: Top tipuri de defecte
            defect_types = self._count_defect_types(analyses)
            top_defects = sorted(defect_types.items(), key=lambda x: x[1], reverse=True)[:5]

            if top_defects:
                labels, values = zip(*top_defects)
                ax2.barh(labels, values, color='#3498db')
                ax2.set_title('Top 5 tipuri de defecte')
                ax2.set_xlabel('Număr apariții')
            else:
                ax2.text(0.5, 0.5, 'Nu s-au detectat defecte',
                         horizontalalignment='center',
                         verticalalignment='center')

            # Salvăm figura
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            chart_file = os.path.join(self.output_dir, f"defect_charts_{timestamp}.png")
            plt.tight_layout()
            plt.savefig(chart_file)
            plt.close()

            return chart_file

        except Exception as e:
            logger.error(f"Eroare la generarea graficelor: {e}")
            return ""