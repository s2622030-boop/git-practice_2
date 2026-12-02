
from dataclasses import field
import math
import flet as ft


# ==========================================
# 色の設定
# ==========================================

BLACK = "#000000"
SCIENCE_GRAY = "#2C2C2E"
NUMBER_GRAY = "#38383A"
UTILITY_GRAY = "#636366"
ORANGE = "#FF9F0A"
WHITE = "#FFFFFF"


# ==========================================
# ボタンの共通スタイル
# ==========================================

def make_button_style(bg, fg, size):

    return ft.ButtonStyle(
        bgcolor=bg,
        color=fg,
        overlay_color=ft.Colors.TRANSPARENT,
        elevation=0,
        shape=ft.StadiumBorder(),
        padding=8,
        text_style=ft.TextStyle(size=size),
    )


# ==========================================
# ボタンの定義
# ==========================================

@ft.control
class CalcButton(ft.Button):
    expand: int = field(default_factory=lambda: 1)
    height: int = 68


# 数字ボタン
@ft.control
class DigitButton(CalcButton):
    bgcolor: str = NUMBER_GRAY
    color: str = WHITE

    style: ft.ButtonStyle = field(
        default_factory=lambda: make_button_style(
            NUMBER_GRAY, WHITE, 24
        )
    )


# 四則演算ボタン（オレンジ）
@ft.control
class ActionButton(CalcButton):
    bgcolor: str = ORANGE
    color: str = WHITE

    style: ft.ButtonStyle = field(
        default_factory=lambda: make_button_style(
            ORANGE, WHITE, 26
        )
    )


# AC・%・削除ボタン
@ft.control
class ExtraActionButton(CalcButton):
    bgcolor: str = UTILITY_GRAY
    color: str = WHITE

    style: ft.ButtonStyle = field(
        default_factory=lambda: make_button_style(
            UTILITY_GRAY, WHITE, 20
        )
    )


# 科学計算ボタン
@ft.control
class ScientificButton(CalcButton):
    bgcolor: str = SCIENCE_GRAY
    color: str = WHITE

    style: ft.ButtonStyle = field(
        default_factory=lambda: make_button_style(
            SCIENCE_GRAY, WHITE, 18
        )
    )


# ==========================================
# 電卓アプリ本体
# ==========================================

@ft.control
class CalculatorApp(ft.Container):

    def init(self):

        self.reset()

        # 角度モードの初期設定
        self.angle_mode = "RAD"

        # 電卓の外観
        self.width = 760
        self.bgcolor = BLACK
        self.border_radius = ft.BorderRadius.all(20)
        self.padding = 20

        # 計算結果の表示
        self.result = ft.Text(
            value="0",
            color=WHITE,
            size=72,
        )

        # RAD / DEG 切り替え
        self.angle_button = ft.TextButton(
            content="Rad",
            on_click=self.angle_mode_clicked,
            style=ft.ButtonStyle(
                color=WHITE,
                overlay_color=ft.Colors.TRANSPARENT,
                text_style=ft.TextStyle(size=16),
            ),
        )

        # ==================================
        # 電卓の画面構成
        # ==================================

        self.content = ft.Column(
            controls=[

                # 表示部分
                ft.Row(
                    controls=[
                        self.angle_button,
                        ft.Container(expand=1),
                        self.result,
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    vertical_alignment=ft.CrossAxisAlignment.END,
                ),

                # ==================================
                # 科学計算ボタン 1段目
                # ==================================

                ft.Row(
                    controls=[
                        ScientificButton(
                            content="x²",
                            on_click=self.scientific_clicked,
                        ),
                        ScientificButton(
                            content="x³",
                            on_click=self.scientific_clicked,
                        ),
                        ScientificButton(
                            content="eˣ",
                            on_click=self.scientific_clicked,
                        ),
                        ScientificButton(
                            content="10ˣ",
                            on_click=self.scientific_clicked,
                        ),
                        ScientificButton(
                            content="1/x",
                            on_click=self.scientific_clicked,
                        ),
                        ScientificButton(
                            content="√x",
                            on_click=self.scientific_clicked,
                        ),
                    ]
                ),

                # ==================================
                # 科学計算ボタン 2段目
                # ==================================

                ft.Row(
                    controls=[
                        ScientificButton(
                            content="sin",
                            on_click=self.scientific_clicked,
                        ),
                        ScientificButton(
                            content="cos",
                            on_click=self.scientific_clicked,
                        ),
                        ScientificButton(
                            content="tan",
                            on_click=self.scientific_clicked,
                        ),
                        ScientificButton(
                            content="log",
                            on_click=self.scientific_clicked,
                        ),
                        ScientificButton(
                            content="ln",
                            on_click=self.scientific_clicked,
                        ),
                        ScientificButton(
                            content="π",
                            on_click=self.scientific_clicked,
                        ),
                    ]
                ),

                # ==================================
                # AC・%・割り算
                # ==================================

                ft.Row(
                    controls=[
                        ExtraActionButton(
                            content="⌫",
                            on_click=self.button_clicked,
                        ),
                        ExtraActionButton(
                            content="AC",
                            on_click=self.button_clicked,
                        ),
                        ExtraActionButton(
                            content="%",
                            on_click=self.button_clicked,
                        ),
                        ActionButton(
                            content="÷",
                            on_click=self.button_clicked,
                        ),
                    ]
                ),

                # ==================================
                # 数字 7・8・9
                # ==================================

                ft.Row(
                    controls=[
                        DigitButton(
                            content="7",
                            on_click=self.button_clicked,
                        ),
                        DigitButton(
                            content="8",
                            on_click=self.button_clicked,
                        ),
                        DigitButton(
                            content="9",
                            on_click=self.button_clicked,
                        ),
                        ActionButton(
                            content="×",
                            on_click=self.button_clicked,
                        ),
                    ]
                ),

                # ==================================
                # 数字 4・5・6
                # ==================================

                ft.Row(
                    controls=[
                        DigitButton(
                            content="4",
                            on_click=self.button_clicked,
                        ),
                        DigitButton(
                            content="5",
                            on_click=self.button_clicked,
                        ),
                        DigitButton(
                            content="6",
                            on_click=self.button_clicked,
                        ),
                        ActionButton(
                            content="-",
                            on_click=self.button_clicked,
                        ),
                    ]
                ),

                # ==================================
                # 数字 1・2・3
                # ==================================

                ft.Row(
                    controls=[
                        DigitButton(
                            content="1",
                            on_click=self.button_clicked,
                        ),
                        DigitButton(
                            content="2",
                            on_click=self.button_clicked,
                        ),
                        DigitButton(
                            content="3",
                            on_click=self.button_clicked,
                        ),
                        ActionButton(
                            content="+",
                            on_click=self.button_clicked,
                        ),
                    ]
                ),

                # ==================================
                # 最後の行
                # ==================================

                ft.Row(
                    controls=[
                        ExtraActionButton(
                            content="+/-",
                            on_click=self.button_clicked,
                        ),
                        DigitButton(
                            content="0",
                            on_click=self.button_clicked,
                        ),
                        DigitButton(
                            content=".",
                            on_click=self.button_clicked,
                        ),
                        ActionButton(
                            content="=",
                            on_click=self.button_clicked,
                        ),
                    ]
                ),

            ],
            spacing=12,
        )

    # ==========================================
    # 通常のボタン処理
    # ==========================================

    def button_clicked(self, e):

        data = e.control.content

        print(f"Button clicked with data = {data}")

        # AC
        if data == "AC":

            self.result.value = "0"
            self.reset()
            self.update()
            return

        # エラー後の入力
        if self.result.value == "Error":

            self.result.value = "0"
            self.reset()

        # バックスペース
        if data == "⌫":

            if len(self.result.value) > 1:

                self.result.value = self.result.value[:-1]

                if self.result.value in ("-", ""):
                    self.result.value = "0"

            else:
                self.result.value = "0"

            self.new_operand = False

        # 数字と小数点
        elif data in (
            "1", "2", "3", "4", "5",
            "6", "7", "8", "9", "0", "."
        ):

            if self.new_operand:

                if data == ".":
                    self.result.value = "0."

                else:
                    self.result.value = data

                self.new_operand = False

            else:

                if data == ".":

                    if "." not in self.result.value:
                        self.result.value += "."

                else:

                    if self.result.value == "0":
                        self.result.value = data

                    else:
                        self.result.value += data

        # 四則演算
        elif data in ("+", "-", "×", "÷"):

            self.result.value = str(
                self.calculate(
                    self.operand1,
                    float(self.result.value),
                    self.operator,
                )
            )

            # 表示記号を計算用記号に変換
            if data == "×":
                self.operator = "*"

            elif data == "÷":
                self.operator = "/"

            else:
                self.operator = data

            if self.result.value == "Error":
                self.operand1 = 0

            else:
                self.operand1 = float(self.result.value)

            self.new_operand = True

        # イコール
        elif data == "=":

            self.result.value = str(
                self.calculate(
                    self.operand1,
                    float(self.result.value),
                    self.operator,
                )
            )

            self.reset()

        # パーセント
        elif data == "%":

            self.result.value = str(
                self.format_number(
                    float(self.result.value) / 100
                )
            )

            self.reset()

        # 符号の切り替え
        elif data == "+/-":

            current = float(self.result.value)

            if current != 0:

                self.result.value = str(
                    self.format_number(-current)
                )

        self.update()

    # ==========================================
    # 科学計算処理
    # ==========================================

    def scientific_clicked(self, e):

        data = e.control.content

        try:

            x = float(self.result.value)

            # 2乗
            if data == "x²":
                result = math.pow(x, 2)

            # 3乗
            elif data == "x³":
                result = math.pow(x, 3)

            # eのx乗
            elif data == "eˣ":
                result = math.exp(x)

            # 10のx乗
            elif data == "10ˣ":
                result = math.pow(10, x)

            # 逆数
            elif data == "1/x":
                result = 1 / x

            # 平方根
            elif data == "√x":
                result = math.sqrt(x)

            # sin
            elif data == "sin":

                if self.angle_mode == "DEG":
                    x = math.radians(x)

                result = math.sin(x)

            # cos
            elif data == "cos":

                if self.angle_mode == "DEG":
                    x = math.radians(x)

                result = math.cos(x)

            # tan
            elif data == "tan":

                if self.angle_mode == "DEG":
                    x = math.radians(x)

                result = math.tan(x)

            # 常用対数
            elif data == "log":
                result = math.log10(x)

            # 自然対数
            elif data == "ln":
                result = math.log(x)

            # 円周率
            elif data == "π":
                result = math.pi

            else:
                return

            # 異常値の確認
            if not math.isfinite(result):
                raise ValueError

            # 小数点以下を整理
            result = round(result, 10)

            self.result.value = str(
                self.format_number(result)
            )

            self.new_operand = True

        except (
            ValueError,
            OverflowError,
            ZeroDivisionError,
        ):

            self.result.value = "Error"
            self.new_operand = True

        self.update()

    # ==========================================
    # RAD / DEG 切り替え
    # ==========================================

    def angle_mode_clicked(self, e):

        if self.angle_mode == "RAD":

            self.angle_mode = "DEG"
            self.angle_button.content = "Deg"

        else:

            self.angle_mode = "RAD"
            self.angle_button.content = "Rad"

        self.update()

    # ==========================================
    # 数値の表示形式
    # ==========================================

    def format_number(self, num):

        if num % 1 == 0:
            return int(num)

        else:
            return num

    # ==========================================
    # 四則演算の計算処理
    # ==========================================

    def calculate(self, operand1, operand2, operator):

        if operator == "+":

            return self.format_number(
                operand1 + operand2
            )

        elif operator == "-":

            return self.format_number(
                operand1 - operand2
            )

        elif operator == "*":

            return self.format_number(
                operand1 * operand2
            )

        elif operator == "/":

            if operand2 == 0:
                return "Error"

            else:

                return self.format_number(
                    operand1 / operand2
                )

    # ==========================================
    # リセット
    # ==========================================

    def reset(self):

        self.operator = "+"
        self.operand1 = 0
        self.new_operand = True


# ==========================================
# アプリの起動
# ==========================================

def main(page: ft.Page):

    # アプリ名
    page.title = "APPLEの電卓のパクリ"

    # 背景色
    page.bgcolor = BLACK

    # ダークモード
    page.theme_mode = ft.ThemeMode.DARK

    page.padding = 10

    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER

    page.scroll = ft.ScrollMode.AUTO

    # 電卓の作成
    calc = CalculatorApp()

    # 画面に追加
    page.add(calc)


if __name__ == "__main__":
    ft.run(main)
