"""
Modulul patterns.py conține clase și funcții pentru identificarea
pattern-urilor comune de defecte în codul sursă.
"""

import re
from typing import Dict

class DefectPattern:
    """Clase pentru identificarea pattern-urilor comune de defecte"""

    # Pattern-uri comune de defecte în cod Python
    COMMON_PATTERNS = {
        # Resource leaks
        'resource_leak': [
            r'open\s*\([^)]*\)',  # Fișiere deschise fără context manager
            r'connect\s*\([^)]*\)',  # Conexiuni fără închidere
            r'socket\.\w+\([^)]*\)',  # Socket-uri
            r'(.*?)=\s*.*?\.open\([^)]*\)',  # Alte resurse deschise
        ],

        # Logic errors
        'logic_error': [
            r'if\s+\w+\s*==\s*True',  # Comparări explicite cu True/False
            r'if\s+\w+\s*==\s*False',
            r'if\s+\w+\s*!=\s*None',  # Comparări problematice cu None
            r'if\s+not\s+\w+\s*==',  # Negații complicate
            r'if\s+len\(\w+\)\s*[!=]=\s*0',  # Verificare ineficientă de listă goală
        ],

        # Performance issues
        'performance_issue': [
            r'for\s+.*?\s+in\s+.*?:\s*.*?\s*\+=',  # concatenare în buclă
            r'for\s+.*?\s+in\s+range\(.*?\):\s*.*?\.append',  # folosire ineficientă a listelor
            r'for\s+\w+\s+in\s+range\(len\(',  # Iterare prin indici
            r'\w+\s*\+=\s*[\'"](.*?)[\'"]',  # Concatenare de string-uri
            r'while.*?:\s*time\.sleep',  # Așteptare prin sleep
        ],

        # Null pointer exceptions
        'null_pointer': [
            r'(\w+)\.(\w+)(?!\s*\()',  # Posibil NoneType accedare atribut
            r'(\w+)\[',  # Posibil NoneType accedare element
            r'\.(\w+)\s*\(',  # Apeluri de metode fără verificare
            r'if\s+\w+\s*:',  # Verificări simple
        ],
    }

    @classmethod
    def detect_patterns(cls, source_code: str) -> Dict[str, int]:
        """
        Detectează pattern-uri de defecte în codul sursă.

        Args:
            source_code: Codul sursă Python de analizat

        Returns:
            Dict cu tipuri de pattern-uri și numărul lor de apariții
        """
        results = {}

        # Căutăm fiecare pattern în cod
        for pattern_type, pattern_list in cls.COMMON_PATTERNS.items():
            count = 0
            for pattern in pattern_list:
                matches = re.findall(pattern, source_code)
                count += len(matches)
            results[pattern_type] = count

        return results

    @classmethod
    def get_pattern_description(cls, pattern_type: str) -> str:
        """Returnează o descriere pentru tipul de pattern"""
        descriptions = {
            'resource_leak': 'Resurse deschise care ar putea să nu fie închise corespunzător',
            'logic_error': 'Erori de logică și comparații problematice',
            'performance_issue': 'Probleme potențiale de performanță',
            'null_pointer': 'Posibile accesări ale unor referințe nule'
        }
        return descriptions.get(pattern_type, f'Pattern necunoscut: {pattern_type}')