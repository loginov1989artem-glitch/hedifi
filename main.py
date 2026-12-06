import threading
import flet as ft
import flet_audio as fta
import yt_dlp


def main(page: ft.Page):
    page.title = "HediFi"
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = "#0f0f0f"
    page.padding = 0

    current_queue = []
    current_index = [-1]
    is_playing = [False]
    liked_tracks = []
    recent_tracks = []
    search_history = [
        "кишлак",
        "капсайз",
        "если бы у меня были крылья",
    ]
    active_tab = [0]

    def on_audio_state_changed(e):
        if str(e.data) == "completed" or e.data == fta.AudioState.COMPLETED:
            play_next()

    audio = fta.Audio(autoplay=False, on_state_changed=on_audio_state_changed)
    page.overlay.append(audio)

    mini_cover = ft.Image(
        src="https://placeholder.com♪",
        width=44,
        height=44,
        border_radius=8,
        fit=ft.ImageFit.COVER,
    )
    mini_title = ft.Text(
        "Выберите трек",
        size=14,
        weight=ft.FontWeight.BOLD,
        color=ft.Colors.WHITE,
        max_lines=1,
        overflow=ft.TextOverflow.ELLIPSIS,
    )
    mini_artist = ft.Text(
        "SoundCloud • Нон-стоп",
        size=11,
        color=ft.Colors.GREY_400,
        max_lines=1,
        overflow=ft.TextOverflow.ELLIPSIS,
    )
    status_bar = ft.Text("", size=11, color="#ff5500")

    def is_liked(track):
        return any(t["id"] == track["id"] for t in liked_tracks)

    def toggle_like_current(e):
        if not (0 <= current_index[0] < len(current_queue)):
            return
        track = current_queue[current_index[0]]
        if is_liked(track):
            liked_tracks[:] = [t for t in liked_tracks if t["id"] != track["id"]]
            mini_like_btn.icon = ft.Icons.FAVORITE_BORDER
            mini_like_btn.icon_color = ft.Colors.GREY_400
        else:
            liked_tracks.insert(0, track)
            mini_like_btn.icon = ft.Icons.FAVORITE
            mini_like_btn.icon_color = "#ff3b30"
        if active_tab[0] in (0, 1):
            render_screen()
        page.update()

    mini_like_btn = ft.IconButton(
        icon=ft.Icons.FAVORITE_BORDER,
        icon_color=ft.Colors.GREY_400,
        icon_size=20,
        on_click=toggle_like_current,
    )

    def play_track_from_list(track_list, index):
        if not (0 <= index < len(track_list)):
            return
        current_queue.clear()
        current_queue.extend(track_list)
        current_index[0] = index
        track = current_queue[index]

        recent_tracks[:] = [t for t in recent_tracks if t["id"] != track["id"]]
        recent_tracks.insert(0, track)
        if len(recent_tracks) > 50:
            recent_tracks.pop()

        mini_title.value = track["title"]
        mini_artist.value = track["artist"]
        if track.get("cover"):
            mini_cover.src = track["cover"]

        mini_like_btn.icon = ft.Icons.FAVORITE if is_liked(track) else ft.Icons.FAVORITE_BORDER
        mini_like_btn.icon_color = "#ff3b30" if is_liked(track) else ft.Colors.GREY_400

        if track.get("local"):
            audio.src = track["url"]
            audio.autoplay = True
            is_playing[0] = True
            mini_play_btn.icon = ft.Icons.PAUSE
            status_bar.value = ""
            page.update()
            return

        status_bar.value = "Загрузка полного трека из SoundCloud..."
        page.update()

        def fetch_and_play():
            try:
                ydl_opts = {
                    "format": "bestaudio/best",
                    "quiet": True,
                    "no_warnings": True,
                }
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    info = ydl.extract_info(track["webpage_url"], download=False)
                    stream_url = info.get("url")
                    thumb = info.get("thumbnail")

                if stream_url:
                    if thumb:
                        track["cover"] = thumb
                        mini_cover.src = thumb
                    audio.src = stream_url
                    audio.autoplay = True
                    is_playing[0] = True
                    mini_play_btn.icon = ft.Icons.PAUSE
                    status_bar.value = ""
                else:
                    status_bar.value = "Поток недоступен, переключаем дальше..."
                    page.update()
                    play_next()
                    return
            except Exception:
                status_bar.value = "Ошибка потока, переключаем дальше..."
                page.update()
                play_next()
                return
            page.update()

        threading.Thread(target=fetch_and_play, daemon=True).start()

    def toggle_play(e=None):
        if current_index[0] == -1:
            if recent_tracks:
                play_track_from_list(recent_tracks, 0)
            return
        if is_playing[0]:
            audio.pause()
            is_playing[0] = False
            mini_play_btn.icon = ft.Icons.PLAY_ARROW
        else:
            audio.resume()
            is_playing[0] = True
            mini_play_btn.icon = ft.Icons.PAUSE
        page.update()

    def play_next(e=None):
        if current_queue:
            next_idx = (current_index[0] + 1) % len(current_queue)
            play_track_from_list(current_queue, next_idx)

    def play_prev(e=None):
        if current_queue:
            prev_idx = (current_index[0] - 1) % len(current_queue)
            play_track_from_list(current_queue, prev_idx)

    mini_play_btn = ft.IconButton(
        icon=ft.Icons.PLAY_ARROW,
        icon_color=ft.Colors.WHITE,
        icon_size=26,
        on_click=toggle_play,
    )

    mini_player = ft.Container(
        bgcolor="#1c1c1e",
        border_radius=14,
        padding=ft.padding.symmetric(horizontal=10, vertical=6),
        margin=ft.margin.symmetric(horizontal=12, vertical=4),
        content=ft.Column(
            spacing=2,
            controls=[
                status_bar,
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        mini_cover,
                        ft.Column(
                            expand=True,
                            spacing=1,
                            controls=[mini_title, mini_artist],
                        ),
                        mini_like_btn,
                        ft.IconButton(
                            icon=ft.Icons.SKIP_PREVIOUS,
                            icon_color=ft.Colors.WHITE,
                            icon_size=22,
                            on_click=play_prev,
                        ),
                        mini_play_btn,
                        ft.IconButton(
                            icon=ft.Icons.SKIP_NEXT,
                            icon_color=ft.Colors.WHITE,
                            icon_size=22,
                            on_click=play_next,
                        ),
                    ],
                ),
            ],
        ),
    )

    def build_track_tile(track_list, idx):
        t = track_list[idx]
        dur = t.get("duration", "")
        sub = f"{t['artist']} • {dur}" if dur else t["artist"]
        return ft.Container(
            bgcolor="#18181a",
            border_radius=12,
            padding=10,
            on_click=lambda e, lst=track_list, i=idx: play_track_from_list(lst, i),
            content=ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                controls=[
                    ft.Image(
                        src=t.get("cover") or "https://placeholder.com",
                        width=46,
                        height=46,
                        border_radius=8,
                        fit=ft.ImageFit.COVER,
                    ),
                    ft.Column(
                        expand=True,
                        spacing=2,
                        controls=[
                            ft.Text(
                                t["title"],
                                size=14,
                                weight=ft.FontWeight.BOLD,
                                color=ft.Colors.WHITE,
                                max_lines=1,
                                overflow=ft.TextOverflow.ELLIPSIS,
                            ),
                            ft.Text(
                                sub,
                                size=12,
                                color=ft.Colors.GREY_400,
                                max_lines=1,
                                overflow=ft.TextOverflow.ELLIPSIS,
                            ),
                        ],
                    ),
                    ft.Container(
                        bgcolor="#ff5500",
                        border_radius=20,
                        padding=4,
                        content=ft.Icon(ft.Icons.CLOUD, color=ft.Colors.WHITE, size=14),
                    ),
                ],
            ),
        )

    body_container = ft.Column(expand=True, scroll=ft.ScrollMode.AUTO, spacing=14)

    def start_my_wave(e):
        if liked_tracks:
            play_track_from_list(liked_tracks, 0)
            return
        search_and_play_wave("кишлак")

    def search_and_play_wave(query):
        status_bar.value = "Запускаем Мою волну из SoundCloud..."
        page.update()

        def worker():
            try:
                ydl_opts = {"extract_flat": True, "quiet": True, "no_warnings": True}
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    res = ydl.extract_info(f"scsearch15:{query}", download=False)
                    entries = res.get("entries", [])
                wave_list = []
                for item in entries:
                    if not item:
                        continue
                    sec = item.get("duration")
                    dur_str = f"{int(sec // 60)}:{int(sec % 60):02d}" if sec else ""
            import threading
import flet as ft
import flet_audio as fta
import yt_dlp


def main(page: ft.Page):
    page.title = "HediFi"
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = "#0f0f0f"
    page.padding = 0

    current_queue = []
    current_index = [-1]
    is_playing = [False]
    liked_tracks = []
    recent_tracks = []
    search_history = [
        "кишлак",
        "капсайз",
        "если бы у меня были крылья",
    ]
    active_tab = [0]

    def on_audio_state_changed(e):
        if str(e.data) == "completed" or e.data == fta.AudioState.COMPLETED:
            play_next()

    audio = fta.Audio(autoplay=False, on_state_changed=on_audio_state_changed)
    page.overlay.append(audio)

    mini_cover = ft.Image(
        src="https://placeholder.com♪",
        width=44,
        height=44,
        border_radius=8,
        fit=ft.ImageFit.COVER,
    )
    mini_title = ft.Text(
        "Выберите трек",
        size=14,
        weight=ft.FontWeight.BOLD,
        color=ft.Colors.WHITE,
        max_lines=1,
        overflow=ft.TextOverflow.ELLIPSIS,
    )
    mini_artist = ft.Text(
        "SoundCloud • Нон-стоп",
        size=11,
        color=ft.Colors.GREY_400,
        max_lines=1,
        overflow=ft.TextOverflow.ELLIPSIS,
    )
    status_bar = ft.Text("", size=11, color="#ff5500")

    def is_liked(track):
        return any(t["id"] == track["id"] for t in liked_tracks)

    def toggle_like_current(e):
        if not (0 <= current_index[0] < len(current_queue)):
            return
        track = current_queue[current_index[0]]
        if is_liked(track):
            liked_tracks[:] = [t for t in liked_tracks if t["id"] != track["id"]]
            mini_like_btn.icon = ft.Icons.FAVORITE_BORDER
            mini_like_btn.icon_color = ft.Colors.GREY_400
        else:
            liked_tracks.insert(0, track)
            mini_like_btn.icon = ft.Icons.FAVORITE
            mini_like_btn.icon_color = "#ff3b30"
        if active_tab[0] in (0, 1):
            render_screen()
        page.update()

    mini_like_btn = ft.IconButton(
        icon=ft.Icons.FAVORITE_BORDER,
        icon_color=ft.Colors.GREY_400,
        icon_size=20,
        on_click=toggle_like_current,
    )

    def play_track_from_list(track_list, index):
        if not (0 <= index < len(track_list)):
            return
        current_queue.clear()
        current_queue.extend(track_list)
        current_index[0] = index
        track = current_queue[index]

        recent_tracks[:] = [t for t in recent_tracks if t["id"] != track["id"]]
        recent_tracks.insert(0, track)
        if len(recent_tracks) > 50:
            recent_tracks.pop()

        mini_title.value = track["title"]
        mini_artist.value = track["artist"]
        if track.get("cover"):
            mini_cover.src = track["cover"]

        mini_like_btn.icon = ft.Icons.FAVORITE if is_liked(track) else ft.Icons.FAVORITE_BORDER
        mini_like_btn.icon_color = "#ff3b30" if is_liked(track) else ft.Colors.GREY_400

        if track.get("local"):
            audio.src = track["url"]
            audio.autoplay = True
            is_playing[0] = True
            mini_play_btn.icon = ft.Icons.PAUSE
            status_bar.value = ""
            page.update()
            return

        status_bar.value = "Загрузка полного трека из SoundCloud..."
        page.update()

        def fetch_and_play():
            try:
                ydl_opts = {
                    "format": "bestaudio/best",
                    "quiet": True,
                    "no_warnings": True,
                }
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    info = ydl.extract_info(track["webpage_url"], download=False)
                    stream_url = info.get("url")
                    thumb = info.get("thumbnail")

                if stream_url:
                    if thumb:
                        track["cover"] = thumb
                        mini_cover.src = thumb
                    audio.src = stream_url
                    audio.autoplay = True
                    is_playing[0] = True
                    mini_play_btn.icon = ft.Icons.PAUSE
                    status_bar.value = ""
                else:
                    status_bar.value = "Поток недоступен, переключаем дальше..."
                    page.update()
                    play_next()
                    return
            except Exception:
                status_bar.value = "Ошибка потока, переключаем дальше..."
                page.update()
                play_next()
                return
            page.update()

        threading.Thread(target=fetch_and_play, daemon=True).start()

    def toggle_play(e=None):
        if current_index[0] == -1:
            if recent_tracks:
                play_track_from_list(recent_tracks, 0)
            return
        if is_playing[0]:
            audio.pause()
            is_playing[0] = False
            mini_play_btn.icon = ft.Icons.PLAY_ARROW
        else:
            audio.resume()
            is_playing[0] = True
            mini_play_btn.icon = ft.Icons.PAUSE
        page.update()

    def play_next(e=None):
        if current_queue:
            next_idx = (current_index[0] + 1) % len(current_queue)
            play_track_from_list(current_queue, next_idx)

    def play_prev(e=None):
        if current_queue:
            prev_idx = (current_index[0] - 1) % len(current_queue)
            play_track_from_list(current_queue, prev_idx)

    mini_play_btn = ft.IconButton(
        icon=ft.Icons.PLAY_ARROW,
        icon_color=ft.Colors.WHITE,
        icon_size=26,
        on_click=toggle_play,
    )

    mini_player = ft.Container(
        bgcolor="#1c1c1e",
        border_radius=14,
        padding=ft.padding.symmetric(horizontal=10, vertical=6),
        margin=ft.margin.symmetric(horizontal=12, vertical=4),
        content=ft.Column(
            spacing=2,
            controls=[
                status_bar,
                ft.Row(
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                    controls=[
                        mini_cover,
                        ft.Column(
                            expand=True,
                            spacing=1,
                            controls=[mini_title, mini_artist],
                        ),
                        mini_like_btn,
                        ft.IconButton(
                            icon=ft.Icons.SKIP_PREVIOUS,
                            icon_color=ft.Colors.WHITE,
                            icon_size=22,
                            on_click=play_prev,
                        ),
                        mini_play_btn,
                        ft.IconButton(
                            icon=ft.Icons.SKIP_NEXT,
                            icon_color=ft.Colors.WHITE,
                            icon_size=22,
                            on_click=play_next,
                        ),
                    ],
                ),
            ],
        ),
    )

    def build_track_tile(track_list, idx):
        t = track_list[idx]
        dur = t.get("duration", "")
        sub = f"{t['artist']} • {dur}" if dur else t["artist"]
        return ft.Container(
            bgcolor="#18181a",
            border_radius=12,
            padding=10,
            on_click=lambda e, lst=track_list, i=idx: play_track_from_list(lst, i),
            content=ft.Row(
                alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                controls=[
                    ft.Image(
                        src=t.get("cover") or "https://placeholder.com",
                        width=46,
                        height=46,
                        border_radius=8,
                        fit=ft.ImageFit.COVER,
                    ),
                    ft.Column(
                        expand=True,
                        spacing=2,
                        controls=[
                            ft.Text(
                                t["title"],
                                size=14,
                                weight=ft.FontWeight.BOLD,
                                color=ft.Colors.WHITE,
                                max_lines=1,
                                overflow=ft.TextOverflow.ELLIPSIS,
                            ),
                            ft.Text(
                                sub,
                                size=12,
                                color=ft.Colors.GREY_400,
                                max_lines=1,
                                overflow=ft.TextOverflow.ELLIPSIS,
                            ),
                        ],
                    ),
                    ft.Container(
                        bgcolor="#ff5500",
                        border_radius=20,
                        padding=4,
                        content=ft.Icon(ft.Icons.CLOUD, color=ft.Colors.WHITE, size=14),
                    ),
                ],
            ),
        )

    body_container = ft.Column(expand=True, scroll=ft.ScrollMode.AUTO, spacing=14)

    def start_my_wave(e):
        if liked_tracks:
            play_track_from_list(liked_tracks, 0)
            return
        search_and_play_wave("кишлак")

    def search_and_play_wave(query):
        status_bar.value = "Запускаем Мою волну из SoundCloud..."
        page.update()

        def worker():
            try:
                ydl_opts = {"extract_flat": True, "quiet": True, "no_warnings": True}
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    res = ydl.extract_info(f"scsearch15:{query}", download=False)
                    entries = res.get("entries", [])
                wave_list = []
                for item in entries:
                    if not item:
                        continue
                    sec = item.get("duration")
                    dur_str = f"{int(sec // 60)}:{int(sec % 60):02d}" if sec else ""
        
