import flet as ft


TRACKS = [
    {
        "title": "Night Pulse",
        "artist": "HediFi Session",
        "album": "Midnight Tape",
        "online": True,
    },
    {
        "title": "Glass Horizon",
        "artist": "Kuro & Co",
        "album": "Quiet Rooms",
        "online": False,
    },
    {
        "title": "Velvet Drift",
        "artist": "Northline",
        "album": "Slow Signals",
        "online": True,
    },
    {
        "title": "Cold Neon",
        "artist": "HediFi Session",
        "album": "Night Drive",
        "online": False,
    },
]

ALBUMS = [
    {"name": "Midnight Tape", "subtitle": "Electronic · 2025"},
    {"name": "Quiet Rooms", "subtitle": "Ambient · Offline"},
    {"name": "Slow Signals", "subtitle": "Chill · 2026"},
    {"name": "Night Drive", "subtitle": "Synth · 2025"},
]


def main(page: ft.Page):
    page.title = "HediFi"
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = "#0E1015"
    page.padding = 0
    page.spacing = 0

    state = {
        "offline": False,
        "favorites": {"Night Pulse"},
        "current_index": 0,
        "is_playing": False,
    }

    status_badge = ft.Container()
    wave_subtitle = ft.Text(
        "Персональный поток под настроение — онлайн и офлайн",
        size=13,
        color="#C9D1D9",
    )
    now_playing_title = ft.Text(
        TRACKS[0]["title"],
        size=15,
        weight=ft.FontWeight.BOLD,
        color="#FFFFFF",
    )
    now_playing_sub = ft.Text(
        f"{TRACKS[0]['artist']} · {TRACKS[0]['album']}",
        size=12,
        color="#9BA3B0",
    )
    play_icon_btn = ft.IconButton(
        icon=ft.Icons.PLAY_ARROW_ROUNDED,
        icon_color="#0E1015",
        bgcolor="#1DB954",
    )

    favorites_column = ft.Column(spacing=8)
    tracks_column = ft.Column(spacing=8)
    albums_row = ft.Row(scroll=ft.ScrollMode.AUTO, spacing=12)

    def refresh_mini_player():
        track = TRACKS[state["current_index"]]
        now_playing_title.value = track["title"]
        mode_label = "Офлайн" if state["offline"] else "Онлайн"
        now_playing_sub.value = f"{track['artist']} · {mode_label}"
        play_icon_btn.icon = (
            ft.Icons.PAUSE_ROUNDED if state["is_playing"] else ft.Icons.PLAY_ARROW_ROUNDED
        )
        page.update()

    def select_track(index: int):
        state["current_index"] = index
        state["is_playing"] = True
        refresh_mini_player()

    def toggle_play(_):
        state["is_playing"] = not state["is_playing"]
        refresh_mini_player()

    play_icon_btn.on_click = toggle_play

    def toggle_favorite(title: str):
        if title in state["favorites"]:
            state["favorites"].remove(title)
        else:
            state["favorites"].add(title)
        rebuild_lists()
        page.update()

    def toggle_offline(e):
        state["offline"] = bool(e.control.value)
        status_badge.content = ft.Text(
            "Офлайн-режим" if state["offline"] else "Онлайн-режим",
            size=12,
            weight=ft.FontWeight.W_600,
            color="#F59E0B" if state["offline"] else "#1DB954",
        )
        status_badge.bgcolor = "#2A2112" if state["offline"] else "#12291B"
        wave_subtitle.value = (
            "Показаны сохранённые треки без сети"
            if state["offline"]
            else "Персональный поток под настроение — онлайн и офлайн"
        )
        rebuild_lists()
        refresh_mini_player()

    def rebuild_lists():
        albums_row.controls.clear()
        for alb in ALBUMS:
            albums_row.controls.append(
                ft.Container(
                    width=148,
                    padding=12,
                    border_radius=14,
                    bgcolor="#171A22",
                    content=ft.Column(
                        spacing=6,
                        controls=[
                            ft.Container(
                                height=92,
                                border_radius=10,
                                bgcolor="#232836",
                                alignment=ft.alignment.center,
                                content=ft.Icon(
                                    ft.Icons.ALBUM_ROUNDED,
                                    size=36,
                                    color="#8B9BB4",
                                ),
                            ),
                            ft.Text(
                                alb["name"],
                                size=14,
                                weight=ft.FontWeight.BOLD,
                                color="#FFFFFF",
                                max_lines=1,
                                overflow=ft.TextOverflow.ELLIPSIS,
                            ),
                            ft.Text(
                                alb["subtitle"],
                                size=12,
                                color="#8D96A5",
                                max_lines=1,
                                overflow=ft.TextOverflow.ELLIPSIS,
                            ),
                        ],
                    ),
                )
            )

        favorites_column.controls.clear()
        fav_items = [
            (idx, t) for idx, t in enumerate(TRACKS) if t["title"] in state["favorites"]
        ]
        if not fav_items:
            favorites_column.controls.append(
                ft.Text(
                    "Нажми на сердечко у трека, чтобы добавить в избранное.",
                    size=13,
                    color="#8D96A5",
                )
            )
        else:
            for idx, track in fav_items:
                favorites_column.controls.append(
                    ft.Container(
                        padding=ft.padding.symmetric(horizontal=12, vertical=8),
                        border_radius=12,
                        bgcolor="#171A22",
                        on_click=lambda _, i=idx: select_track(i),
                        content=ft.Row(
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                            controls=[
                                ft.Column(
                                    spacing=2,
                                    expand=True,
                                    controls=[
                                        ft.Text(
                                            track["title"],
                                            size=14,
                                            weight=ft.FontWeight.W_600,
                                            color="#FFFFFF",
                                        ),
                                        ft.Text(track["artist"], size=12, color="#9BA3B0"),
                                    ],
                                ),
                                ft.IconButton(
                                    icon=ft.Icons.FAVORITE_ROUNDED,
                                    icon_color="#EF4444",
                                    on_click=lambda _, name=track["title"]: toggle_favorite(name),
                                ),
                            ],
                        ),
                    )
                )

        tracks_column.controls.clear()
        for idx, track in enumerate(TRACKS):
            is_fav = track["title"] in state["favorites"]
            tracks_column.controls.append(
                ft.Container(
                    padding=ft.padding.symmetric(horizontal=12, vertical=8),
                    border_radius=12,
                    bgcolor="#171A22",
                    on_click=lambda _, i=idx: select_track(i),
                    content=ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Column(
                                spacing=2,
                                expand=True,
                                controls=[
                                    ft.Text(
                                        track["title"],
                                        size=14,
                                        weight=ft.FontWeight.W_600,
                                        color="#FFFFFF",
                                    ),
                                    ft.Text(
                                        f"{track['artist']} · {'Офлайн' if not track['online'] else 'Онлайн'}",
                                        size=12,
                                        color="#9BA3B0",
                                    ),
                                ],
                            ),
                            ft.IconButton(
                                icon=(
                                    ft.Icons.FAVORITE_ROUNDED
                                    if is_fav
                                    else ft.Icons.FAVORITE_BORDER_ROUNDED
                                ),
                                icon_color="#EF4444" if is_fav else "#8D96A5",
                                on_click=lambda _, name=track["title"]: toggle_favorite(name),
                            ),
                        ],
                    ),
                )
            )

    status_badge.padding = ft.padding.symmetric(horizontal=10, vertical=5)
    status_badge.border_radius = 20
    status_badge.bgcolor = "#12291B"
    status_badge.content = ft.Text(
        "Онлайн-режим",
        size=12,
        weight=ft.FontWeight.W_600,
        color="#1DB954",
    )

    mode_switch = ft.Switch(value=False, active_color="#1DB954", on_change=toggle_offline)

    wave_banner = ft.Container(
        padding=18,
        border_radius=18,
        gradient=ft.LinearGradient(
            begin=ft.alignment.top_left,
            end=ft.alignment.bottom_right,
            colors=["#1E3A5F", "#14213D", "#1DB954"],
        ),
        content=ft.Column(
            spacing=10,
            controls=[
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        status_badge,
                        ft.Row(
                            spacing=6,
                            controls=[
                                ft.Text("Офлайн", size=12, color="#E6EDF3"),
                                mode_switch,
                            ],
                        ),
                    ],
                ),
                ft.Text("My Wave", size=24, weight=ft.FontWeight.BOLD, color="#FFFFFF"),
                wave_subtitle,
            ],
        ),
    )

    body_scroll = ft.ListView(
        expand=True,
        padding=ft.padding.only(left=16, right=16, top=16, bottom=24),
        spacing=20,
        controls=[
            wave_banner,
            ft.Column(
                spacing=10,
                controls=[
                    ft.Text("Альбомы", size=17, weight=ft.FontWeight.BOLD, color="#FFFFFF"),
                    albums_row,
                ],
            ),
            ft.Column(
                spacing=10,
                controls=[
                    ft.Text("Избранное", size=17, weight=ft.FontWeight.BOLD, color="#FFFFFF"),
                    favorites_column,
                ],
            ),
            ft.Column(
                spacing=10,
                controls=[
                    ft.Text("Треки", size=17, weight=ft.FontWeight.BOLD, color="#FFFFFF"),
                    tracks_column,
                ],
            ),
        ],
    )

    mini_player = ft.Container(
        padding=ft.padding.symmetric(horizontal=14, vertical=10),
        bgcolor="#161922",
        border=ft.border.only(top=ft.BorderSide(1, "#242938")),
        content=ft.Row(
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            controls=[
                ft.Column(
                    spacing=2,
                    expand=True,
                    controls=[
                        now_playing_title,
                        now_playing_sub,
                    ],
                ),
                play_icon_btn,
            ],
        ),
    )

    rebuild_lists()
    refresh_mini_player()

    page.add(
        ft.Column(
            expand=True,
            spacing=0,
            controls=[
                body_scroll,
                mini_player,
            ],
        )
    )


ft.app(target=main)
  
