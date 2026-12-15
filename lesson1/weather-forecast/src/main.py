import json
from pathlib import Path
import flet as ft
import requests

# アセットディレクトリのパス設定（src/assets 直下を参照）
ASSETS_DIR = Path(__file__).parent / "assets"

# ローカルの「天気コード.json」を読み込む
with open(ASSETS_DIR / "天気コード.json", encoding="utf-8") as f:
    WEATHER_CODES = json.load(f)


def fetch_area_data():
    """気象庁APIから地方(centers)と都道府県(offices)の階層データを取得"""
    url = "http://www.jma.go.jp/bosai/common/const/area.json"
    data = requests.get(url).json()
    return data["centers"], data["offices"]


def resolve_icon_src(icon_name: str) -> str:
    """ローカル(src/assets/)直下にSVGがあればそのファイル名を、なければ気象庁URLを返す"""
    if (ASSETS_DIR / icon_name).exists():
        return icon_name
    return f"https://www.jma.go.jp/bosai/forecast/img/{icon_name}"


def fetch_weekly_forecast(office_code: str):
    """指定した地域コードの週間天気予報（天気・アイコン・最低/最高気温）を取得"""
    url = f"https://www.jma.go.jp/bosai/forecast/data/forecast/{office_code}.json"
    res = requests.get(url).json()

    # res[1] が週間予報データ
    weekly_data = res[1]["timeSeries"]

    # [0]: 日付と天気コード
    dates = weekly_data[0]["timeDefines"]
    weather_area = weekly_data[0]["areas"][0]
    weather_codes = weather_area["weatherCodes"]

    # [1]: 最低気温・最高気温
    temp_area = weekly_data[1]["areas"][0]
    temps_min = temp_area.get("tempsMin", [])
    temps_max = temp_area.get("tempsMax", [])

    forecasts = []
    for i, date_str in enumerate(dates):
        code = weather_codes[i]
        # 天気コード.json からアイコン名と日本語の天気を取得
        info = WEATHER_CODES.get(code, ["100.svg", "", "", "不明", ""])
        icon_name = info[0]
        weather_text = info[3]

        # 当日など最低/最高気温が空文字("")の場合のハンドリング
        t_min = (
            temps_min[i]
            if i < len(temps_min) and temps_min[i] != ""
            else "-"
        )
        t_max = (
            temps_max[i]
            if i < len(temps_max) and temps_max[i] != ""
            else "-"
        )

        forecasts.append({
            "date": date_str[:10],  # YYYY-MM-DD
            "weather": weather_text,
            "icon_src": resolve_icon_src(icon_name),
            "temp_min": t_min,
            "temp_max": t_max,
        })

    return weather_area["area"]["name"], forecasts


def main(page: ft.Page):
    page.title = "天気予報アプリ"
    page.padding = 0
    page.bgcolor = "#B0BEC5"

    # 透明度付きカラーを定義（最新Flet対応）
    white_70 = ft.Colors.with_opacity(0.7, ft.Colors.WHITE)
    white_60 = ft.Colors.with_opacity(0.6, ft.Colors.WHITE)
    white_24 = ft.Colors.with_opacity(0.24, ft.Colors.WHITE)
    black_26 = ft.Colors.with_opacity(0.26, ft.Colors.BLACK)

    # 上部AppBar
    page.appbar = ft.AppBar(
        leading=ft.Icon(ft.Icons.WB_SUNNY, color=ft.Colors.WHITE),
        title=ft.Text(
            "天気予報", color=ft.Colors.WHITE, weight=ft.FontWeight.BOLD
        ),
        bgcolor="#311B92",
    )

    centers, offices = fetch_area_data()

    # 右側の天気カード表示エリア（ResponsiveRowを使用）
    forecast_row = ft.ResponsiveRow(spacing=15, run_spacing=15)
    selected_area_title = ft.Text(
        "左のメニューから地域を選択してください",
        size=18,
        weight=ft.FontWeight.BOLD,
        color="#263238",
    )

    def on_select_office(e):
        """都道府県(ListTile)がクリックされた時の処理"""
        office_code = e.control.data
        office_name = e.control.title.value

        try:
            sub_area_name, forecasts = fetch_weekly_forecast(office_code)
            selected_area_title.value = (
                f"{office_name}（{sub_area_name}）の週間天気予報"
            )
            forecast_row.controls.clear()

            for item in forecasts:
                card = ft.Container(
                    col={"xs": 6, "sm": 4, "md": 3},
                    bgcolor=ft.Colors.WHITE,
                    border_radius=12,
                    padding=15,
                    shadow=ft.BoxShadow(blur_radius=4, color=black_26),
                    content=ft.Column(
                        horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                        spacing=8,
                        controls=[
                            ft.Text(
                                item["date"],
                                weight=ft.FontWeight.BOLD,
                                size=14,
                            ),
                            ft.Image(
                                src=item["icon_src"], width=64, height=64
                            ),
                            ft.Text(
                                item["weather"],
                                size=13,
                                text_align=ft.TextAlign.CENTER,
                            ),
                            ft.Row(
                                alignment=ft.MainAxisAlignment.CENTER,
                                spacing=8,
                                controls=[
                                    ft.Text(
                                        f"{item['temp_min']}℃",
                                        color=ft.Colors.BLUE,
                                        weight=ft.FontWeight.BOLD,
                                    ),
                                    ft.Text("/", color=ft.Colors.GREY),
                                    ft.Text(
                                        f"{item['temp_max']}℃",
                                        color=ft.Colors.RED,
                                        weight=ft.FontWeight.BOLD,
                                    ),
                                ],
                            ),
                        ],
                    ),
                )
                forecast_row.controls.append(card)
        except Exception as err:
            selected_area_title.value = f"データの取得に失敗しました ({err})"
            forecast_row.controls.clear()

        page.update()

    # 左側の地域リスト構築（ExpansionTile + ListTile）
    sidebar_items = [
        ft.Container(
            padding=ft.Padding.only(left=16, top=12, bottom=4),
            content=ft.Text("地域を選択", color=white_70, size=13),
        ),
        ft.Divider(color=white_24, height=1),
    ]

    for center_code, center_info in centers.items():
        office_tiles = []
        for child_code in center_info["children"]:
            if child_code in offices:
                office_name = offices[child_code]["name"]
                office_tiles.append(
                    ft.ListTile(
                        title=ft.Text(
                            office_name, color=ft.Colors.WHITE, size=14
                        ),
                        subtitle=ft.Text(
                            child_code, color=white_60, size=11
                        ),
                        data=child_code,
                        on_click=on_select_office,
                    )
                )

        sidebar_items.append(
            ft.ExpansionTile(
                title=ft.Text(
                    center_info["name"], color=ft.Colors.WHITE, size=14
                ),
                subtitle=ft.Text(
                    center_code, color=white_60, size=11
                ),
                icon_color=ft.Colors.WHITE,
                collapsed_icon_color=white_70,
                controls=office_tiles,
            )
        )

    # 左側サイドバーのコンテナ
    sidebar = ft.Container(
        width=260,
        bgcolor="#546E7A",
        content=ft.ListView(controls=sidebar_items, expand=True),
    )

    # 右側メインエリアのコンテナ
    main_area = ft.Container(
        expand=True,
        padding=25,
        content=ft.Column(
            scroll=ft.ScrollMode.AUTO,
            spacing=20,
            controls=[
                selected_area_title,
                forecast_row,
            ],
        ),
    )

    page.add(
        ft.Row(
            expand=True,
            spacing=0,
            controls=[sidebar, main_area],
        )
    )


if __name__ == "__main__":
    # src/assets をアセットディレクトリとして指定し、ft.run で起動
    ft.run(main, assets_dir=str(ASSETS_DIR))