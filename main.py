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
            "id": "night_drive",
            "title": "Night Drive",
            "artist": "Synthwave Masters",
            "cover": "https://picsum.photos/seed/hedifi_wave1/300/300",
        },
        {
            "id": "lofi_rain",
            "title": "Lo-Fi Rain",
            "artist": "Chill Beats Crew",
            "cover": "https://picsum.photos/seed/hedifi_wave2/300/300",
        },
        {
            "id": "deep_focus",
            "title": "Deep Focus",
            "artist": "Ambient Lounge",
            "cover": "https://picsum.photos/seed/hedifi_wave3/300/300",
        },
        {
            "id": "future_pulse",
            "title": "Future Pulse",
            "artist": "Galactic Groove",
            "cover": "https://picsum.photos/seed/hedifi_wave4/300/300",
        },
    ]

    favorites_ids = ["night_drive"]
    active_queue = tracks
    queue_source_name = "Подборки"

    state = {
        "index": 0,
        "playing": True,
        "mood": "Спокойный поток",
    }

    moods = ["Спокойный поток", "Ночной драйв", "Фокус"]
    mood_idx = 0

    status_label = ft.Text(
        "Волна активна • Автоподбор треков",
        size=
    
