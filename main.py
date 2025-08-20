from controller import Controller
from keyboard import press, release
from time import sleep
from threading import Thread, Event
import sys


PRESS_CYCLE = 0.1


class AxisToKeys:
    def __init__(self, flag: Event, low_key: str, high_key: str, val_range: tuple[int, int] = (0, 1023)) -> None:
        self.flag = flag
        self.low_key = low_key
        self.high_key = high_key
        self.val_range = val_range
        self.cycling = False
        self.threads = []

    def press_with_rate(self, key: str, rate: float) -> None:
        if not self.flag.is_set():
            return
        press(key)
        sleep(PRESS_CYCLE * rate)
        release(key)
        sleep(PRESS_CYCLE * (1 - rate))
        self.cycling = False

    def kill_presses(self) -> None:
        for t in self.threads:
            t.join()

    def tick(self, value: int) -> None:
        if self.cycling:
            return
        rel_value = value - (self.val_range[1] - self.val_range[0]) / 2
        key = self.low_key if rel_value < 0 else self.high_key
        rate = abs(rel_value) / (self.val_range[1] - self.val_range[0]) * 2
        self.cycling = True
        t = Thread(target=self.press_with_rate, args=(key, rate)).start()
        self.threads.append(t)


class Emulator:
    def __init__(self):
        self.controller = Controller(comport='COM5')
        self.flag = Event()
        self.lx = AxisToKeys(self.flag, 'q', 'e')
        self.ly = AxisToKeys(self.flag, 'w', 's')
        self.lz = AxisToKeys(self.flag, 'a', 'd')

        while True:
            self.tick()

    def tick(self):
        events = self.controller.tick()
        if self.controller.state == 0:
            self.flag.clear()
            return
        self.flag.set()
        self.lx.tick(self.controller.jst_L.x_axis.get_value())
        self.ly.tick(self.controller.jst_L.y_axis.get_value())
        self.lz.tick(self.controller.jst_L.z_axis.get_value())
        for event in events:
            if event.object_name == 'jst_L' and event.sub_object_name == 'button':
                if event.new_value == 1:
                    press('tab')
                else:
                    release('tab')

if __name__ == '__main__':
    sleep(1)
    e = Emulator()
