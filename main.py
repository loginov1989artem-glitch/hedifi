import threading
import time
import flet as ft


def main(page: ft.Page):
    page.title = "HediFi"
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = "#0f0f0f"
    page.padding = 16

    current_track = {
        "title": "Выберите трек",
        "artist": "HediFi • Готов к запуску",
        "cover": "https://picsum.photos/seed/hedifi_main/200/200",
        "playing": False,
    }

    sample_tracks = [
        {
            "title": "Midnight Echoes",
            "artist": "Synth Wave",
            "cover": "https://picsum.photos/seed/track1/200/200",
        },
        {
            "title": "Neon Horizon",
            "artist": "Dark Ambient",
            "cover": "https://picsum.photos/seed/track2/200/200",
        },
        {
            "title": "Velvet Rain",
            "artist": "Lo-Fi Beats",
            "cover": "https://picsum.photos/seed/track3/200/200",
        },
    ]

    status_text = ft.Text("", size=12, color="#2ecc71")
    tracks_column = ft.Column(spacing=8)

    mini_cover = ft.Image(
        src=current_track["cover"],
        width=46,
        height=46,
        fit=ft.ImageFit.COVER,
        border_radius=8,
    )
    mini_title = ft.Text(
        current_track["title"],
        size=14,
        weight=ft.FontWeight.BOLD,
        color=ft.Colors.WHITE,
        max_lines=1,
        overflow=ft.TextOverflow.ELLIPSIS,
    )
    mini_artist = ft.Text(
        current_track["artist"],
        size=12,
        color=ft.Colors.GREY_400,
        max_lines=1,
        overflow=ft.TextOverflow.ELLIPSIS,
    )
    play_btn = ft.IconButton(
        icon=ft.Icons.PLAY_ARROW_ROUNDED,
        icon_color=ft.Colors.WHITE,
        icon_size=28,
    )

    def set_track(track, auto_play=True):
        current_track["title"] = track["title"]
        current_track["artist"] = track["artist"]
        current_track["cover"] = track["cover"]
        current_track["playing"] = auto_play

        mini_cover.src = track["cover"]
        mini_title.value = track["title"]
        mini_artist.value = track["artist"]
        play_btn.icon = (
            ft.Icons.PAUSE_ROUNDED if current_track["playing"] else ft.Icons.PLAY_ARROW_ROUNDED
        )
        page.update()

    def toggle_play(e):
        current_track["playing"] = not current_track["playing"]
        play_btn.icon = (
            ft.Icons.PAUSE_ROUNDED if current_track["playing"] else ft.Icons.PLAY_ARROW_ROUNDED
        )
        page.update()

    play_btn.on_click = toggle_play

    def render_tracks(items):
        tracks_column.controls.clear()
        if not items:
            tracks_column.controls.append(
                ft.Text("Ничего не найдено. Попробуйте другой запрос.", size=13, color=ft.Colors.GREY_400)
            )
        else:
            for item in items:
                tracks_column.controls.append(
                    ft.Container(
                        bgcolor="#18181b",
                        border_radius=12,
                        padding=10,
                        on_click=lambda e, t=item: set_track(t, True),
                        content=ft.Row(
                            [
                                ft.Image(
                                    src=item["cover"],
                                    width=48,
                                    height=48,
                                    fit=ft.ImageFit.COVER,
                                    border_radius=8,
                                ),
                                ft.Column(
                                    [
                                        ft.Text(
                                            item["title"],
                                            size=14,
                                            weight=ft.FontWeight.W_600,
                                            color=ft.Colors.WHITE,
                                            max_lines=1,
                                            overflow=ft.TextOverflow.ELLIPSIS,
                                        ),
                                        ft.Text(
                                            item["artist"],
                                            size=12,
                                            color=ft.Colors.GREY_400,
                                            max_lines=1,
                                            overflow=ft.TextOverflow.ELLIPSIS,
                                        ),
                                    ],
                                    spacing=2,
                                    expand=True,
                                ),
                                ft.Icon(ft.Icons.PLAY_ARROW_ROUNDED, color="#2ecc71"),
                            ],
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        ),
                    )
                )
        page.update()

    track_input = ft.TextField(
        hint_text="Название трека",
        bgcolor="#1b1b1e",
        border_color="#2a2a2e",
        focused_border_color="#2ecc71",
        border_radius=10,
        text_style=ft.TextStyle(color=ft.Colors.WHITE),
        hint_style=ft.TextStyle(color=ft.Colors.GREY_500),
    )

    def run_search(e):
        query = (track_input.value or "").strip()
        if not query:
            status_text.value = "Введите название трека."
            page.update()
            return

        status_text.value = f"Ищем «{query}»..."
        page.update()

        def worker():
            # Здесь можно подключить реальный источник поиска с таймаутом
            time.sleep(0.6)
            found = [
                t
                for t in sample_tracks
                if query.lower() in t["title"].lower() or query.lower() in t["artist"].lower()
            ]
            if not found:
                found = [
                    {
                        "title": query,
                        "artist": "Результат поиска",
                        "cover": "https://picsum.photos/seed/search_res/200/200",
                    }
                ]
            status_text.value = f"Найдено треков: {len(found)}"
            render_tracks(found)

        threading.Thread(target=worker, daemon=True).start()

    play_cta_btn = ft.Container(
        content=ft.Text("Играть", size=15, weight=ft.FontWeight.W_600, color=ft.Colors.WHITE),
        bgcolor="#229954",
        padding=ft.padding.symmetric(horizontal=28, vertical=12),
        border_radius=24,
        alignment=ft.alignment.center,
        on_click=run_search,
    )

    my_wave_card = ft.Container(
        bgcolor="#16221b",
        border=ft.border.all(1, "#234230"),
        border_radius=16,
        padding=14,
        on_click=lambda e: set_track(sample_tracks[0], True),
        content=ft.Row(
            [
                ft.Icon(ft.Icons.GRAPHIC_EQ_ROUNDED, color="#2ecc71", size=32),
                ft.Column(
                    [
                        ft.Text("Моя волна", size=17, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                        ft.Text("Поток по настроению", size=12, color=ft.Colors.GREY_400),
                    ],
                    spacing=2,
                    expand=True,
                ),
                ft.Icon(ft.Icons.PLAY_CIRCLE_FILL_ROUNDED, color="#2ecc71", size=36),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        ),
    )

    mini_player = ft.Container(
        bgcolor="#19191d",
        border_radius=14,
        padding=10,
        content=ft.Row(
            [
                mini_cover,
                ft.Column([mini_title, mini_artist], spacing=1, expand=True),
                ft.IconButton(
                    icon=ft.Icons.SKIP_PREVIOUS_ROUNDED,
                    icon_color=ft.Colors.WHITE,
                    on_click=lambda e: set_track(sample_tracks[0], True),
                ),
                play_btn,
                ft.IconButton(
                    icon=ft.Icons.SKIP_NEXT_ROUNDED,
                    icon_color=ft.Colors.WHITE,
                    on_click=lambda e: set_track(sample_tracks[1], True),
                ),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        ),
    )

    header = ft.Column(
        [
            ft.Row(
                [
                    ft.Icon(ft.Icons.MUSIC_NOTE_ROUNDED, color=ft.Colors.WHITE, size=26),
                    ft.Text("HediFi", size=24, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
                ],
                alignment=ft.MainAxisAlignment.CENTER,
                spacing=6,
            ),
            track_input,
            ft.Row([play_cta_btn], alignment=ft.MainAxisAlignment.CENTER),
            status_text,
        ],
        spacing=12,
    )

    scrollable_body = ft.Column(
        [
            header,
            my_wave_card,
            ft.Text("Подборки и треки", size=16, weight=ft.FontWeight.BOLD, color=ft.Colors.WHITE),
            tracks_column,
        ],
        spacing=14,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )

    render_tracks(sample_tracks)
    page.add(ft.Column([scrollable_body, mini_player], expand=True, spacing=10))


ft.app(target=main)
    
