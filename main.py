import asyncio
import random

import flet as ft


WIDTH = 480
HEIGHT = 720
GROUND_HEIGHT = 92
PLAY_BOTTOM = HEIGHT - GROUND_HEIGHT
BIRD_WIDTH = 38
BIRD_HEIGHT = 29


def main(page: ft.Page):
    page.title = "Feather Flight"
    page.padding = 0
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = "#68C2F5"

    bird_top = (HEIGHT - GROUND_HEIGHT) / 2
    bird_left = 112
    velocity = 0.0
    pipes = []
    score = 0
    best = 0
    level = 1
    pipe_timer = 0
    state = "ready"

    bird = ft.Container(
        width=BIRD_WIDTH,
        height=BIRD_HEIGHT,
        left=bird_left,
        top=bird_top,
        bgcolor="#FFC241",
        border_radius=18,
    )
    score_text = ft.Text(
        "0",
        size=48,
        weight=ft.FontWeight.BOLD,
        color="#F8FAFF",
        text_align=ft.TextAlign.CENTER,
        visible=False,
    )
    title_text = ft.Text(
        "FEATHER FLIGHT",
        size=40,
        weight=ft.FontWeight.BOLD,
        color="#F8FAFF",
        text_align=ft.TextAlign.CENTER,
    )
    instruction_text = ft.Text(
        "Tap to fly",
        size=20,
        color="#F8FAFF",
        text_align=ft.TextAlign.CENTER,
    )
    status_text = ft.Text(
        "",
        size=28,
        weight=ft.FontWeight.BOLD,
        color="#F8FAFF",
        text_align=ft.TextAlign.CENTER,
        visible=False,
    )

    sky = ft.Container(
        width=WIDTH,
        height=HEIGHT,
        bgcolor="#68C2F5",
    )
    ground = ft.Container(
        width=WIDTH,
        height=GROUND_HEIGHT,
        left=0,
        top=PLAY_BOTTOM,
        bgcolor="#71C26E",
    )
    game_stack = ft.Stack(
        width=WIDTH,
        height=HEIGHT,
        controls=[sky, ground],
    )

    def level_settings():
        gap = min(205, 250 - level * 8)
        interval = max(118, 188 - level * 5)
        speed = min(4.5, 2.6 + level * 0.13)
        return gap, interval, speed

    def reset():
        nonlocal bird_top, bird_left, velocity, pipes, score, level, pipe_timer, state
        bird_top = (HEIGHT - GROUND_HEIGHT) / 2
        bird_left = 112
        velocity = 0.0
        pipes = []
        score = 0
        level = 1
        pipe_timer = 0
        state = "ready"
        bird.left = bird_left
        bird.top = bird_top
        score_text.value = "0"
        status_text.value = ""
        title_text.visible = True
        instruction_text.visible = True
        score_text.visible = False
        status_text.visible = False
        game_stack.controls = [sky, ground]
        game_stack.controls.extend([bird, title_text, instruction_text, score_text, status_text])

    def spawn_pipe():
        gap, _, _ = level_settings()
        center = random.randint(150 + gap // 2, PLAY_BOTTOM - 45 - gap // 2)
        top_height = center - gap // 2
        bottom_top = center + gap // 2
        top_pipe = ft.Container(
            width=68,
            height=top_height,
            left=WIDTH + 10,
            top=0,
            bgcolor="#33B15B",
            border=ft.border.all(3, "#24844C"),
            border_radius=6,
        )
        bottom_pipe = ft.Container(
            width=68,
            height=PLAY_BOTTOM - bottom_top,
            left=WIDTH + 10,
            top=bottom_top,
            bgcolor="#33B15B",
            border=ft.border.all(3, "#24844C"),
            border_radius=6,
        )
        pipes.append({"top": top_pipe, "bottom": bottom_pipe, "x": WIDTH + 10, "scored": False})
        game_stack.controls.extend([top_pipe, bottom_pipe])

    def flap():
        nonlocal velocity, state, best
        if state == "over":
            reset()
        if state == "ready":
            state = "playing"
            title_text.visible = False
            instruction_text.visible = False
            score_text.visible = True
        if state == "playing":
            velocity = -7.2

    def on_tap(_):
        flap()
        page.update()

    def on_keyboard(event: ft.KeyboardEvent):
        if event.key in ("Space", "Arrow Up"):
            flap()
            page.update()

    def game_over():
        nonlocal state, best
        if state != "playing":
            return
        state = "over"
        best = max(best, score)
        status_text.value = f"Flight over\nScore {score}  Best {best}\nTap to try again"
        status_text.visible = True

    async def game_loop():
        nonlocal bird_top, velocity, pipe_timer, score, level
        while True:
            await asyncio.sleep(1 / 60)
            if state != "playing":
                page.update()
                continue

            gap, interval, speed = level_settings()
            velocity += 20 / 60
            bird_top += int(velocity * 60 / 60)
            bird.top = bird_top
            pipe_timer += 60 / 60

            if pipe_timer >= interval:
                pipe_timer = 0
                spawn_pipe()

            bird_rect = (bird_left, bird_top, bird_left + BIRD_WIDTH, bird_top + BIRD_HEIGHT)
            for pipe in pipes:
                pipe["x"] -= speed
                pipe["top"].left = pipe["x"]
                pipe["bottom"].left = pipe["x"]
                top_pipe = pipe["top"]
                bottom_pipe = pipe["bottom"]
                top_rect = (pipe["x"], 0, pipe["x"] + 68, top_pipe.height)
                bottom_rect = (
                    pipe["x"],
                    bottom_pipe.top,
                    pipe["x"] + 68,
                    bottom_pipe.top + bottom_pipe.height,
                )

                bird_left_edge, bird_top_edge, bird_right_edge, bird_bottom_edge = bird_rect
                if (
                    bird_left_edge < top_rect[2]
                    and bird_right_edge > top_rect[0]
                    and bird_top_edge < top_rect[3]
                ) or (
                    bird_left_edge < bottom_rect[2]
                    and bird_right_edge > bottom_rect[0]
                    and bird_bottom_edge > bottom_rect[1]
                ):
                    game_over()
                    break

                if not pipe["scored"] and pipe["x"] + 68 < bird_left:
                    pipe["scored"] = True
                    score += 1
                    score_text.value = str(score)
                    new_level = score // 5 + 1
                    if new_level > level:
                        level = new_level

            offscreen = [pipe for pipe in pipes if pipe["x"] <= -80]
            if offscreen:
                for pipe in offscreen:
                    if pipe["top"] in game_stack.controls:
                        game_stack.controls.remove(pipe["top"])
                    if pipe["bottom"] in game_stack.controls:
                        game_stack.controls.remove(pipe["bottom"])
                pipes[:] = [pipe for pipe in pipes if pipe["x"] > -80]

            if bird_top < 0 or bird_top + BIRD_HEIGHT >= PLAY_BOTTOM:
                game_over()

            page.update()

    page.on_keyboard_event = on_keyboard
    game_stack.controls.extend([bird, title_text, instruction_text, score_text, status_text])
    gesture = ft.GestureDetector(
        content=ft.SafeArea(game_stack),
        on_tap_down=on_tap,
    )
    page.add(gesture)
    page.run_task(game_loop)


if __name__ == "__main__":
    ft.app(target=main)
