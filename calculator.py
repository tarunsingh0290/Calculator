"""Simple Python calculator with both CLI and GUI modes.

Usage:
    python calculator.py              # open the basic calculator GUI
    python calculator.py --gui        # open the basic calculator GUI
    python calculator.py --cli        # run the interactive terminal calculator
    python calculator.py "2 + 3 * (4 - 1)"  # evaluate expression directly
"""

import ast
import operator
import sys

try:
    import tkinter as tk
except ImportError:
    tk = None

# Supported operators mapped to functions.
_OPERATORS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.FloorDiv: operator.floordiv,
    ast.Mod: operator.mod,
    ast.Pow: operator.pow,
    ast.USub: operator.neg,
    ast.UAdd: operator.pos,
}


def evaluate_expression(expr: str) -> float:
    """Safely evaluate a mathematical expression."""
    try:
        node = ast.parse(expr, mode="eval")
        return _evaluate_ast(node.body)
    except Exception as exc:
        raise ValueError(f"Invalid expression: {exc}") from exc


def _evaluate_ast(node):
    if isinstance(node, ast.BinOp):
        left = _evaluate_ast(node.left)
        right = _evaluate_ast(node.right)
        op_type = type(node.op)
        if op_type in _OPERATORS:
            return _OPERATORS[op_type](left, right)
        raise ValueError(f"Unsupported binary operator: {op_type.__name__}")
    if isinstance(node, ast.UnaryOp):
        operand = _evaluate_ast(node.operand)
        op_type = type(node.op)
        if op_type in _OPERATORS:
            return _OPERATORS[op_type](operand)
        raise ValueError(f"Unsupported unary operator: {op_type.__name__}")
    if isinstance(node, ast.Constant):
        if isinstance(node.value, (int, float)):
            return node.value
        raise ValueError(f"Unsupported constant: {node.value!r}")
    if isinstance(node, ast.Num):
        return node.n
    raise ValueError(f"Unsupported expression: {type(node).__name__}")


def print_intro() -> None:
    print("Simple Python Calculator")
    print("Enter an arithmetic expression and press Enter.")
    print("Supported operators: +, -, *, /, //, %, **")
    print("Type 'quit' or 'exit' to leave.")
    print()


def interactive_mode() -> None:
    print_intro()
    while True:
        try:
            expression = input("> ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nGoodbye!")
            return
        if not expression:
            continue
        if expression.lower() in {"quit", "exit"}:
            print("Goodbye!")
            return
        try:
            result = evaluate_expression(expression)
            print(result)
        except ValueError as error:
            print(error)


class CalculatorGUI:
    def __init__(self, master: "tk.Tk") -> None:
        master.title("Python Calculator")
        master.resizable(False, False)

        self.expression = ""
        self.display_var = tk.StringVar(value="")
        self.result_var = tk.StringVar(value="Operators: + - * /")

        self._build_ui(master)
        master.bind("<Return>", lambda event: self.evaluate())
        master.bind("<KP_Enter>", lambda event: self.evaluate())
        master.bind("<BackSpace>", lambda event: self.backspace())
        master.bind("<Escape>", lambda event: self.clear())

    def _build_ui(self, master: "tk.Tk") -> None:
        entry = tk.Entry(
            master,
            textvariable=self.display_var,
            justify="right",
            font=("Segoe UI", 18),
            bd=4,
            relief="sunken",
            width=25,
        )
        entry.grid(row=0, column=0, columnspan=4, padx=10, pady=(10, 4), sticky="nsew")
        entry.focus_set()

        result_label = tk.Label(
            master,
            textvariable=self.result_var,
            anchor="e",
            font=("Segoe UI", 10),
            fg="#333333",
            padx=8,
        )
        result_label.grid(row=1, column=0, columnspan=4, sticky="ew")

        buttons = [
            ["7", "8", "9", "/"],
            ["4", "5", "6", "*"],
            ["1", "2", "3", "-"],
            ["0", ".", "=", "+"],
            ["C", "⌫", "(", ")"],
        ]

        for row_index, row in enumerate(buttons, start=2):
            for col_index, label in enumerate(row):
                if not label:
                    continue
                action = self._button_action(label)
                button = tk.Button(
                    master,
                    text=label,
                    command=action,
                    width=5,
                    height=2,
                    font=("Segoe UI", 14),
                )
                button.grid(row=row_index, column=col_index, padx=4, pady=4, sticky="nsew")

    def _button_action(self, label: str):
        if label == "C":
            return self.clear
        if label == "⌫":
            return self.backspace
        if label == "=":
            return self.evaluate
        return lambda value=label: self.append(value)

    def append(self, value: str) -> None:
        self.expression += value
        self.display_var.set(self.expression)

    def clear(self) -> None:
        self.expression = ""
        self.display_var.set("")
        self.result_var.set("Operators: + - * / // % **")

    def backspace(self) -> None:
        self.expression = self.expression[:-1]
        self.display_var.set(self.expression)

    def evaluate(self) -> None:
        expression = self.display_var.get().strip()
        if not expression:
            return
        try:
            result = evaluate_expression(expression)
            self.result_var.set(str(result))
            self.display_var.set(str(result))
            self.expression = str(result)
        except ValueError as error:
            self.result_var.set(str(error))


def launch_gui() -> None:
    if tk is None:
        print("Tkinter is not available. Install a Python distribution with tkinter support.")
        sys.exit(1)

    root = tk.Tk()
    CalculatorGUI(root)
    root.mainloop()


def main() -> None:
    args = sys.argv[1:]
    if not args:
        launch_gui()
        return

    if args[0] in {"--gui", "-g"}:
        launch_gui()
        return

    if args[0] in {"--cli", "-c"}:
        interactive_mode()
        return

    expression = " ".join(args)
    try:
        result = evaluate_expression(expression)
        print(result)
    except ValueError as error:
        print(error)
        sys.exit(1)


if __name__ == "__main__":
    main()
