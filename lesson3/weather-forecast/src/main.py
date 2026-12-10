
import flet as ft
import requests
from datetime import datetime


# ==========================================
# 気象庁API
# ==========================================

AREA_URL = "http://www.jma.go.jp/bosai/common/const/area.json"

FORECAST_URL = (
    "https://www.jma.go.jp/bosai/forecast/data/forecast/"
)

TIMEOUT = 15


# ==========================================
# 共通関数
# ==========================================

def get_json(url):

    response = requests.get(
        url,
        timeout=TIMEOUT
    )

    response.raise_for_status()

    try:
        return response.json()

    except ValueError as e:
        raise ValueError(
            "取得したデータをJSONとして読み込めませんでした。"
        ) from e


# ==========================================
# エラーメッセージ
# ==========================================

def get_error_message(error):

    if isinstance(error, requests.Timeout):

        return (
            "通信がタイムアウトしました。\n"
            "しばらく待ってから再度お試しください。"
        )

    elif isinstance(error, requests.ConnectionError):

        return (
            "インターネットに接続できません。\n"
            "ネットワークの状態を確認してください。"
        )

    elif isinstance(error, requests.HTTPError):

        status = (
            error.response.status_code
            if error.response is not None
            else "不明"
        )

        return (
            f"APIでエラーが発生しました（HTTP {status}）。\n"
            "時間をおいて再度お試しください。"
        )

    elif isinstance(error, requests.RequestException):

        return (
            "通信中にエラーが発生しました。\n"
            "もう一度お試しください。"
        )

    elif isinstance(error, ValueError):

        return (
            "取得したデータを正しく読み込めませんでした。\n"
            "しばらくしてから再度お試しください。"
        )

    else:

        return (
            "データの処理中に問題が発生しました。\n"
            "別の地域でもお試しください。"
        )


# ==========================================
# 天気コードからアイコンを取得
# ==========================================

def get_weather_icon(code):

    code = str(code)

    if code.startswith("1"):
        return "☀️"

    elif code.startswith("2"):
        return "☁️"

    elif code.startswith("3"):
        return "🌧️"

    elif code.startswith("4"):
        return "❄️"

    else:
        return "🌤️"


# ==========================================
# 日付を表示用に変換
# ==========================================

def format_date(date_text):

    try:

        date = datetime.fromisoformat(
            date_text.replace("Z", "+00:00")
        )

        return date.strftime("%m/%d")

    except (ValueError, TypeError, AttributeError):

        return "日付情報なし"


# ==========================================
# 空欄データの処理
# ==========================================

def safe_value(values, index):

    if index >= len(values):
        return "情報なし"

    value = values[index]

    if value is None or str(value).strip() == "":
        return "情報なし"

    return str(value)


# ==========================================
# メインアプリ
# ==========================================

def main(page: ft.Page):

    # ======================================
    # アプリの基本設定
    # ======================================

    page.title = "そらナビ"

    page.theme_mode = ft.ThemeMode.LIGHT

    page.bgcolor = "#EDF3F8"

    page.padding = 0

    # ======================================
    # 選択中の地域を保存
    # ======================================

    selected_area = {
        "code": None,
        "name": None,
    }

    # ======================================
    # 左側：地域一覧
    # ======================================

    area_status = ft.Text(
        "地域データを取得しています...",
        color="#60758A",
        size=13,
    )

    area_list = ft.Column(
        spacing=5,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )

    # ======================================
    # 右側：地域情報
    # ======================================

    selected_name = ft.Text(
        "地域が選択されていません",
        size=24,
        weight=ft.FontWeight.BOLD,
        color="#183653",
    )

    selected_code = ft.Text(
        "地域コード：未選択",
        size=15,
        color="#60758A",
    )

    forecast_status = ft.Text(
        "地域を選択すると天気予報が表示されます。",
        size=14,
        color="#60758A",
    )

    temperature_status = ft.Text(
        "",
        size=13,
        color="#60758A",
    )

    # 天気予報カード
    forecast_cards = ft.ResponsiveRow(
        spacing=12,
        run_spacing=12,
    )

    # 気温予報カード
    temperature_cards = ft.ResponsiveRow(
        spacing=12,
        run_spacing=12,
    )

    # ======================================
    # 天気予報取得
    # ======================================

    def load_forecast(area_code, area_name):

        # 選択中の地域を保存
        selected_area["code"] = area_code
        selected_area["name"] = area_name

        selected_name.value = area_name

        selected_code.value = (
            "地域コード：" + area_code
        )

        # 前の地域の情報を消去
        forecast_cards.controls.clear()

        temperature_cards.controls.clear()

        # 取得状態を表示
        forecast_status.value = (
            "天気予報を取得しています..."
        )

        temperature_status.value = (
            "気温予報を取得しています..."
        )

        # 通信中はボタンを無効化
        retry_button.disabled = True

        page.update()

        try:

            # ==================================
            # APIから天気予報を取得
            # ==================================

            url = FORECAST_URL + area_code + ".json"

            forecast_data = get_json(url)

            if not isinstance(forecast_data, list):
                raise ValueError("予報データの形式が正しくありません。")

            if not forecast_data:
                raise ValueError("予報データがありません。")

            # ==================================
            # 最新の予報情報
            # ==================================

            latest_forecast = forecast_data[0]

            time_series = latest_forecast.get(
                "timeSeries", []
            )

            # ==================================
            # 天気データを取得
            # ==================================

            weather_series = None

            for series in time_series:

                if any(
                    "weathers" in area
                    or "weatherCodes" in area
                    for area in series.get("areas", [])
                ):

                    weather_series = series

                    break

            # ==================================
            # 降水確率を取得
            # ==================================

            pop_series = None

            for series in time_series:

                if any(
                    "pops" in area
                    for area in series.get("areas", [])
                ):

                    pop_series = series

                    break

            pop_data = {}

            if pop_series:

                for area in pop_series.get("areas", []):

                    code = area.get(
                        "area", {}
                    ).get("code", "")

                    pop_data[code] = {
                        "times": pop_series.get(
                            "timeDefines", []
                        ),
                        "values": area.get(
                            "pops", []
                        ),
                    }

            # ==================================
            # 天気カード作成
            # ==================================

            if weather_series:

                weather_times = weather_series.get(
                    "timeDefines", []
                )

                for weather_area in weather_series.get(
                    "areas", []
                ):

                    area_info = weather_area.get(
                        "area", {}
                    )

                    sub_area_name = area_info.get(
                        "name", "地域名なし"
                    )

                    sub_area_code = area_info.get(
                        "code", ""
                    )

                    weathers = weather_area.get(
                        "weathers", []
                    )

                    weather_codes = weather_area.get(
                        "weatherCodes", []
                    )

                    winds = weather_area.get(
                        "winds", []
                    )

                    # 地域別の降水確率
                    pop_info = pop_data.get(
                        sub_area_code, {}
                    )

                    pop_times = pop_info.get(
                        "times", []
                    )

                    pop_values = pop_info.get(
                        "values", []
                    )

                    daily_controls = []

                    count = max(
                        len(weather_times),
                        len(weathers),
                        len(weather_codes),
                        len(winds),
                    )

                    for i in range(count):

                        date_text = (
                            weather_times[i]
                            if i < len(weather_times)
                            else ""
                        )

                        date_label = format_date(
                            date_text
                        )

                        weather = safe_value(
                            weathers, i
                        )

                        weather_code = safe_value(
                            weather_codes, i
                        )

                        icon = get_weather_icon(
                            weather_code
                        )

                        wind = safe_value(
                            winds, i
                        )

                        # 降水確率を取得
                        daily_pops = []

                        for pop_time, pop_value in zip(
                            pop_times,
                            pop_values,
                        ):

                            if (
                                date_text
                                and str(pop_time)[:10]
                                == str(date_text)[:10]
                                and pop_value is not None
                                and str(pop_value).strip() != ""
                            ):

                                daily_pops.append(
                                    str(pop_value) + "%"
                                )

                        pop_text = (
                            " / ".join(daily_pops)
                            if daily_pops
                            else "情報なし"
                        )

                        # 天気カード
                        daily_controls.append(

                            ft.Container(

                                bgcolor="#F0F5FA",

                                border_radius=12,

                                padding=12,

                                content=ft.Column(
                                    controls=[

                                        ft.Row(
                                            controls=[

                                                ft.Text(
                                                    date_label,
                                                    color="#60758A",
                                                    size=13,
                                                    weight=ft.FontWeight.BOLD,
                                                ),

                                                ft.Container(
                                                    expand=True
                                                ),

                                                ft.Text(
                                                    icon,
                                                    size=30,
                                                ),

                                            ],
                                        ),

                                        ft.Text(
                                            weather,
                                            color="#183653",
                                            size=14,
                                        ),

                                        ft.Text(
                                            "降水確率：" + pop_text,
                                            color="#347DB5",
                                            size=13,
                                        ),

                                        ft.Text(
                                            "風向き：" + wind,
                                            color="#60758A",
                                            size=12,
                                        ),

                                    ],
                                    spacing=6,
                                ),

                            )

                        )

                    # 地域別カード
                    forecast_cards.controls.append(

                        ft.Container(

                            col={
                                "xs": 12,
                                "md": 6,
                            },

                            bgcolor="#FFFFFF",

                            border_radius=16,

                            padding=15,

                            content=ft.Column(
                                controls=[

                                    ft.Text(
                                        sub_area_name,
                                        size=18,
                                        weight=ft.FontWeight.BOLD,
                                        color="#183653",
                                    ),

                                    ft.Divider(
                                        color="#E1E9F0"
                                    ),

                                    *daily_controls,

                                ],
                                spacing=10,
                            ),

                        )

                    )

            # 天気データがない場合
            if not forecast_cards.controls:

                forecast_cards.controls.append(

                    ft.Container(
                        col=12,

                        bgcolor="#FFFFFF",

                        padding=15,

                        border_radius=12,

                        content=ft.Text(
                            "天気予報データがありません。",
                            color="#60758A",
                        ),
                    )

                )

                forecast_status.value = (
                    "この地域の天気予報は現在表示できません。"
                )

            else:

                report_datetime = latest_forecast.get(
                    "reportDatetime", "情報なし"
                )

                forecast_status.value = (
                    "発表日時：" + str(report_datetime)
                )

            # ==================================
            # 最高気温・最低気温を取得
            # ==================================

            temperature_series = None

            for forecast in forecast_data:

                for series in forecast.get(
                    "timeSeries", []
                ):

                    has_temperature = any(

                        "tempsMin" in area
                        or "tempsMax" in area

                        for area in series.get("areas", [])

                    )

                    if has_temperature:

                        temperature_series = series

                        break

                if temperature_series:
                    break

            # ==================================
            # 地点別気温カード
            # ==================================

            if temperature_series:

                temp_times = temperature_series.get(
                    "timeDefines", []
                )

                for temp_area in temperature_series.get(
                    "areas", []
                ):

                    temp_area_name = temp_area.get(
                        "area", {}
                    ).get("name", "地点名なし")

                    temps_min = temp_area.get(
                        "tempsMin", []
                    )

                    temps_max = temp_area.get(
                        "tempsMax", []
                    )

                    # 日付と気温のうち最も多い件数
                    count = max(
                        len(temp_times),
                        len(temps_min),
                        len(temps_max),
                    )

                    temperature_rows = []

                    for i in range(count):

                        date_text = (
                            temp_times[i]
                            if i < len(temp_times)
                            else ""
                        )

                        date_label = format_date(
                            date_text
                        )

                        min_temp = safe_value(
                            temps_min, i
                        )

                        max_temp = safe_value(
                            temps_max, i
                        )

                        # ==================================
                        # 気温表示
                        # ==================================

                        min_text = (
                            "最低 " + min_temp + "℃"
                            if min_temp != "情報なし"
                            else "最低 --"
                        )

                        max_text = (
                            "最高 " + max_temp + "℃"
                            if max_temp != "情報なし"
                            else "最高 --"
                        )

                        temperature_rows.append(

                            ft.Container(

                                bgcolor="#F0F5FA",

                                border_radius=10,

                                padding=10,

                                content=ft.Column(
                                    controls=[

                                        ft.Text(
                                            date_label,
                                            color="#60758A",
                                            size=13,
                                            weight=ft.FontWeight.BOLD,
                                        ),

                                        ft.Row(
                                            controls=[

                                                ft.Text(
                                                    min_text,
                                                    color="#347DB5",
                                                    size=13,
                                                    weight=ft.FontWeight.BOLD,
                                                ),

                                                ft.Text(
                                                    max_text,
                                                    color="#E58A35",
                                                    size=13,
                                                    weight=ft.FontWeight.BOLD,
                                                ),

                                            ],
                                            spacing=12,
                                            wrap=True,
                                        ),

                                    ],
                                    spacing=7,
                                ),

                            )

                        )

                    # 地点別カード
                    if temperature_rows:

                        temperature_cards.controls.append(

                            ft.Container(

                                col={
                                    "xs": 12,
                                    "md": 6,
                                },

                                bgcolor="#FFFFFF",

                                border_radius=16,

                                padding=15,

                                content=ft.Column(
                                    controls=[

                                        ft.Row(
                                            controls=[

                                                ft.Icon(
                                                    ft.Icons.THERMOSTAT,
                                                    color="#E58A35",
                                                    size=22,
                                                ),

                                                ft.Text(
                                                    temp_area_name,
                                                    size=18,
                                                    color="#183653",
                                                    weight=ft.FontWeight.BOLD,
                                                ),

                                            ],
                                            spacing=8,
                                        ),

                                        ft.Divider(
                                            color="#E1E9F0"
                                        ),

                                        *temperature_rows,

                                    ],
                                    spacing=10,
                                ),

                            )

                        )

            # ==================================
            # 気温データがない場合
            # ==================================

            if temperature_cards.controls:

                temperature_status.value = (
                    "地点ごとの最低気温・最高気温"
                )

            else:

                temperature_status.value = (
                    "この地域の気温予報データはありません。"
                )

                temperature_cards.controls.append(

                    ft.Container(
                        col=12,

                        bgcolor="#FFFFFF",

                        border_radius=12,

                        padding=15,

                        content=ft.Text(
                            "気温データは現在取得できません。",
                            color="#60758A",
                        ),

                    )

                )

            print("天気予報の取得に成功しました！")

            print(
                "気温予報の地点数：",
                len(temperature_cards.controls)
            )

        # ==================================
        # 通信エラーの処理
        # ==================================

        except requests.Timeout as e:

            print("タイムアウト：", e)

            show_forecast_error(
                "通信がタイムアウトしました。\n"
                "しばらく待ってから再取得してください。"
            )

        except requests.ConnectionError as e:

            print("接続エラー：", e)

            show_forecast_error(
                "インターネットに接続できません。\n"
                "ネットワークを確認してください。"
            )

        except requests.HTTPError as e:

            print("HTTPエラー：", e)

            show_forecast_error(
                get_error_message(e)
            )

        except requests.RequestException as e:

            print("通信エラー：", e)

            show_forecast_error(
                get_error_message(e)
            )

        except (
            ValueError,
            KeyError,
            TypeError,
        ) as e:

            print("データ処理エラー：", e)

            show_forecast_error(
                get_error_message(e)
            )

        finally:

            # 通信終了後に再取得ボタンを有効化
            retry_button.disabled = False

            page.update()

    # ======================================
    # 天気予報のエラー表示
    # ======================================

    def show_forecast_error(message):

        # エラー時も古いデータは残さない
        forecast_cards.controls.clear()

        temperature_cards.controls.clear()

        forecast_status.value = message

        temperature_status.value = (
            "気温予報を表示できません。"
        )

        print(message)

    # ======================================
    # 再取得ボタン
    # ======================================

    def retry_forecast(e):

        area_code = selected_area["code"]

        area_name = selected_area["name"]

        if area_code and area_name:

            print("天気予報を再取得します。")

            load_forecast(
                area_code,
                area_name,
            )

    retry_button = ft.Button(

        content="予報を再取得",

        icon=ft.Icons.REFRESH,

        on_click=retry_forecast,

        disabled=True,

        bgcolor="#31546D",

        color="#FFFFFF",

    )

    # ======================================
    # 地域選択
    # ======================================

    def select_area(area_code, area_name):

        def on_click(e):

            print("選択した地域：", area_name)

            print("地域コード：", area_code)

            load_forecast(
                area_code,
                area_name,
            )

        return on_click

    # ======================================
    # 地域リストを取得
    # ======================================

    def load_area_list(e=None):

        area_list.controls.clear()

        area_status.value = (
            "地域データを取得しています..."
        )

        area_retry_button.disabled = True

        page.update()

        try:

            data_json = get_json(AREA_URL)

            centers = data_json["centers"]

            offices = data_json["offices"]

            for center_code, center in centers.items():

                office_controls = []

                for office_code in center.get(
                    "children", []
                ):

                    office = offices.get(office_code)

                    if office is None:
                        continue

                    office_name = office.get(
                        "name", "地域名なし"
                    )

                    office_controls.append(

                        ft.ListTile(

                            leading=ft.Icon(
                                ft.Icons.LOCATION_ON,
                                color="#477BA5",
                            ),

                            title=ft.Text(
                                office_name,
                                size=14,
                                color="#263B50",
                            ),

                            subtitle=ft.Text(
                                office_code,
                                size=11,
                                color="#8193A5",
                            ),

                            on_click=select_area(
                                office_code,
                                office_name,
                            ),

                        )

                    )

                area_list.controls.append(

                    ft.ExpansionTile(

                        title=ft.Text(
                            center.get("name", ""),
                            color="#FFFFFF",
                            weight=ft.FontWeight.BOLD,
                        ),

                        subtitle=ft.Text(
                            center_code,
                            color="#D5E1EC",
                            size=11,
                        ),

                        leading=ft.Icon(
                            ft.Icons.MAP,
                            color="#FFFFFF",
                        ),

                        bgcolor="#416781",

                        collapsed_bgcolor="#31546D",

                        text_color="#FFFFFF",

                        collapsed_text_color="#FFFFFF",

                        icon_color="#FFFFFF",

                        collapsed_icon_color="#FFFFFF",

                        controls=office_controls,

                    )

                )

            area_status.value = (
                f"{len(centers)}地方・"
                f"{len(offices)}地域を取得しました"
            )

            print("地域リストの取得に成功しました！")

        except requests.Timeout as e:

            print("地域リストのタイムアウト：", e)

            area_status.value = (
                "地域データの取得がタイムアウトしました。"
                "再取得してください。"
            )

        except requests.ConnectionError as e:

            print("地域リストの接続エラー：", e)

            area_status.value = (
                "インターネット接続を確認してください。"
            )

        except requests.HTTPError as e:

            print("地域リストのHTTPエラー：", e)

            area_status.value = get_error_message(e)

        except requests.RequestException as e:

            print("地域リストの通信エラー：", e)

            area_status.value = get_error_message(e)

        except (
            ValueError,
            KeyError,
            TypeError,
        ) as e:

            print("地域データの処理エラー：", e)

            area_status.value = (
                "地域データを正しく読み込めませんでした。"
            )

        finally:

            area_retry_button.disabled = False

            page.update()

    # ======================================
    # 地域リスト再取得ボタン
    # ======================================

    area_retry_button = ft.TextButton(

        content="地域一覧を再取得",

        icon=ft.Icons.REFRESH,

        on_click=load_area_list,

        style=ft.ButtonStyle(
            color="#FFFFFF"
        ),

    )

    # ======================================
    # 画面構成
    # ======================================

    page.add(

        # ==================================
        # ヘッダー
        # ==================================

        ft.Container(

            bgcolor="#183653",

            padding=20,

            content=ft.Row(
                controls=[

                    ft.Icon(
                        ft.Icons.WB_SUNNY,
                        color="#F9D77E",
                        size=30,
                    ),

                    ft.Column(
                        controls=[

                            ft.Text(
                                "そらナビ",
                                size=23,
                                weight=ft.FontWeight.BOLD,
                                color="#FFFFFF",
                            ),

                            ft.Text(
                                "天気予報アプリ",
                                size=12,
                                color="#C5D8EA",
                            ),

                        ],
                        spacing=2,
                    ),

                ],
            ),

        ),

        # ==================================
        # メイン画面
        # ==================================

        ft.Row(

            expand=True,

            vertical_alignment=ft.CrossAxisAlignment.START,

            controls=[

                # ==================================
                # 左側：地域一覧
                # ==================================

                ft.Container(

                    width=320,

                    bgcolor="#31546D",

                    padding=15,

                    content=ft.Column(
                        controls=[

                            ft.Text(
                                "地域を選択",
                                size=19,
                                weight=ft.FontWeight.BOLD,
                                color="#FFFFFF",
                            ),

                            area_status,

                            area_retry_button,

                            ft.Divider(
                                color="#607F95",
                            ),

                            area_list,

                        ],
                        spacing=10,
                        expand=True,
                    ),

                ),

                # ==================================
                # 右側：天気予報
                # ==================================

                ft.Container(

                    expand=True,

                    padding=25,

                    content=ft.Column(
                        controls=[

                            ft.Text(
                                "WEATHER FORECAST",
                                size=12,
                                color="#7890A5",
                                weight=ft.FontWeight.BOLD,
                            ),

                            selected_name,

                            selected_code,

                            # 発表日時・エラー表示
                            forecast_status,

                            # 再取得ボタン
                            ft.Row(
                                controls=[
                                    retry_button,
                                ],
                            ),

                            ft.Divider(
                                color="#D4E0EA",
                            ),

                            # 天気予報
                            ft.Text(
                                "天気予報",
                                size=19,
                                color="#183653",
                                weight=ft.FontWeight.BOLD,
                            ),

                            forecast_cards,

                            # 気温予報
                            ft.Text(
                                "気温予報",
                                size=19,
                                color="#183653",
                                weight=ft.FontWeight.BOLD,
                            ),

                            temperature_status,

                            ft.Row(
                                controls=[

                                    ft.Text(
                                        "🔵 最低気温",
                                        color="#347DB5",
                                        size=12,
                                    ),

                                    ft.Text(
                                        "🟠 最高気温",
                                        color="#E58A35",
                                        size=12,
                                    ),

                                ],
                                spacing=15,
                                wrap=True,
                            ),

                            temperature_cards,

                        ],
                        spacing=15,
                        scroll=ft.ScrollMode.AUTO,
                    ),

                ),

            ],

        ),

    )

    # ======================================
    # 起動時に地域リストを取得
    # ======================================

    load_area_list()


# ==========================================
# アプリ起動
# ==========================================

if __name__ == "__main__":

    ft.run(main)
