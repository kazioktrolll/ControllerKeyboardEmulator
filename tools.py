from keyboard import press, release, press_and_release
from threading import Thread, Event
from time import sleep


PRESS_CYCLE = 0.1


class AxisToKeysRate:
    def __init__(self, flag: Event, low_key: str, high_key: str, val_range: tuple[int, int] = (0, 1023), dead_zone: int = 50) -> None:
        self.flag = flag
        self.low_key = low_key
        self.high_key = high_key
        self.val_range = val_range
        self.dead_zone = dead_zone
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
        if abs(rel_value) < self.dead_zone:
            return
        key = self.low_key if rel_value < 0 else self.high_key
        rate = abs(rel_value) / (self.val_range[1] - self.val_range[0]) * 2
        self.cycling = True
        t = Thread(target=self.press_with_rate, args=(key, rate)).start()
        self.threads.append(t)


class PressOnRepeat:
    def __init__(self, flag: Event, key: str, period: float) -> None:
        self.flag = flag
        self.key = key
        self.period = period
        self.enabled = False

    def start(self) -> None:
        self.enabled = True
        Thread(target=self.press).start()

    def stop(self) -> None:
        self.enabled = False

    def press(self) -> None:
        if not self.flag.is_set():
            return
        if not self.enabled:
            return
        press_and_release(self.key)
        sleep(self.period)
        Thread(target=self.press).start()


class AxisToKeysLevel:
    def __init__(self, flag: Event, low_key: str, high_key: str, val_range: tuple[int, int] = (0, 1023), step_size: float = 0.1) -> None:
        self.flag = flag
        self.low_key = low_key
        self.high_key = high_key
        self.val_range = val_range
        self.step_size = step_size
        self.current_level = 0.0

    def increase(self, value: int) -> None:
        if not self.flag.is_set():
            return
        press_and_release(self.high_key)
        self.current_level += self.step_size
        sleep(0.05)
        Thread(target=self.tick, args=[value]).start()

    def decrease(self, value: int) -> None:
        if not self.flag.is_set():
            return
        press_and_release(self.low_key)
        self.current_level -= self.step_size
        sleep(0.05)
        Thread(target=self.tick, args=[value - 1]).start()

    def tick(self, value: int) -> None:
        if not self.flag.is_set():
            return
        rel_value = value / (self.val_range[1] - self.val_range[0])
        steps_to_do = round((rel_value - self.current_level) / self.step_size)
        if steps_to_do == 0:
            return
        if steps_to_do > 0:
            Thread(target=self.increase, args=[value]).start()
        else:
            Thread(target=self.decrease, args=[value]).start()

