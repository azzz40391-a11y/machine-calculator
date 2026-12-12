
__version__ = "1.0.0"

import ast
import json
import math
import operator
from pathlib import Path

from kivy.app import App
from kivy.metrics import dp
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.gridlayout import GridLayout
from kivy.uix.button import Button
from kivy.uix.label import Label
from kivy.uix.popup import Popup
from kivy.utils import get_color_from_hex
from kivy.core.window import Window

BG = "#100D11"
PANEL = "#1D171D"
KEY = "#30252D"
KEY_ALT = "#49323D"
ROSE = "#BD8295"
ROSE_LIGHT = "#E6B3C1"
WHITE = "#FFF8FB"
MUTED = "#BBAAB2"

OPS = {
    ast.Add: operator.add,
    ast.Sub: operator.sub,
    ast.Mult: operator.mul,
    ast.Div: operator.truediv,
    ast.Pow: operator.pow,
    ast.Mod: operator.mod,
}

FUNCS = {
    "sin": math.sin,
    "cos": math.cos,
    "tan": math.tan,
    "sqrt": math.sqrt,
    "log": math.log10,
    "ln": math.log,
    "factorial": math.factorial,
    "abs": abs,
}

CONSTS = {"pi": math.pi, "e": math.e}


def safe_eval(source):
    source = source.replace("×", "*").replace("÷", "/").replace("−", "-")
    source = source.replace("%", "/100")
    tree = ast.parse(source, mode="eval")

    def walk(node):
        if isinstance(node, ast.Expression):
            return walk(node.body)

        if isinstance(node, ast.Constant) and type(node.value) in (int, float):
            return node.value

        if isinstance(node, ast.BinOp) and type(node.op) in OPS:
            return OPS[type(node.op)](walk(node.left), walk(node.right))

        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            val = walk(node.operand)
            return val if isinstance(node.op, ast.UAdd) else -val

        if isinstance(node, ast.Name):
            if node.id in CONSTS:
                return CONSTS[node.id]
            raise ValueError("Unknown name")

        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name):
            name = node.func.id
            if name not in FUNCS or len(node.args) != 1 or node.keywords:
                raise ValueError("Invalid function")
            return FUNCS[name](walk(node.args[0]))

        raise ValueError("Invalid expression")

    result = walk(tree)

    if isinstance(result, complex) or not math.isfinite(float(result)):
        raise ValueError("Invalid result")

    return result


class CalculatorApp(App):
    title = "ماشین حساب جدید"

    def build(self):
        Window.clearcolor = get_color_from_hex(BG)

        self.expression = ""
        self.last_result = ""
        self.lang = "fa"
        self.degrees = True
        self.history = []

        self.root_box = BoxLayout(
            orientation="vertical",
            padding=dp(14),
            spacing=dp(10)
        )

        self.load_history()

        header = BoxLayout(
            size_hint_y=None,
            height=dp(42),
            spacing=dp(8)
        )

        self.heading = Label(
            text="ماشین حساب جدید",
            color=get_color_from_hex(ROSE_LIGHT),
            bold=True,
            font_size="19sp",
            halign="left"
        )

        header.add_widget(self.heading)

        self.lang_btn = self.make_button("FA / EN", ROSE, WHITE, 13)
        self.lang_btn.size_hint_x = None
        self.lang_btn.width = dp(88)
        self.lang_btn.bind(on_release=lambda *_: self.toggle_language())

        header.add_widget(self.lang_btn)
        self.root_box.add_widget(header)

        display_panel = BoxLayout(
            orientation="vertical",
            padding=dp(14),
            spacing=dp(4),
            size_hint_y=1.15
        )

        self.expression_label = Label(
            text="",
            color=get_color_from_hex(MUTED),
            font_size="17sp",
            halign="right",
            valign="middle"
        )

        self.expression_label.bind(
            size=self.expression_label.setter("text_size")
        )

        self.result_label = Label(
            text="0",
            color=get_color_from_hex(WHITE),
            font_size="36sp",
            halign="right",
            valign="middle"
        )

        self.result_label.bind(
            size=self.result_label.setter("text_size")
        )

        display_panel.add_widget(self.expression_label)
        display_panel.add_widget(self.result_label)
        self.root_box.add_widget(display_panel)

        toolbar = BoxLayout(
            size_hint_y=None,
            height=dp(42),
            spacing=dp(8)
        )

        self.history_btn = self.make_button("تاریخچه", KEY_ALT, WHITE, 13)
        self.history_btn.bind(on_release=lambda *_: self.show_history())

        self.angle_btn = self.make_button("DEG", KEY_ALT, ROSE_LIGHT, 13)
        self.angle_btn.bind(on_release=lambda *_: self.toggle_angle())

        toolbar.add_widget(self.history_btn)
        toolbar.add_widget(self.angle_btn)
        self.root_box.add_widget(toolbar)

        scientific = GridLayout(
            cols=4,
            spacing=dp(7),
            size_hint_y=0.8
        )

        sci_keys = [
            "sin(", "cos(", "tan(", "√(",
            "log(", "ln(", "x²", "π"
        ]

        for key in sci_keys:
            b = self.make_button(key, KEY_ALT, ROSE_LIGHT, 15)
            b.bind(on_release=lambda btn, k=key: self.press(k))
            scientific.add_widget(b)

        self.root_box.add_widget(scientific)

        keys = [
            ["AC", "⌫", "(", ")"],
            ["7", "8", "9", "÷"],
            ["4", "5", "6", "×"],
            ["1", "2", "3", "−"],
            ["%", "0", ".", "+"],
        ]

        grid = GridLayout(
            cols=4,
            spacing=dp(8),
            size_hint_y=3.8
        )

        for row in keys:
            for key in row:
                if key == "AC":
                    bg, fg = KEY_ALT, ROSE_LIGHT
                elif key in ("÷", "×", "−", "+"):
                    bg, fg = ROSE, WHITE
                else:
                    bg, fg = KEY, WHITE

                b = self.make_button(key, bg, fg, 22)
                b.bind(on_release=lambda btn, k=key: self.press(k))
                grid.add_widget(b)

        self.root_box.add_widget(grid)

        equals = self.make_button("=", ROSE_LIGHT, BG, 25)
        equals.size_hint_y = 0.75
        equals.bind(on_release=lambda *_: self.calculate())

        self.root_box.add_widget(equals)

        footer = Label(
            text="BLACK  •  ROSE GOLD",
            color=get_color_from_hex(ROSE),
            font_size="10sp",
            size_hint_y=None,
            height=dp(18)
        )

        self.root_box.add_widget(footer)

        return self.root_box

    def make_button(self, text, bg, fg, size):
        return Button(
            text=text,
            font_size=f"{size}sp",
            bold=True,
            background_normal="",
            background_down="",
            background_color=get_color_from_hex(bg),
            color=get_color_from_hex(fg)
        )

    def press(self, key):
        if key == "AC":
            self.expression = ""

        elif key == "⌫":
            self.expression = self.expression[:-1]

        elif key == "√(":
            self.expression += "sqrt("

        elif key == "π":
            self.expression += "pi"

        elif key == "x²":
            if self.expression:
                self.expression = f"({self.expression})**2"

        else:
            self.expression += key

        self.refresh_display()

    def calculate(self):
        if not self.expression:
            return

        expr = self.expression

        if self.degrees:
            import re

            for fn in ("sin", "cos", "tan"):
                pattern = rf"{fn}\(([^()]*)\)"
                expr = re.sub(
                    pattern,
                    lambda m: f"{fn}(({m.group(1)})*pi/180)",
                    expr
                )

        try:
            result = safe_eval(expr)

            shown = (
                str(int(result))
                if float(result).is_integer()
                else f"{result:.12g}"
            )

            self.last_result = shown

            self.history.insert(
                0,
                f"{self.expression} = {shown}"
            )

            self.history = self.history[:100]
            self.save_history()

            self.expression_label.text = self.expression + " ="
            self.result_label.text = shown
            self.expression = shown

        except Exception:
            self.result_label.text = "خطا / Error"

    def refresh_display(self):
        self.expression_label.text = self.expression
        self.result_label.text = self.expression or "0"

    def toggle_angle(self):
        self.degrees = not self.degrees
        self.angle_btn.text = "DEG" if self.degrees else "RAD"

    def toggle_language(self):
        self.lang = "en" if self.lang == "fa" else "fa"

        if self.lang == "fa":
            self.heading.text = "ماشین حساب جدید"
            self.history_btn.text = "تاریخچه"
        else:
            self.heading.text = "New Calculator"
            self.history_btn.text = "History"

    def history_path(self):
        return Path(self.user_data_dir) / "history.json"

    def load_history(self):
        try:
            self.history = json.loads(
                self.history_path().read_text(encoding="utf-8")
            )
        except Exception:
            self.history = []

    def save_history(self):
        try:
            self.history_path().write_text(
                json.dumps(
                    self.history,
                    ensure_ascii=False,
                    indent=2
                ),
                encoding="utf-8"
            )
        except Exception:
            pass

    def show_history(self):
        content = BoxLayout(
            orientation="vertical",
            padding=dp(10),
            spacing=dp(8)
        )

        if self.history:
            text = "\n".join(self.history[:30])
        else:
            text = "هنوز محاسبه‌ای ذخیره نشده است."

        label = Label(
            text=text,
            color=get_color_from_hex(WHITE),
            halign="right",
            valign="top",
            font_size="14sp"
        )

        label.bind(size=label.setter("text_size"))
        content.add_widget(label)

        close = self.make_button("بستن / Close", ROSE, WHITE, 14)
        content.add_widget(close)

        popup = Popup(
            title="History / تاریخچه",
            content=content,
            size_hint=(0.9, 0.75),
            background_color=get_color_from_hex(PANEL)
        )

        close.bind(on_release=popup.dismiss)
        popup.open()


if __name__ == "__main__":
    CalculatorApp().run()
          
