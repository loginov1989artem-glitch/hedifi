
import flet as ft

def main(page: ft.Page):
    page.title = "HediFi"
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = "#111111"
    page.vertical_alignment = ft.MainAxisAlignment.CENTER
    page.horizontal_alignment = ft.CrossAxisAlignment.CENTER
    page.padding = 20

    title = ft.Text(
        "🎵 HediFi",
        size=32,
        weight=ft.FontWeight.BOLD,
        color=ft.Colors.WHITE
    )

    query_input = ft.TextField(
        hint_text="Название трека",
        width=300,
        border_radius=10,
        bgcolor="#1e1e1e",
        border_color="#333333",
        color=ft.Colors.WHITE
    )

    result_text = ft.Text("", size=16, color="#1db954")

    def search_click(e):
        if query_input.value and query_input.value.strip():
            result_text.value = f"Ищем: {query_input.value.strip()}..."
            page.update()

    search_btn = ft.ElevatedButton(
        "Играть",
        on_click=search_click,
        bgcolor="#1db954",
        color=ft.Colors.WHITE,
        width=160,
        height=45
    )

    page.add(
        title,
        ft.Container(height=15),
        query_input,
        ft.Container(height=10),
        search_btn,
        ft.Container(height=15),
        result_text
    )

ft.run(main)
