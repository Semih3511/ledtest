import threading
import time

from jnius import autoclass, detach
from kivy.app import App
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.button import Button
from kivy.uix.label import Label

activity = autoclass("org.kivy.android.PythonActivity").mActivity
Context = autoclass("android.content.Context")
Channel = autoclass("android.app.NotificationChannel")
Builder = autoclass("android.app.Notification$Builder")

manager = activity.getSystemService(Context.NOTIFICATION_SERVICE)
power = activity.getSystemService(Context.POWER_SERVICE)

# signed 32-bit ARGB values
COLORS = {"red": -65536, "green": -16711936, "blue": -16776961}


def make_channels():
    # Android fixes the light color per channel, so each color gets its own
    for name, color in COLORS.items():
        channel = Channel(name, name, 3)
        channel.enableLights(True)
        channel.setLightColor(color)
        manager.createNotificationChannel(channel)


def notify(name):
    builder = Builder(activity, name)
    builder.setSmallIcon(activity.getApplicationInfo().icon)
    builder.setContentTitle("LED test")
    builder.setContentText(name)
    manager.cancelAll()
    manager.notify(1, builder.build())


def run(names):
    lock = power.newWakeLock(1, "ledtest:wait")  # keeps the CPU awake
    lock.acquire(90000)
    try:
        time.sleep(8)  # time to turn the screen off
        for name in names:
            notify(name)
            time.sleep(5)
    finally:
        lock.release()
        detach()


class LedApp(App):
    def build(self):
        make_channels()
        self.worker = None
        layout = BoxLayout(orientation="vertical", padding=30, spacing=20)
        self.info = Label(text="Press a button, then lock the phone", font_size="18sp")
        layout.add_widget(self.info)
        tests = {
            "Red": ["red"],
            "Green": ["green"],
            "Blue": ["blue"],
            "RGB mode": ["red", "green", "blue"] * 4,
        }
        for title, names in tests.items():
            button = Button(text=title, font_size="24sp")
            button.bind(on_release=lambda _, n=names: self.start(n))
            layout.add_widget(button)
        return layout

    def start(self, names):
        if self.worker and self.worker.is_alive():
            self.info.text = "Wait, a test is still running"
            return
        self.info.text = "Lock the phone now!"
        self.worker = threading.Thread(target=run, args=(names,), daemon=True)
        self.worker.start()

    def on_pause(self):
        return True


LedApp().run()
