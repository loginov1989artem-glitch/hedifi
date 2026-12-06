import threading
import flet as ft
import flet_audio as fta
import yt_dlp


DEFAULT_TRACKS = [
    {
        "id": "sc_1",
        "title": "Если бы у меня были бы крылья",
        "artist": "Кишлак",
        "source": "SoundCloud",
        "duration": "03:18",
        "online": True,
        "favorite": True,
        "recent": True,
        "playlist": "Кишлак все треки",
        "query": "Кишлак Если бы у меня были бы крылья",
        "url": "",
    },
    {
        "id": "sc_2",
        "title": "Ты меня не любишь",
        "artist": "Кишлак",
        "source": "SoundCloud",
        "duration": "02:54",
        "online": True,
        "favorite": True,
        "recent": True,
        "playlist": "Кишлак",
        "query": "Кишлак Ты меня не любишь",
        "url": "",
    },
    {
        "id": "sc_3",
        "title": "Кругосветка в рамках черепной коробки",
        "artist": "Кишлак",
        "source": "SoundCloud",
        "duration": "03:42",
        "online": True,
        "favorite": False,
        "recent": True,
        "playlist": "Кишлак все треки",
        "query": "Кишлак Кругосветка в рамках черепной коробки",
        "url": "",
    },
    {
        "id": "sc_4",
        "title": "Любовь",
        "artist": "капсайз",
        "source": "SoundCloud",
        "duration": "02:31",
        "online": True,
        "favorite": True,
        "recent": False,
        "playlist": "капсайз все песни",
        "query": "капсайз",
        "url": "",
    },
]

RELEASES = [
    {"title": "SAYLES, S.A.Y.,", "artist": "SAYLES", "color": "#EAB308", "query": "SAYLES"},
    {"title": "WOOB WOOB", "artist": "Future Fire", "color": "#2563EB", "query": "Future Fire WOOB WOOB"},
    {"title": "Obsession", "artist": "Lastfragment", "color": "#DC2626", "query": "Lastfragment Obsession"},
]

PLAYLISTS = [
    {"id": "favorites", "title": "Любимые", "author": "Избранные треки", "color": "#991B1B"},
    {"id": "kislak_all", "title": "Кишлак все треки", "author": "ivvedin", "color": "#374151"},
    {"id": "kislak", "title": "Кишлак", "author": "Кишлак ☆", "color": "#4B5563"},
    {"id": "capsized", "title": "капсайз все песни", "author": "HediFi", "color": "#6D28D9"},
]

SEARCH_HISTORY = [
    "если бы у меня были бы крылья",
    "ты меня не любишь кишлак",
    "кругосветка в рамках черепной",
    "капсайз",
]


def main(page: ft.Page):
    page.title = "HediFi"
    page.theme_mode = ft.ThemeMode.DARK
    page.bgcolor = "#0C0D10"
    page.padding = 0
    page.spacing = 0

    tracks = list(DEFAULT_TRACKS)
    search_results = []

    state = {
        "tab": "wave",
        "active_playlist_id": "favorites",
        "offline": False,
        "wave_mode": "Обычная",
        "queue": tracks,
        "current_track": 0,
        "playing": False,
        "status": "",
        "search_query": "",
    }

    def on_audio_state(e):
        if str(e.data) == "completed" or e.data == fta.AudioState.COMPLETED:
            next_track()

    audio = fta.Audio(autoplay=False, on_state_changed=on_audio_state)
    page.overlay.append(audio)

    content_column = ft.Column(expand=True, scroll=ft.ScrollMode.AUTO, spacing=0)
    player_container = ft.Container()
    nav_container = ft.Container()

    def current_track_obj():
        q = state["queue"]
        if not q:
            return {"title": "Нет треков", "artist": "HediFi", "favorite": False}
        idx = state["current_track"] % len(q)
        return q[idx]

    def play_track(index: int, custom_queue=None):
        if custom_queue is not None:
            state["queue"] = custom_queue
        q = state["queue"]
        if not q:
            return

        idx = index % len(q)
        state["current_track"] = idx
        t = q[idx]
        t["recent"] = True

        if state["offline"] and t.get("online", True):
            state["status"] = "Включен режим Офлайн — трек недоступен без сети"
            render()
            return

        if not t.get("online", True) and t.get("url"):
            audio.src = t["url"]
            audio.autoplay = True
            state["playing"] = True
            state["status"] = ""
            render()
            return

        if t.get("stream_url"):
            audio.src = t["stream_url"]
            audio.autoplay = True
            state["playing"] = True
            state["status"] = ""
            render()
            return

        state["status"] = f"Загрузка из SoundCloud: {t['title']}..."
        state["playing"] = True
        render()

        def fetch_stream():
            try:
                ydl_opts = {
                    "format": "bestaudio/best",
                    "quiet": True,
                    "no_warnings": True,
                }
                target = t.get("webpage_url") or f"scsearch1:{t.get('query') or t['title']}"
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    info = ydl.extract_info(target, download=False)
                    if "entries" in info and info["entries"]:
                        info = info["entries"][0]
                    stream_url = info.get("url")

                if stream_url:
                    t["stream_url"] = stream_url
                    audio.src = stream_url
                    audio.autoplay = True
                    state["playing"] = True
                    state["status"] = ""
                else:
                    state["status"] = "Поток не найден, переключаем следующий..."
                    render()
                    next_track()
                    return
            except Exception as err:
                state["status"] = f"Ошибка SoundCloud: {err}"
                state["playing"] = False
            render()

        threading.Thread(target=fetch_stream, daemon=True).start()

    def next_track(_=None):
        if state["queue"]:
            play_track(state["current_track"] + 1)

    def prev_track(_=None):
        if state["queue"]:
            play_track(state["current_track"] - 1)

    def toggle_play(_=None):
        if not state["queue"]:
            return
        if not audio.src:
            play_track(state["current_track"])
            return
        if state["playing"]:
            audio.pause()
            state["playing"] = False
        else:
            audio.resume()
            state["playing"] = True
        render()

    def toggle_favorite_obj(t: dict):
        t["favorite"] = not t.get("favorite", False)
        render()

    def on_files_picked(e: ft.FilePickerResultEvent):
        if e.files:
            for f in e.files:
                tracks.insert(
                    0,
                    {
                        "id": f"local_{f.path}",
                        "title": f.name,
                        "artist": "Мой файл",
                        "source": "Память устройства",
                        "duration": "MP3",
                        "online": False,
                        "favorite": True,
                        "recent": True,
                        "playlist": "Любимые",
                        "url": f.path,
                    },
                )
            state["status"] = f"Добавлено файлов: {len(e.files)}"
            render()

    file_picker = ft.FilePicker(on_result=on_files_picked)
    page.overlay.append(file_picker)

    search_input = ft.TextField(
        hint_text="Поиск трека или артиста в SoundCloud...",
        value=state["search_query"],
        expand=True,
        border_radius=12,
        bgcolor="#16181D",
        border_color="#262932",
        color="#FFFFFF",
    )

    def do_search(query_str: str):
        q = query_str.strip()
        if not q:
            return
        state["search_query"] = q
        search_input.value = q
        if q not in SEARCH_HISTORY:
            SEARCH_HISTORY.insert(0, q)
            if len(SEARCH_HISTORY) > 8:
                SEARCH_HISTORY.pop()

        state["status"] = f"Ищем в SoundCloud: {q}..."
        render()

        def worker():
            try:
                ydl_opts = {"extract_flat": True, "quiet": True, "no_warnings": True}
                with yt_dlp.YoutubeDL(ydl_opts) as ydl:
                    res = ydl.extract_info(f"scsearch15:{q}", download=False)
                    entries = res.get("entries", [])

                search_results.clear()
                for item in entries:
                    if not item:
                        continue
                    sec = item.get("duration")
                    dur = f"{int(sec // 60):02d}:{int(sec % 60):02d}" if sec else "03:00"
                    search_results.append(
                        {
                            "id": item.get("id") or item.get("url"),
                            "title": item.get("title", "Без названия"),
                            "artist": item.get("uploader", "SoundCloud"),
                            "source": "SoundCloud",
                            "duration": dur,
                            "online": True,
                            "favorite": False,
                            "recent": False,
                            "playlist": "Поиск",
                            "webpage_url": item.get("url") or item.get("webpage_url"),
                            "url": "",
                        }
                    )
                state["status"] = f"Найдено треков: {len(search_results)}"
            except Exception as err:
                state["status"] = f"Ошибка поиска: {err}"
            render()

        threading.Thread(target=worker, daemon=True).start()

    def track_tile(idx: int, t: dict, queue_ref: list):
        is_current = (state["queue"] is queue_ref) and (idx == state["current_track"] % max(1, len(queue_ref)))
        return ft.Container(
            padding=ft.Padding(left=12, top=10, right=12, bottom=10),
            border_radius=12,
            bgcolor="#1E2430" if is_current else "#16181D",
            on_click=lambda _, i=idx, q=queue_ref: play_track(i, q),

                        controls=[
                    
