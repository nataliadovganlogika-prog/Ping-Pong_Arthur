from pygame import *

init()
mixer.init()

WHITE = (255, 255, 255)
PURPLE = (142, 36, 108)
BLUE = (85, 118, 201)
ORANGE = (225, 108, 68)
GRAY = (30, 30, 30)


class Settings:
    def __init__(self):
        self.music_enabled = True
        self.volume = 0.5
        self.host = "localhost"
        self.port = "8081"

    def apply_volume(self):
        mixer.music.set_volume(self.volume)

    def toggle_music(self):
        self.music_enabled = not self.music_enabled
        if self.music_enabled:
            mixer.music.set_volume(self.volume)
            mixer.music.play(-1)
        else:
            mixer.music.stop()

    def increase_volume(self):
        self.volume = min(1.0, self.volume + 0.05)
        self.apply_volume()

    def decrease_volume(self):
        self.volume = max(0.0, self.volume - 0.05)
        self.apply_volume()


class SettingsItem:
    def __init__(self, label, kind, rect, get_value, set_value=None, set_value_up=None, set_value_down=None):
        self.label = label
        self.kind = kind
        self.rect = rect
        self.get_value = get_value
        self.set_value = set_value
        self.set_value_up = set_value_up
        self.set_value_down = set_value_down
        self.editing = False

    def draw(self, screen, font, selected):
        color = ORANGE if selected else (BLUE if self.kind == "slider" else PURPLE)

        draw.rect(screen, color, self.rect, border_radius=15)

        value = self.get_value()

        if self.kind == "toggle":
            text = f"{self.label}: {'Так' if value else 'Ні'}"
        elif self.kind == "action":
            text = self.label
        else:
            text = f"{self.label}: {value}"

        label = font.render(text, True, WHITE)
        screen.blit(label, label.get_rect(center=self.rect.center))


def settings_loop(screen, screen_width, screen_height, settings):
    font_obj = font.SysFont("Arial", 36)

    gap = 10
    button_height = 70
    button_width = 500

    center_x = (screen_width - button_width) // 2
    start_y = (screen_height - (5 * button_height + 4 * gap)) // 2

    input_buffer = {"host": settings.host, "port": settings.port}
    editing_field = None

    items = [
        SettingsItem(
            "Гучність",
            "slider",
            Rect(center_x, start_y + 0 * (button_height + gap), button_width, button_height),
            get_value=lambda: f"{int(settings.volume * 100)}%",
            set_value_up=lambda: settings.increase_volume(),
            set_value_down=lambda: settings.decrease_volume()
        ),
        SettingsItem(
            "Музика",
            "toggle",
            Rect(center_x, start_y + 1 * (button_height + gap), button_width, button_height),
            get_value=lambda: settings.music_enabled,
            set_value=lambda: settings.toggle_music()
        ),
        SettingsItem(
            "Host",
            "text",
            Rect(center_x, start_y + 2 * (button_height + gap), button_width, button_height),
            get_value=lambda: input_buffer["host"]
        ),
        SettingsItem(
            "Port",
            "text",
            Rect(center_x, start_y + 3 * (button_height + gap), button_width, button_height),
            get_value=lambda: input_buffer["port"]
        ),
        SettingsItem(
            "Назад",
            "action",
            Rect(center_x, start_y + 4 * (button_height + gap), button_width, button_height),
            get_value=lambda: ""
        )
    ]

    selected = 0
    clock_obj = time.Clock()
    sound = mixer.Sound("music_ping-pong.mp3")

    while True:
        screen.fill(GRAY)

        for ev in event.get():
            if ev.type == QUIT:
                quit()
                return

            if ev.type == KEYDOWN:
                current = items[selected]

                if editing_field:
                    key = editing_field.label.lower()

                    if ev.key == K_RETURN:
                        editing_field.editing = False
                        editing_field = None
                    elif ev.key == K_BACKSPACE:
                        input_buffer[key] = input_buffer[key][:-1]
                    elif ev.unicode:
                        input_buffer[key] += ev.unicode
                else:
                    if ev.key == K_DOWN:
                        selected = (selected + 1) % len(items)
                        sound.play()
                    elif ev.key == K_UP:
                        selected = (selected - 1) % len(items)
                        sound.play()
                    elif ev.key == K_LEFT and current.kind == "slider":
                        if current.set_value_down:
                            current.set_value_down()
                            sound.play()
                    elif ev.key == K_RIGHT and current.kind == "slider":
                        if current.set_value_up:
                            current.set_value_up()
                            sound.play()
                    elif ev.key == K_RETURN:
                        if current.kind == "toggle":
                            current.set_value()
                            sound.play()
                        elif current.kind == "text":
                            editing_field = current
                        elif current.label == "Назад":
                            settings.host = input_buffer["host"]
                            settings.port = input_buffer["port"]
                            return

        for i, item in enumerate(items):
            item.draw(screen, font_obj, selected == i or item.editing)

        display.flip()
        clock_obj.tick(60)


if __name__ == "__main__":
    screen = display.set_mode((800, 600))
    settings = Settings()
    settings_loop(screen, 800, 600, settings)