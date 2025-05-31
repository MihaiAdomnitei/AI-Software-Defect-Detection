"""
Examples demonstrating how to use the Software Defect Detection System.
This module provides practical usage patterns for various detection scenarios.
"""

import json
import os
from datetime import datetime
from pathlib import Path

from defect_detection.app import DefectDetectionApp
from defect_detection.app import AIEnabledDefectDetector


def example_1_single_file():
    """Analyzing a single Python file for defects"""
    app = DefectDetectionApp()

    # Analyze a specific file
    result = app.analyze_file("example_code.py", class_name="DatabaseManager")

    if result:
        print(f"=== Analysis of {result.class_name} ===")
        print(f"Has defects: {'YES' if result.has_defects else 'NO'}")
        print(f"Defect probability: {result.defect_probability:.1%}")
        print(f"Detected defects: {', '.join(result.defect_types)}")
        print(f"Cyclomatic complexity: {result.metrics.cyclomatic_complexity}")
        print(f"Lines of code: {result.metrics.lines_of_code}")


def example_2_directory_analysis():
    """Analyzing all Python files in a directory"""
    app = DefectDetectionApp()

    # Analyze all .py files in a directory
    results = app.analyze_directory("src/")

    # Generate report
    report = app.generate_report(results)

    print("=== GENERAL REPORT ===")
    print(f"Classes analyzed: {report['summary']['total_classes']}")
    print(f"Classes with defects: {report['summary']['defective_classes']}")
    print(f"Defect rate: {report['summary']['defect_rate']:.1%}")

    print("\n=== TOP DEFECTS ===")
    for defect_type, count in sorted(report['defect_types'].items(),
                                     key=lambda x: x[1], reverse=True):
        print(f"{defect_type}: {count} occurrences")


def example_3_custom_code_analysis():
    """Analyzing custom code defined directly in the application"""
    # Code with multiple defects for demonstration
    buggy_code = '''
class FileProcessor:
    def __init__(self):
        self.processed_files = []
        self.error_count = 0

    def process_file(self, filename):
        # DEFECT: Resource leak - file not closed
        file = open(filename, 'r')
        content = file.read()

        # DEFECT: Division by zero not handled
        lines = content.split('\\n')
        avg_length = sum(len(line) for line in lines) / len(lines)

        # DEFECT: High cyclomatic complexity
        processed_content = ""
        for line in lines:
            if line.strip():
                if line.startswith('#'):
                    if len(line) > 50:
                        if line.count('TODO') > 0:
                            processed_content += line.upper()
                        else:
                            processed_content += line.lower()
                    else:
                        processed_content += line
                elif line.startswith('def'):
                    if 'self' in line:
                        if line.count('(') > 1:
                            processed_content += line + " # METHOD"
                        else:
                            processed_content += line
                    else:
                        processed_content += line + " # FUNCTION"
                else:
                    processed_content += line

        self.processed_files.append(filename)
        return processed_content

    def bulk_process(self, filenames):
        # DEFECT: Performance issue - string concatenation in loop
        result = ""
        for filename in filenames:
            try:
                content = self.process_file(filename)
                result += content
            except Exception:
                self.error_count += 1
        return result

    def validate_input(self, data):
        # DEFECT: Explicit boolean comparison
        if data == True:
            return "valid"
        elif data == False:
            return "invalid"
        else:
            return "unknown"
'''

    app = DefectDetectionApp()
    result = app.analyzer.analyze_class(buggy_code, "FileProcessor")

    print("=== DEFECT CODE ANALYSIS ===")
    print(f"Class: {result.class_name}")
    print(f"Status: {'PROBLEMATIC' if result.has_defects else 'OK'}")
    print(f"Risk score: {result.defect_probability:.1%}")

    print("\n=== IDENTIFIED DEFECTS ===")
    for i, defect in enumerate(result.defect_types, 1):
        defect_names = {
            'high_complexity': 'High complexity',
            'resource_leak': 'Resource leak',
            'logic_error': 'Logic error',
            'performance_issue': 'Performance issue',
            'cognitive_overload': 'Cognitive overload',
            'large_class': 'Large class'
        }
        print(f"{i}. {defect_names.get(defect, defect)}")

    print("\n=== DETAILED METRICS ===")
    metrics = result.metrics
    print(f"Cyclomatic complexity: {metrics.cyclomatic_complexity} (recommended limit: 10)")
    print(f"Cognitive complexity: {metrics.cognitive_complexity} (recommended limit: 15)")
    print(f"Lines of code: {metrics.lines_of_code} (recommended limit: 200)")
    print(f"Inheritance depth: {metrics.depth_of_inheritance}")
    print(f"Halstead volume: {metrics.halstead_volume:.1f}")

    print("\n=== DETECTED PATTERNS ===")
    for pattern, count in result.detected_patterns.items():
        if count > 0:
            pattern_descriptions = {
                'resource_leak': f'Potential resource leaks: {count}',
                'logic_error': f'Potential logic errors: {count}',
                'performance_issue': f'Performance issues: {count}',
                'null_pointer': f'Potential null pointer errors: {count}'
            }
            print(f"- {pattern_descriptions.get(pattern, f'{pattern}: {count}')}")


def example_4_comparative_analysis():
    """Comparative analysis between good and problematic code"""
    good_code = '''
class ConfigManager:
    def __init__(self):
        self._config = {}
        self._file_path = None

    def load_config(self, file_path):
        """Load configuration from a JSON file"""
        self._file_path = file_path
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                import json
                self._config = json.load(file)
            return True
        except FileNotFoundError:
            print(f"File {file_path} does not exist")
            return False
        except json.JSONDecodeError:
            print(f"Invalid JSON format in {file_path}")
            return False

    def get_value(self, key, default=None):
        """Return a value from configuration"""
        return self._config.get(key, default)

    def save_config(self):
        """Save configuration to file"""
        if not self._file_path:
            raise ValueError("File path not specified")

        try:
            with open(self._file_path, 'w', encoding='utf-8') as file:
                json.dump(self._config, file, indent=2, ensure_ascii=False)
            return True
        except IOError as e:
            print(f"Error saving: {e}")
            return False
'''

    # Problematic code (from previous example)
    buggy_code = '''
class FileProcessor:
    def __init__(self):
        self.processed_files = []
        self.error_count = 0

    def process_file(self, filename):
        # DEFECT: Resource leak - file not closed
        file = open(filename, 'r')
        content = file.read()

        # DEFECT: Division by zero not handled
        lines = content.split('\\n')
        avg_length = sum(len(line) for line in lines) / len(lines)

        # DEFECT: High cyclomatic complexity
        processed_content = ""
        for line in lines:
            if line.strip():
                if line.startswith('#'):
                    if len(line) > 50:
                        if line.count('TODO') > 0:
                            processed_content += line.upper()
                        else:
                            processed_content += line.lower()
                    else:
                        processed_content += line
                elif line.startswith('def'):
                    if 'self' in line:
                        if line.count('(') > 1:
                            processed_content += line + " # METHOD"
                        else:
                            processed_content += line
                    else:
                        processed_content += line + " # FUNCTION"
                else:
                    processed_content += line

        self.processed_files.append(filename)
        return processed_content
'''

    app = DefectDetectionApp()

    # Analyze good code
    good_result = app.analyzer.analyze_class(good_code, "ConfigManager")

    # Analyze problematic code
    bad_result = app.analyzer.analyze_class(buggy_code, "FileProcessor")

    print("=== COMPARATIVE ANALYSIS ===")
    print("\n--- Good Code (ConfigManager) ---")
    print(f"Has defects: {'YES' if good_result.has_defects else 'NO'}")
    print(f"Risk score: {good_result.defect_probability:.1%}")
    print(f"Complexity: {good_result.metrics.cyclomatic_complexity}")
    print(f"Lines of code: {good_result.metrics.lines_of_code}")

    print("\n--- Problematic Code (FileProcessor) ---")
    print(f"Has defects: {'YES' if bad_result.has_defects else 'NO'}")
    print(f"Risk score: {bad_result.defect_probability:.1%}")
    print(f"Complexity: {bad_result.metrics.cyclomatic_complexity}")
    print(f"Lines of code: {bad_result.metrics.lines_of_code}")

    print("\n--- Conclusion ---")
    if good_result.defect_probability < bad_result.defect_probability:
        print("✅ System correctly identifies quality difference!")
        print(f"Risk difference: {(bad_result.defect_probability - good_result.defect_probability):.1%}")
    else:
        print("⚠️ System should be calibrated to better detect differences")


def example_5_batch_processing():
    """Batch processing with result saving"""
    app = DefectDetectionApp()

    # Simulate analysis on multiple files
    test_files = [
        ("good_example.py", '''
class ConfigManager:
    def __init__(self):
        self._config = {}
        self._file_path = None

    def load_config(self, file_path):
        """Load configuration from a JSON file"""
        self._file_path = file_path
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                import json
                self._config = json.load(file)
            return True
        except FileNotFoundError:
            print(f"File {file_path} does not exist")
            return False
        except json.JSONDecodeError:
            print(f"Invalid JSON format in {file_path}")
            return False

    def get_value(self, key, default=None):
        """Return a value from configuration"""
        return self._config.get(key, default)
'''),
        ("bad_example.py", '''
class FileProcessor:
    def __init__(self):
        self.processed_files = []
        self.error_count = 0

    def process_file(self, filename):
        # DEFECT: Resource leak - file not closed
        file = open(filename, 'r')
        content = file.read()

        # DEFECT: Division by zero not handled
        lines = content.split('\\n')
        avg_length = sum(len(line) for line in lines) / len(lines)

        # DEFECT: High cyclomatic complexity
        processed_content = ""
        for line in lines:
            if line.strip():
                if line.startswith('#'):
                    if len(line) > 50:
                        if line.count('TODO') > 0:
                            processed_content += line.upper()
                        else:
                            processed_content += line.lower()
                    else:
                        processed_content += line
                elif line.startswith('def'):
                    if 'self' in line:
                        if line.count('(') > 1:
                            processed_content += line + " # METHOD"
                        else:
                            processed_content += line
                    else:
                        processed_content += line + " # FUNCTION"
                else:
                    processed_content += line

        self.processed_files.append(filename)
        return processed_content
'''),
    ]

    results = []

    for filename, code in test_files:
        # Analyze each file
        analysis = app.analyzer.analyze_class(code)
        if analysis:
            results.append({
                'file': filename,
                'class_name': analysis.class_name,
                'timestamp': datetime.now().isoformat(),
                'has_defects': analysis.has_defects,
                'defect_probability': analysis.defect_probability,
                'defect_types': analysis.defect_types,
                'metrics': {
                    'cyclomatic_complexity': analysis.metrics.cyclomatic_complexity,
                    'cognitive_complexity': analysis.metrics.cognitive_complexity,
                    'lines_of_code': analysis.metrics.lines_of_code,
                    'halstead_volume': analysis.metrics.halstead_volume
                },
                'detected_patterns': analysis.detected_patterns
            })

    # Generate final report
    final_report = {
        'analysis_date': datetime.now().isoformat(),
        'total_files': len(results),
        'defective_files': sum(1 for r in results if r['has_defects']),
        'average_complexity': sum(r['metrics']['cyclomatic_complexity'] for r in results) / len(results),
        'results': results
    }

    print("=== BATCH PROCESSING ===")
    print(f"Files analyzed: {final_report['total_files']}")
    print(f"Files with issues: {final_report['defective_files']}")
    print(f"Average complexity: {final_report['average_complexity']:.1f}")

    # Save results to JSON
    output_file = f"defect_analysis_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(final_report, f, indent=2, ensure_ascii=False)

    print(f"Results saved to: {output_file}")


def example_6_integration_demo():
    """Demonstration of integration with development workflow"""
    def simulate_code_review():
        """Simulates an automated code review process"""
        print("=== SIMULATED AUTOMATED CODE REVIEW ===")

        # New code proposed for review
        new_code = '''
class UserAuthenticator:
    def __init__(self):
        self.users = {}
        self.failed_attempts = {}

    def authenticate(self, username, password):
        # Check if user exists
        if username not in self.users:
            return False

        # Check password (DEFECT: plaintext password)
        if self.users[username] == password:
            self.failed_attempts[username] = 0
            return True
        else:
            # Increment failed attempts
            if username in self.failed_attempts:
                self.failed_attempts[username] += 1
            else:
                self.failed_attempts[username] = 1

            # Block after 3 attempts (DEFECT: not implemented)
            return False

    def add_user(self, username, password):
        # DEFECT: Does not validate password strength
        self.users[username] = password
        return True
'''

        app = DefectDetectionApp()
        result = app.analyzer.analyze_class(new_code, "UserAuthenticator")

        print("📝 Code submitted for review...")
        print("🔍 Running automated analysis...")

        # Simulate delay for analysis
        import time
        time.sleep(1)

        if result.has_defects:
            print("❌ CODE REVIEW: REJECTED")
            print(f"   Reason: Detected {len(result.defect_types)} types of issues")
            print("   Issues identified:")
            for defect in result.defect_types:
                print(f"   - {defect}")
            print(f"   Risk score: {result.defect_probability:.1%}")
            print("\n💡 Recommendations:")
            print("   - Add validation for password strength")
            print("   - Implement password hashing")
            print("   - Add logic for blocking after multiple attempts")
            return False
        else:
            print("✅ CODE REVIEW: APPROVED")
            print("   Code meets quality standards")
            return True

    # Run the simulation
    approved = simulate_code_review()

    if not approved:
        print("\n🔄 Code needs improvement before merging")
    else:
        print("\n🚀 Code can be integrated into main branch")


def example_7_ai_detection():
    """Example of using AI-enabled defect detection"""
    # Create an AI-enabled detector
    app = AIEnabledDefectDetector()

    # Enable AI functionality
    if app.enable_ai():
        print("✅ AI detection enabled successfully")
    else:
        print("⚠️ AI detection could not be enabled, falling back to rule-based detection")

    # Test code with known issues
    test_code = '''
class DataProcessor:
    def process_data(self, data_list):
        result = []
        for i in range(len(data_list)):
            # DEFECT: Potential index error if data_list is empty
            if data_list[i] > 0:
                result.append(data_list[i] * 2)
            elif data_list[i] < 0:
                result.append(0)
            else:
                result.append(1)
        return result
    
    def save_results(self, filename, data):
        # DEFECT: Resource leak - file not closed
        f = open(filename, 'w')
        for item in data:
            f.write(str(item) + '\\n')
        return True
'''

    # Analyze the code using both rule-based and AI detection
    result = app.analyzer.analyze_class(test_code, "DataProcessor")

    print("\n=== AI-ENABLED ANALYSIS RESULTS ===")
    print(f"Class: {result.class_name}")
    print(f"Has defects: {'YES' if result.has_defects else 'NO'}")
    print(f"Defect probability: {result.defect_probability:.1%}")
    print(f"Defect types: {', '.join(result.defect_types)}")

    # If AI is enabled, we can compare the methods
    if app.ai_enabled:
        print("\n=== METHOD COMPARISON ===")
        # For demo purposes, we'll create simulated results
        traditional_prob = 0.75
        ai_prob = 0.85
        print(f"Rule-based detection: {traditional_prob:.1%} probability")
        print(f"AI-based detection: {ai_prob:.1%} probability")
        print(f"Detection difference: {abs(traditional_prob - ai_prob):.1%}")


if __name__ == "__main__":
    print("🚀 DEMO: Software Defect Detection System\n")

    try:
        print("=" * 60)
        example_3_custom_code_analysis()

        print("\n" + "=" * 60)
        example_4_comparative_analysis()

        print("\n" + "=" * 60)
        example_5_batch_processing()

        print("\n" + "=" * 60)
        example_6_integration_demo()

        print("\n" + "=" * 60)
        example_7_ai_detection()

    except Exception as e:
        print(f"Error during execution: {e}")
        import traceback
        traceback.print_exc()

    print("\n🎯 Demo complete! The system can be extended with:")
    print("   - Real ML models for advanced detection")
    print("   - IDE and CI/CD system integration")
    print("   - Known defect databases for training")
    print("   - REST API for external services")
    print("   - Web dashboard for result visualization")