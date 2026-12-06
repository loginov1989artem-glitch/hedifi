import threading
import time
import flet as ft


def main(page: ft.Page):
    page.title = "HediFi"
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = "#0d0f0e"
    page.padding = 14

    tracks = [
        {
            "title": "Night Drive",
            "artist": "Synthwave Masters",
            "cover": "https://picsum.photos/seed/hedifi_wave1/300/300",
        },
        {
            "title": "Lo-Fi Rain",
            "artist": "Chill Beats Crew",
            "cover": "https://picsum.photos/seed/hedifi_wave2/300/300",
        },
        {
            "title": "Deep Focus",
            "artist": "Ambient Lounge",
            "cover": "https://picsum.photos/seed/hedifi_wave3/300/300",
        },
        {
            "title": "Future Pulse",
            "artist": "Galactic Groove",
            "cover": "https://picsum.photos/seed/hedifi_wave4/300/300",
        },
    ]

    state = {
        "index": 0,
        "playing": True,
        "mood": "Спокойный поток",
    }

    moods = ["Спокойный поток", "Ночной драйв", "Фокус"]
    mood_idx = 0

    status_label = ft.Text(
        "Волна активна • Автоподбор треков",
        size=12,
        color="#2ecc71",
    )

    mini_cover = ft.Image(
        src=tracks[0]["cover"],
        width=48,
        height=48,
        fit=ft.BoxFit.COVER,
        border_radius=8,
    )
    mini_title = ft.Text(
        tracks[0]["title"],
        size=14,
        weight=ft.FontWeight.BOLD,
        color=ft.Colors.WHITE,
        max_lines=1,
        overflow=ft.TextOverflow.ELLIPSIS,
    )
    mini_artist = ft.Text(
        tracks[0]["artist"],
        size=12,
        color=ft.Colors.GREY_400,
        max_lines=1,
        overflow=ft.TextOverflow.ELLIPSIS,
    )
    play_icon_btn = ft.IconButton(
        icon=ft.Icons.PAUSE_ROUNDED,
        icon_color=ft.Colors.WHITE,
        icon_size=28,
    )

    def sync_player():
        track = tracks[state["index"]]
        mini_cover.src = track["cover"]
        mini_title.value = track["title"]
        mini_artist.value = track["artist"]
        play_icon_btn.icon = (
            ft.Icons.PAUSE_ROUNDED if state["playing"] else ft.Icons.PLAY_ARROW_ROUNDED
        )
        page.update()

    def play_track(idx: int):
        state["index"] = idx % len(tracks)
        state["playing"] = True
        status_label.value = f"Играет: {tracks[state['index']]['title']} ({state['mood']})"
        sync_player()

    def toggle_play(e):
        state["playing"] = not state["playing"]
        status_label.value = (
            f"Пауза: {tracks[state['index']]['title']}"
            if
    
