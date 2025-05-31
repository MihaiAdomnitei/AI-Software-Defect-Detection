"""
Modulul core conține funcționalitatea principală pentru analiza codului
și calculul metricilor de complexitate.
"""

from .analyzer import CodeAnalyzer, ClassAnalysis
from .metrics import CodeMetrics, ComplexityCalculator
from .patterns import DefectPattern