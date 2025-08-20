from controller import Controller
from time import sleep
from threading import Event
from tools import AxisToKeysRate, AxisToKeysLevel, PressOnRepeat


class Emulator:
    def __init__(self):
        self.controller = Controller(comport='COM5')
        self.flag = Event()
        self.lx = AxisToKeysRate(self.flag, 'a', 'd')
        self.ly = AxisToKeysRate(self.flag, 'w', 's')
        self.lz = AxisToKeysRate(self.flag, 'q', 'e')
        self.boost = PressOnRepeat(self.flag, 'tab', 0.5)
        self.throttle = AxisToKeysLevel(self.flag, 'ctrl', 'shift', val_range=(30, 950))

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
                    self.boost.start()
                else:
                    self.boost.stop()
            if event.object_name == 'knob_L':
                self.throttle.tick(event.new_value)

if __name__ == '__main__':
    sleep(1)
    e = Emulator()
