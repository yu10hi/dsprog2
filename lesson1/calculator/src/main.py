from dataclasses import field
import math
import flet as ft


@ft.control
class CalcButton(ft.Button):
    expand: int = field(default_factory=lambda: 1)


@ft.control
class DigitButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.WHITE_24
    color: ft.Colors = ft.Colors.WHITE


@ft.control
class ActionButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.ORANGE
    color: ft.Colors = ft.Colors.WHITE


@ft.control
class ExtraActionButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.BLUE_GREY_100
    color: ft.Colors = ft.Colors.BLACK


@ft.control
class SciButton(CalcButton):
    bgcolor: ft.Colors = ft.Colors.BLUE_GREY_700
    color: ft.Colors = ft.Colors.WHITE


@ft.control
class CalculatorApp(ft.Container):
    def __init__(self):
        super().__init__()
        self.reset()
        self.width = 360
        self.bgcolor = ft.Colors.BLACK
        self.border_radius = ft.BorderRadius.all(20)
        self.padding = 20
        self.result = ft.Text(value="0", color=ft.Colors.WHITE, size=36)

        # 科学計算モードのON/OFF状態
        self.sci_mode = False

        # 科学計算用ボタン群（6個：sin, cos, tan, log, ln, x^2）
        self.sci_panel = ft.Column(
            visible=False,
            controls=[
                ft.Row(
                    controls=[
                        SciButton(content="sin", on_click=self.button_clicked),
                        SciButton(content="cos", on_click=self.button_clicked),
                        SciButton(content="tan", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        SciButton(content="log", on_click=self.button_clicked),
                        SciButton(content="ln", on_click=self.button_clicked),
                        SciButton(content="x²", on_click=self.button_clicked),
                    ]
                ),
            ],
        )

        self.content = ft.Column(
            controls=[
                ft.Row(
                    controls=[self.result],
                    alignment=ft.MainAxisAlignment.END,
                ),
                # モード切替ボタン（SCI）
                ft.Row(
                    controls=[
                        ft.Button(
                            content="SCI (科学計算)",
                            on_click=self.toggle_sci_mode,
                            bgcolor=ft.Colors.BLUE_GREY_800,
                            color=ft.Colors.WHITE,
                        )
                    ],
                    alignment=ft.MainAxisAlignment.START,
                ),
                self.sci_panel,
                ft.Row(
                    controls=[
                        ExtraActionButton(content="AC", on_click=self.button_clicked),
                        ExtraActionButton(content="+/-", on_click=self.button_clicked),
                        ExtraActionButton(content="%", on_click=self.button_clicked),
                        ActionButton(content="/", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        DigitButton(content="7", on_click=self.button_clicked),
                        DigitButton(content="8", on_click=self.button_clicked),
                        DigitButton(content="9", on_click=self.button_clicked),
                        ActionButton(content="*", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        DigitButton(content="4", on_click=self.button_clicked),
                        DigitButton(content="5", on_click=self.button_clicked),
                        DigitButton(content="6", on_click=self.button_clicked),
                        ActionButton(content="-", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        DigitButton(content="1", on_click=self.button_clicked),
                        DigitButton(content="2", on_click=self.button_clicked),
                        DigitButton(content="3", on_click=self.button_clicked),
                        ActionButton(content="+", on_click=self.button_clicked),
                    ]
                ),
                ft.Row(
                    controls=[
                        DigitButton(content="0", expand=2, on_click=self.button_clicked),
                        DigitButton(content=".", on_click=self.button_clicked),
                        ActionButton(content="=", on_click=self.button_clicked),
                    ]
                ),
            ]
        )

    def toggle_sci_mode(self, e):
        self.sci_mode = not self.sci_mode
        self.sci_panel.visible = self.sci_mode
        self.update()

    def button_clicked(self, e):
        data = e.control.content
        print(f"Button clicked with data = {data}")

        if self.result.value == "Error" or data == "AC":
            self.result.value = "0"
            self.reset()

        elif data in ("0", "1", "2", "3", "4", "5", "6", "7", "8", "9", "."):
            if data == "." and "." in self.result.value and not self.new_operand:
                pass
            elif self.result.value == "0" or self.new_operand:
                self.result.value = "0." if data == "." else data
                self.new_operand = False
            else:
                self.result.value = str(self.result.value) + data

        elif data in ("+", "-", "*", "/"):
            self.result.value = str(
                self.calculate(self.operand1, float(self.result.value), self.operator)
            )
            self.operator = data
            if self.result.value == "Error":
                self.operand1 = 0
            else:
                self.operand1 = float(self.result.value)
            self.new_operand = True

        elif data == "=":
            self.result.value = str(
                self.calculate(self.operand1, float(self.result.value), self.operator)
            )
            self.reset()

        elif data == "%":
            try:
                val = float(self.result.value) / 100
                self.result.value = str(self.format_number(val))
                self.new_operand = True
            except ValueError:
                self.result.value = "Error"

        elif data == "+/-":
            try:
                val = float(self.result.value)
                if val > 0:
                    self.result.value = "-" + str(self.format_number(val))
                elif val < 0:
                    self.result.value = str(self.format_number(abs(val)))
            except ValueError:
                self.result.value = "Error"

        # 科学計算ボタンの処理
        elif data in ("sin", "cos", "tan", "log", "ln", "x²"):
            self.result.value = str(self.calculate_scientific(float(self.result.value), data))
            self.new_operand = True

        self.update()

    def calculate_scientific(self, val: float, func: str):
        try:
            if func == "sin":
                res = math.sin(math.radians(val))
                if abs(res) < 1e-12:
                    res = 0.0
            elif func == "cos":
                res = math.cos(math.radians(val))
                if abs(res) < 1e-12:
                    res = 0.0
            elif func == "tan":
                if math.isclose(math.cos(math.radians(val)), 0.0, abs_tol=1e-12):
                    return "Error"
                res = math.tan(math.radians(val))
                if abs(res) < 1e-12:
                    res = 0.0
            elif func == "log":
                if val <= 0:
                    return "Error"
                res = math.log10(val)
            elif func == "ln":
                if val <= 0:
                    return "Error"
                res = math.log(val)
            elif func == "x²":
                res = val ** 2
            else:
                return "Error"

            return self.format_number(round(res, 10))
        except (ValueError, OverflowError):
            return "Error"

    def format_number(self, num):
        if isinstance(num, str):
            return num
        if num % 1 == 0:
            return int(num)
        else:
            return num

    def calculate(self, operand1, operand2, operator):
        if operator == "+":
            return self.format_number(operand1 + operand2)
        elif operator == "-":
            return self.format_number(operand1 - operand2)
        elif operator == "*":
            return self.format_number(operand1 * operand2)
        elif operator == "/":
            if operand2 == 0:
                return "Error"
            else:
                return self.format_number(operand1 / operand2)
        return self.format_number(operand2)

    def reset(self):
        self.operator = "+"
        self.operand1 = 0
        self.new_operand = True


def main(page: ft.Page):
    page.title = "CalcApp"
    calc = CalculatorApp()
    page.add(calc)


if __name__ == "__main__":
    ft.run(main)