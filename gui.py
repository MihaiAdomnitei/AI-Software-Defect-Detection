import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext

from defect_detection.app import DefectDetectionApp


def launch_gui_interface():
    def analyze_selected_file():
        filepath = filedialog.askopenfilename(filetypes=[("Python Files", "*.py")])
        if not filepath:
            return
        try:
            app = DefectDetectionApp()
            result = app.analyze_file(filepath)
            output_box.delete("1.0", tk.END)
            if result:
                output_box.insert(tk.END, f"File: {filepath}\n")
                output_box.insert(tk.END, f"Class: {result.class_name}\n")
                output_box.insert(tk.END, f"Has Defects: {'YES' if result.has_defects else 'NO'}\n")
                output_box.insert(tk.END, f"Defect Probability: {result.defect_probability:.1%}\n")
                output_box.insert(tk.END, f"Defect Types: {', '.join(result.defect_types)}\n")
                output_box.insert(tk.END, f"Metrics:\n")
                output_box.insert(tk.END, f"  - Cyclomatic Complexity: {result.metrics.cyclomatic_complexity}\n")
                output_box.insert(tk.END, f"  - Cognitive Complexity: {result.metrics.cognitive_complexity}\n")
                output_box.insert(tk.END, f"  - Lines of Code: {result.metrics.lines_of_code}\n")
            else:
                output_box.insert(tk.END, "No class found or unable to analyze.\n")
        except Exception as e:
            messagebox.showerror("Error", f"An error occurred: {str(e)}")

    app = DefectDetectionApp()
    root = tk.Tk()
    root.title("Software Defect Detection")

    tk.Label(root, text="AI-Powered Code Analyzer", font=("Arial", 16, "bold")).pack(pady=10)
    tk.Button(root, text="Analyze Python File", command=analyze_selected_file).pack(pady=5)

    output_box = scrolledtext.ScrolledText(root, wrap=tk.WORD, width=100, height=25)
    output_box.pack(padx=10, pady=10)

    root.mainloop()


if __name__ == "__main__":
    launch_gui_interface()