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
            "offline": True,
        },
        {
            "id": "lofi_rain",
            "title": "Lo-Fi Rain",
            "artist": "Chill Beats Crew",
            "cover": "https://picsum.photos/seed/hedifi_wave2/300/300",
            "offline": True,
        },
        {
            "id": "deep_focus",
            "title": "Deep Focus",
            "artist": "Ambient Lounge",
            "cover": "https://picsum.photos/seed/hedifi_wave3/300/300",
            "offline": False,
        },
        {
            "id": "future_pulse",
            "title": "Future Pulse",
            "artist": "Galactic Groove",
            "cover": "https://picsum.photos/seed/hedifi_wave4/300/300",
            "offline": False,
        },
    ]

    favorites_ids = ["night_drive"]
    active_queue = tracks
    queue_source_name = "Подборки"

    state = {
        "index": 0,
        "playing": True,
        "mood": "Спокойный поток",
        "network_mode": "Гибрид (Онлайн + Офлайн)",
    }

    network_modes = [
        "Гибрид (Онлайн + Офлайн)",
        "Только офлайн (без сети)",
        "Только онлайн",
    ]
    net_idx = 0

    moods = ["Спокойный поток", "Ночной драйв", "Фокус"]
    mood_idx = 0

    status_label = ft.Text(
        f"{state['network_mode']} • Волна активна",
        size=12,
        color="#2ecc71",
    )

    mode_badge = ft.Text(
        state["network_mode"],
        size=11,
        color="#a3e4bd",
        weight=ft.FontWeight.W_500,
    )

    favorites_column = ft.Column(spacing=8)

    mini_cover = ft.Image(
        src=tracks[0]["cover"],
        width=48,
        height=48,
        fit=ft.ImageFit.COVER,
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
        f"{tracks[0]['artist']} • {'Офлайн' if tracks[0]['offline'] else 'Онлайн'}",
        size=12,
        color=ft.Colors.GREY_400,
        max_lines=1,
        overflow=ft.TextOverflow.ELLIPSIS,
    )
    like_btn = ft.IconButton(
        icon=ft.Icons.FAVORITE_ROUNDED,
        icon_color="#2ecc71",
        icon_size=24,
    )
    play_icon_btn = ft.IconButton(
        icon=ft.Icons.PAUSE_ROUNDED,
        icon_color=ft.Colors.WHITE,
        icon_size=28,
    )

    def get_available_tracks():
        if state["network_mode"] == "Только офлайн (без сети)":
            offline_only = [t for t in tracks if t["offline"]]
            return offline_only if offline_only else tracks
        return tracks

    def get_favorite_tracks():
        pool = get_available_tracks()
        return [t for t in pool if t["id"] in favorites_ids]

    def current_track():
        if not active_queue:
            return tracks[0]
        return active_queue[state["index"] % len(active_queue)]

    def is_favorite(track_id: str) -> bool:
        return track_id in favorites_ids

    def render_favorites():
        favorites_column.controls.clear()
        fav_tracks = get_favorite_tracks()
        if not fav_tracks:
            favorites_column.controls.append(
                ft.Container(
                    bgcolor="#141716",
                    border_radius=12,
                    padding=12,
                    content=ft.Text(
                        "В любимом пока пусто. Нажми сердечко в плеере или на треке.",
                        size=12,
                        color=ft.Colors.GREY_400,
                    ),
                )
            )
        else:
            for i, t in enumerate(fav_tracks):
                tag = "Офлайн" if t["offline"] else "Онлайн"
                favorites_column.controls.append(
                    ft.Container(
                        bgcolor="#161918",
                        border_radius=12,
                        padding=10,
                        border=ft.border.all(1, "#242b27"),
                        on_click=lambda e, idx=i, pool=fav_tracks: play_from_queue(
                            pool, idx, "Любимое"
                        ),
                        content=ft.Row(
                            [
                                ft.Image(
                                    src=t["cover"],
                                    width=44,
                                    height=44,
                                    fit=ft.ImageFit.COVER,
                                    border_radius=8,
                                ),
                                ft.Column(
                                    [
                                        ft.Text(
                                            t["title"],
                                            size=13,
                                            weight=ft.FontWeight.W_600,
                                            color=ft.Colors.WHITE,
                                            max_lines=1,
                                            overflow=ft.TextOverflow.ELLIPSIS,
                                        ),
                                        ft.Text(
                                            f"{t['artist']} • {tag}",
                                            size=11,
                                            color=ft.Colors.GREY_400,
                                            max_lines=1,
                                            overflow=ft.TextOverflow.ELLIPSIS,
                                        ),
                                    ],
                                    spacing=1,
                                    expand=True,
                                ),
                                ft.IconButton(
                                    icon=ft.Icons.FAVORITE_ROUNDED,
                                    icon_color="#2ecc71",
                                    icon_size=20,
                                    on_click=lambda e, tid=t["id"]: toggle_favorite_by_id(tid),
                                ),
                                ft.Icon(ft.Icons.PLAY_ARROW_ROUNDED, color="#2ecc71"),
                            ],
                            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                        ),
                    )
                )

    def sync_player():
        track = current_track()
        tag = "Офлайн" if track["offline"] else "Онлайн"
        mini_cover.src = track["cover"]
        mini_title.value = track["title"]
        mini_artist.value = f"{track['artist']} • {tag}"
        mode_badge.value = state["network_mode"]
        liked = is_favorite(track["id"])
        like_btn.icon = ft.Icons.FAVORITE_ROUNDED if liked else ft.Icons.FAVORITE_BORDER_ROUNDED
        like_btn.icon_color = "#2ecc71" if liked else ft.Colors.GREY_400
        play_icon_btn.icon = (
            ft.Icons.PAUSE_ROUNDED if state["playing"] else ft.Icons.PLAY_ARROW_ROUNDED
        )
        render_favorites()
        page.update()

    def play_from_queue(pool, idx: int, source_label: str):
        nonlocal active_queue, queue_source_name
        if not pool:
            status_label.value = "Список пуст."
            page.update()
            return
        active_queue = pool
        queue_source_name = source_label
        state["index"] = idx % len(active_queue)
        state["playing"] = True
        track = current_track()
        mode_tag = "без сети" if track["offline"] else "по сети"
        status_label.value = f"Играет ({mode_tag}) из «{queue_source_name}»: {track['title']}"
        sync_player()

    def play_track(idx: int):
        play_from_queue(get_available_tracks(), idx, "Подборки")

    def play_all_favorites(e):
        fav_tracks = get_favorite_tracks()
        if not fav_tracks:
            status_label.value = "Добавь треки в «Любимое», чтобы запустить их."
            page.update()
            return
        play_from_queue(fav_tracks, 0, "Любимое")

    def toggle_favorite_by_id(track_id: str):
        if track_id in favorites_ids:
            favorites_ids.remove(track_id)
            status_label.value = "Убрано из «Любимого»."
        else:
            favorites_ids.append(track_id)
            status_label.value = "Добавлено в «Любимое»."
        sync_player()

    def toggle_current_favorite(e):
        toggle_favorite_by_id(current_track()["id"])

    def toggle_play(e):
        state["playing"] = not state["playing"]
        track = current_track()
        status_label.value = (
            f"Пауза: {track['title']}"
            if not state["playing"]
            else f"Играет ({queue_source_name}): {track['title']}"
        )
        sync_player()

    def prev_track(e):
        if not active_queue:
            return
        state["index"] = (state["index"] - 1) % len(active_queue)
        state["playing"] = True
        status_label.value = f"Играет ({queue_source_name}): {current_track()['title']}"
        sync_player()

    def next_track(e):
        if not active_queue:
            return
        state["index"] = (state["index"] + 1) % len(active_queue)
        state["playing"] = True
        status_label.value = f"Играет ({queue_source_name}): {current_track()['title']}"
        sync_player()

    def switch_network_mode(e):
        nonlocal net_idx
        net_idx = (net_idx + 1) % len(network_modes)
        state["network_mode"] = network_modes[net_idx]
        pool = get_available_tracks()
        status_label.value = f"Режим: {state['network_mode']}"
        play_from_queue(pool, 0, state["network_mode"])

    def switch_mood(e):
        nonlocal mood_idx
        mood_idx = (mood_idx + 1) % len(moods)
        state["mood"] = moods[mood_idx]
        status_label.value = f"Настроение: {state['mood']}..."
        page.update()

        def worker():
            time.sleep(0.35)
            play_from_queue(get_available_tracks(), mood_idx, f"Волна • {state['mood']}")

        threading.Thread(target=worker, daemon=True).start()

    like_btn.on_click = toggle_current_favorite
    play_icon_btn.on_click = toggle_play

    wave_banner = ft.Container(
        height=145,
        border_radius=18,
        padding=16,
        gradient=ft.LinearGradient(
            begin=ft.alignment.top_left,
            end=ft.alignment.bottom_right,
            colors=["#132a1e", "#1b1430", "#0f1722"],
        ),
        border=ft.border.all(1, "#254636"),
        on_click=switch_mood,
        content=ft.Column(
            [
                ft.Row(
                    [
                        ft.Icon(ft.Icons.GRAPHIC_EQ_ROUNDED, color="#2ecc71", size=28),
                        ft.Container(
                            bgcolor="#1c2a23",
                            border_radius=12,
                            padding=ft.padding.symmetric(horizontal=10, vertical=4),
                            on_click=switch_network_mode,
                            content=mode_badge,
                        ),
                    ],
                    alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
                ),
                ft.Column(
                    [
                        ft.Text(
                            "HediFi Wave",
                            size=22,
                            weight=ft.FontWeight.BOLD,
                            color=ft.Colors.WHITE,
                        ),
                        ft.Text(
                            f"Режим: {state['mood']} • Работает с сетью и без",
                            size=12,
                            color=ft.Colors.GREY_300,
                        ),
                    ],
                    spacing=2,
                ),
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
        ),
    )

    wave_card = ft.Container(
        bgcolor="#151b18",
        border_radius=16,
        padding=14,
        border=ft.border.
                            
