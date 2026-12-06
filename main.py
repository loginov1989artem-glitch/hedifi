import flet as ft


TRACKS = [
    {
        "title": "Если бы у меня были бы крылья",
        "artist": "Кишлак",
        "album": "Night Drive",
        "source": "SoundCloud",
        "duration": "03:18",
        "online": True,
        "favorite": True,
        "recent": True,
        "playlist": "Кишлак все треки",
    },
    {
        "title": "Ты меня не любишь",
        "artist": "Кишлак",
        "album": "Midnight Tape",
        "source": "Spotify",
        "duration": "02:54",
        "online": False,
        "favorite": True,
        "recent": True,
        "playlist": "Кишлак",
    },
    {
        "title": "Кругосветка в рамках черепной...",
        "artist": "Кишлак",
        "album": "Slow Signals",
        "source": "SoundCloud",
        "duration": "03:42",
        "online": True,
        "favorite": False,
        "recent": True,
        "playlist": "Кишлак все треки",
    },
    {
        "title": "Night Pulse",
        "artist": "HediFi Session",
        "album": "SAYLES",
        "source": "Spotify",
        "duration": "04:05",
        "online": False,
        "favorite": True,
        "recent": False,
        "playlist": "капсайз все песни",
    },
]

RELEASES = [
    {"title": "SAYLES, S.A.Y.,", "artist": "SAYLES", "color": "#EAB308", "online": True, "track_idx": 3},
    {"title": "WOOB WOOB", "artist": "Future Fire, Titomahi", "color": "#2563EB", "online": False, "track_idx": 1},
    {"title": "Obsessi...", "artist": "Lastfrag...", "color": "#DC2626", "online": True, "track_idx": 0},
]

PLAYLISTS = [
    {"id": "favorites", "title": "Любимые", "author": "Избранные треки", "color": "#991B1B", "online": False},
    {"id": "kislak_all", "title": "Кишлак все треки", "author": "ivvedin", "color": "#374151", "online": True},
    {"id": "kislak", "title": "Кишлак", "author": "Кишлак ☆", "color": "#4B5563", "online": False},
    {"id": "capsized", "title": "капсайз все песни", "author": "HediFi", "color": "#6D28D9", "online": True},
]

SEARCH_HISTORY = [
    "если бы у меня были бы крылья",
    "ты меня не любишь кишлак",
    "ты мен",
    "кругосветка в рамках черепной",
]

SERVICES = ["Все", "SoundCloud", "Spotify", "VK", "Yandex", "YouTube", "Deezer"]


def main(page: ft.Page):
    page.title = "HediFi"
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = "#0C0D10"
    page.padding = 0
    page.spacing = 0

    state = {
        "tab": "wave",  # wave | library | search | profile | playlist_detail
        "active_playlist_id": "favorites",
        "lib_filter": "playlists",  # all | playlists
        "service_filter": "Все",
        "offline": False,
        "wave_mode": "Обычная",
        "current_track": 0,
        "playing": False,
        "progress": 0.35,
        "search_query": "",
        "notifications": False,
        "service_selected": "Spotify",
    }

    content_column = ft.Column(expand=True, spacing=0)

    def current_track_obj():
        return TRACKS[state["current_track"]]

    def play_track(index: int):
        state["current_track"] = index % len(TRACKS)
        state["playing"] = True
        state["progress"] = 0.15
        render()

    def next_track(_=None):
        state["current_track"] = (state["current_track"] + 1) % len(TRACKS)
        state["playing"] = True
        state["progress"] = 0.10
        render()

    def prev_track(_=None):
        state["current_track"] = (state["current_track"] - 1) % len(TRACKS)
        state["playing"] = True
        state["progress"] = 0.10
        render()

    def toggle_play(_=None):
        state["playing"] = not state["playing"]
        if state["playing"] and state["progress"] < 0.1:
            state["progress"] = 0.25
        render()

    def toggle_favorite(index: int):
        TRACKS[index]["favorite"] = not TRACKS[index]["favorite"]
        render()

    def open_playlist(playlist_id: str):
        state["active_playlist_id"] = playlist_id
        state["tab"] = "playlist_detail"
        render()

    def set_tab(tab_name: str):
        state["tab"] = tab_name
        render()

    def get_playlist_tracks(playlist_id: str):
        if playlist_id == "favorites":
            items = [(i, t) for i, t in enumerate(TRACKS) if t["favorite"]]
        elif playlist_id == "downloaded":
            items = [(i, t) for i, t in enumerate(TRACKS) if not t["online"]]
        else:
            pl = next((p for p in PLAYLISTS if p["id"] == playlist_id), None)
            title = pl["title"] if pl else ""
            items = [(i, t) for i, t in enumerate(TRACKS) if t["playlist"] == title]
            if not items:
                items = [(i, t) for i, t in enumerate(TRACKS)]

        if state["offline"]:
            items = [(i, t) for i, t in items if not t["online"]]
        return items

    def card_box(title: str, subtitle: str, bg: str, on_click_fn, width: int | None = None):
        return ft.Container(
            width=width,
            on_click=on_click_fn,
            content=ft.Column(
                spacing=6,
                controls=[
                    ft.Container(
                        height=116 if width else 156,
                        border_radius=14,
                        bgcolor=bg,
                        alignment=ft.Alignment(0, 0),
                        content=ft.Icon(ft.Icons.MUSIC_NOTE_ROUNDED, size=34, color="#FFFFFF"),
                    ),
                    ft.Text(
                        title,
                        size=13,
                        weight=ft.FontWeight.BOLD,
                        color="#FFFFFF",
                        max_lines=1,
                        overflow=ft.TextOverflow.ELLIPSIS,
                    ),
                    ft.Text(
                        subtitle,
                        size=11,
                        color="#9CA3AF",
                        max_lines=1,
                        overflow=ft.TextOverflow.ELLIPSIS,
                    ),
                ],
            ),
        )

    def track_tile(idx: int, t: dict):
        is_current = idx == state["current_track"]
        return ft.Container(
            padding=ft.Padding(left=12, top=10, right=12, bottom=10),
            border_radius=12,
            bgcolor="#1E2430" if is_current else "#16181D",
            on_click=lambda _, i=idx: play_track(i),
            content=ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
                controls=[
                    ft.Column(
                        spacing=2,
                        expand=True,
                        controls=[
                            ft.Text(
                                t["title"],
                                size=14,
                                weight=ft.FontWeight.BOLD if is_current else ft.FontWeight.W_600,
                                color="#22C55E" if is_current else "#FFFFFF",
                                max_lines=1,
                                overflow=ft.TextOverflow.ELLIPSIS,
                            ),
                            ft.Text(
                                f"{t['artist']} · {t['source']} · {t['duration']} · {'Офлайн' if not t['online'] else 'Онлайн'}",
                                size=11,
                                color="#9CA3AF",
                                max_lines=1,
                                overflow=ft.TextOverflow.ELLIPSIS,
                            ),
                        ],
                    ),
                    ft.Row(
                        spacing=6,
                        controls=[
                            ft.Container(
                                padding=6,
                                on_click=lambda _, i=idx: play_track(i),
                                content=ft.Icon(
                                    ft.Icons.PAUSE_CIRCLE_FILLED_ROUNDED
                                    if (is_current and state["playing"])
                                    else ft.Icons.PLAY_CIRCLE_FILLED_ROUNDED,
                                    color="#FFFFFF",
                                    size=24,
                                ),
                            ),
                            ft.Container(
                                padding=6,
                                on_click=lambda _, i=idx: toggle_favorite(i),
                                content=ft.Icon(
                                    ft.Icons.FAVORITE_ROUNDED
                                    if t["favorite"]
                                    else ft.Icons.FAVORITE_BORDER_ROUNDED,
                                    color="#EF4444" if t["favorite"] else "#9CA3AF",
                                    size=22,
                                ),
                            ),
                        ],
                    ),
                ],
            ),
        )

    def build_playlist_detail_screen():
        pid = state["active_playlist_id"]
        if pid == "favorites":
            pl_title = "Любимые"
            pl_sub = "Твои сохранённые треки"
            pl_color = "#991B1B"
        elif pid == "downloaded":
            pl_title = "Скачанные"
            pl_sub = "Доступны без интернета"
            pl_color = "#1F2937"
        else:
            pl = next((p for p in PLAYLISTS if p["id"] == pid), PLAYLISTS[0])
            pl_title = pl["title"]
            pl_sub = pl["author"]
            pl_color = pl["color"]

        items = get_playlist_tracks(pid)

        def play_all(_):
            if items:
                play_track(items[0][0])

        header = ft.Container(
            padding=16,
            border_radius=18,
            bgcolor=pl_color,
            content=ft.Column(
                spacing=12,
                controls=[
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        controls=[
                            ft.Container(
                                padding=ft.Padding(left=10, top=6, right=12, bottom=6),
                                border_radius=12,
                                bgcolor="#111318",
                                on_click=lambda _: set_tab("library"),
                                content=ft.Row(
                                    spacing=4,
                                    controls=[
                                        ft.Icon(ft.Icons.ARROW_BACK_ROUNDED, color="#FFFFFF", size=18),
                                        ft.Text("Назад", size=13, color="#FFFFFF"),
                                    ],
                                ),
                            ),
                            ft.Text(f"{len(items)} треков", size=13, color="#F3F4F6"),
                        ],
                    ),
                    ft.Text(pl_title, size=26, weight=ft.FontWeight.BOLD, color="#FFFFFF"),
                    ft.Text(pl_sub, size=13, color="#E5E7EB"),
                    ft.Container(
                        width=156,
                        height=40,
                        border_radius=20,
                        bgcolor="#FFFFFF",
                        alignment=ft.Alignment(0, 0),
                        on_click=play_all,
                        content=ft.Row(
                            alignment=ft.MainAxisAlignment.CENTER,
                            spacing=6,
                            controls=[
                                ft.Icon(ft.Icons.PLAY_ARROW_ROUNDED, color="#0C0D10", size=20),
                                ft.Text(
                                    "Включить всё",
                                    size=13,
                                    weight=ft.FontWeight.BOLD,
                                    color="#0C0D10",
                                ),
                            ],
                        ),
                    ),
                ],
            ),
        )

        rows = [track_tile(idx, t) for idx, t in items]
        if not rows:
            rows.append(
                ft.Container(
                    padding=16,
                    border_radius=12,
                    bgcolor="#16181D",
                    content=ft.Text(
                        "В этом режиме треков нет. Отключи «Офлайн» или добавь треки в «Любимые».",
                        size=13,
                        color="#9CA3AF",
                    ),
                )
            )

        return ft.ListView(
            expand=True,
            spacing=10,
            padding=ft.Padding(left=16, top=14, right=16, bottom=16),
            controls=[header, *rows],
        )

    def build_wave_screen():
        fav_count = sum(1 for t in TRACKS if t["favorite"])
        recent_count = sum(1 for t in TRACKS if t["recent"])

        def cycle_wave_mode(_):
            state["wave_mode"] = "Спокойная" if state["wave_mode"] == "Обычная" else "Обычная"
            render()

        def start_wave(_):
            play_track(state["current_track"])

        hero = ft.Container(
            padding=ft.Padding(left=16, top=14, right=16, bottom=18),
            bgcolor="#1A1C1E",
            content=ft.Column(
                spacing=14,
                controls=[
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.START,
                        controls=[
                            ft.Text(
                                "Моя\nволна",
                                size=34,
                                weight=ft.FontWeight.BOLD,
                                color="#FFFFFF",
                            ),
                            ft.Container(
                                padding=8,
                                on_click=lambda _: set_tab("profile"),
                                content=ft.Icon(
                                    ft.Icons.NOTIFICATIONS_ROUNDED,
                                    color="#FFFFFF",
                                    size=24,
                                ),
                            ),
                        ],
                    ),
                    ft.Row(
                        alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        vertical_alignment=ft.CrossAxisAlignment.CENTER,
                        controls=[
                            ft.Column(
                                spacing=8,
                                controls=[
                                    ft.Container(
                                        width=164,
                                        height=164,
                                        border_radius=18,
                                        bgcolor="#2D2A4A",
                                        alignment=ft.Alignment(0, 0),
                                        on_click=start_wave,
                                        content=ft.Icon(
                                            ft.Icons.GRAPHIC_EQ_ROUNDED,
                                            size=56,
                                            color="#F472B6",
                                        ),
                                    ),
                                    ft.Container(
                                        padding=ft.Padding(left=4, top=2, right=4, bottom=2),
                                        on_click=cycle_wave_mode,
                                        content=ft.Row(
                                            spacing=6,
                                            controls=[
                                                ft.Icon(ft.Icons.TUNE_ROUNDED, size=16, color="#E5E7EB"),
                                                ft.Text(state["wave_mode"], size=13, color="#E5E7EB"),
                                            ],
                                        ),
                                    ),
                                ],
                            ),
                            ft.Column(
                                spacing=16,
                                horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                                controls=[
                                    ft.Container(
                                        width=74,
                                        height=74,
                                        border_radius=37,
                                        bgcolor="#374151",
                                        alignment=ft.Alignment(0, 0),
                                        on_click=lambda _: set_tab("search"),
                                        content=ft.Icon(ft.Icons.SEARCH_ROUNDED, size=32, color="#E5E7EB"),
                                    ),
                                    ft.Container(
                                        width=74,
                                        height=74,
                                        border_radius=37,
                                        bgcolor="#26292E",
                                        alignment=ft.Alignment(0, 0),
                                        on_click=lambda _: open_playlist("favorites"),
                                        content=ft.Icon(ft.Icons.FAVORITE_ROUNDED, size=30, color="#F87171"),
                                    ),
                                    ft.Container(
                                        width=74,
                                        height=74,
                                        border_radius=37,
                                        bgcolor="#FFFFFF",
                                        alignment=ft.Alignment(0, 0),
                                        on_click=start_wave,
                                        content=ft.Icon(
                                            ft.Icons.PAUSE_ROUNDED if state["playing"] else ft.Icons.PLAY_ARROW_ROUNDED,
                                            size=36,
                                            color="#0C0D10",
                                        ),
                                    ),
                                ],
                            ),
                        ],
                    ),
                ],
            ),
        )

        quick_chips = ft.Row(
            spacing=10,
            controls=[
                ft.Container(
                    expand=True,
                    padding=10,
                    border_radius=14,
                    bgcolor="#181A1F",
                    on_click=lambda _: open_playlist("kislak_all"),
                    content=ft.Row(
                        spacing=10,
                        controls=[
                            ft.Container(
                                width=42,
                                height=42,
                                border_radius=8,
                                bgcolor="#312E81",
                                alignment=ft.Alignment(0, 0),
                                content=ft.Icon(ft.Icons.HISTORY_ROUNDED, size=20, color="#FFFFFF"),
                            ),
                            ft.Column(
                                spacing=2,
                                controls=[
                                    ft.Text("Недавние", size=13, weight=ft.FontWeight.BOLD, color="#FFFFFF"),
                                    ft.Text(f"{recent_count} треков", size=11, color="#9CA3AF"),
                                ],
                            ),
                        ],
                    ),
                ),
                ft.Container(
                    expand=True,
                    padding=10,
                    border_radius=14,
                    bgcolor="#181A1F",
                    on_click=lambda _: open_playlist("favorites"),
                    content=ft.Row(
                        spacing=10,
                        controls=[
                    
