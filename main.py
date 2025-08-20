from controller import Controller
from time import sleep
from threading import Event
from tools import AxisToKeysRate, AxisToKeysLevel, PressOnRepeat


class Emulator:
    def __init__(self, comport: str = 'COM3'):
        """
        Parameters:
            comport: COM port the controller is plugged into.
        """
        self._controller = Controller(comport=comport)
        self._flag = Event()
        self._lx = AxisToKeysRate(self._flag, 'a', 'd')
        self._ly = AxisToKeysRate(self._flag, 'w', 's')
        self._lz = AxisToKeysRate(self._flag, 'q', 'e')
        self._rx = AxisToKeysRate(self._flag, 'a', 'd')
        self._ry = AxisToKeysRate(self._flag, 'w', 's')
        self._rz = AxisToKeysRate(self._flag, 'q', 'e')
        self._boost = PressOnRepeat(self._flag, 'tab', 0.5)
        self._throttle = AxisToKeysLevel(self._flag, 'ctrl', 'shift', val_range=(30, 950))

    def run(self):
        while True:
            self._tick()

    def _tick(self):
        # Get events
        events = self._controller.tick()
        # Check if the controller is turned on
        if self._controller.state == 0:
            self._flag.clear()
            return
        self._flag.set()
        # Process joysticks - constant monitoring, not on value change
        self._lx.tick(self._controller.jst_L.x_axis.get_value())
        self._ly.tick(self._controller.jst_L.y_axis.get_value())
        self._lz.tick(self._controller.jst_L.z_axis.get_value())
        self._rx.tick(self._controller.jst_R.x_axis.get_value())
        self._ry.tick(self._controller.jst_R.y_axis.get_value())
        self._rz.tick(self._controller.jst_R.z_axis.get_value())
        # Process value change events
        for event in events:
            match event.subject:
                case self._controller.jst_L.button:
                    if event.new_value == 1:
                        self._boost.start()
                    else:
                        self._boost.stop()
                case self._controller.knob_L:
                    self._throttle.tick(event.new_value)


if __name__ == '__main__':
    sleep(1)
    Emulator(comport='COM5').run()
