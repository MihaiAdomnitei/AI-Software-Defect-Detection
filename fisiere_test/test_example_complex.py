class ComplexCalculator:
    def __init__(self):
        self.result = 0

    def operate(self, a, b, op):
        if op == "add":
            return self._add(a, b)
        elif op == "subtract":
            return self._subtract(a, b)
        elif op == "multiply":
            return self._multiply(a, b)
        elif op == "divide":
            if b != 0:
                return self._divide(a, b)
            else:
                raise ValueError("Cannot divide by zero")
        else:
            raise ValueError("Unsupported operation")

    def _add(self, a, b):
        return a + b

    def _subtract(self, a, b):
        return a - b

    def _multiply(self, a, b):
        return a * b

    def _divide(self, a, b):
        return a / b