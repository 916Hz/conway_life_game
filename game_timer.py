"""
康威生命游戏 - 计时模块
负责游戏的时间控制和速度调节
"""

import threading
import time


class GameTimer:
    """
    游戏计时器类
    以指定间隔触发回调函数
    """

    # 预设速度等级（毫秒）
    SPEED_LEVELS = {
        'very_slow': 500,    # 非常慢
        'slow': 300,         # 慢
        'normal': 150,       # 正常
        'fast': 80,          # 快
        'very_fast': 30,     # 非常快
        'ultra_fast': 10     # 极速
    }

    def __init__(self, trigger_callback, interval=150):
        """
        初始化计时器

        Args:
            trigger_callback: 触发时调用的函数
            interval: 触发间隔（毫秒）
        """
        self._trigger_callback = trigger_callback
        self._interval = interval / 1000.0  # 转换为秒
        self._running = False
        self._paused = False
        self._thread = None
        self._lock = threading.Lock()

    def start(self):
        """启动计时器"""
        with self._lock:
            if self._running:
                return

            self._running = True
            self._paused = False
            self._thread = threading.Thread(target=self._run, daemon=True)
            self._thread.start()

    def stop(self):
        """停止计时器"""
        with self._lock:
            self._running = False
            self._paused = False

    def pause(self):
        """暂停计时器"""
        with self._lock:
            self._paused = True

    def resume(self):
        """恢复计时器"""
        with self._lock:
            self._paused = False

    def toggle_pause(self):
        """切换暂停/恢复状态"""
        with self._lock:
            self._paused = not self._paused

    def is_running(self):
        """检查计时器是否正在运行"""
        return self._running and not self._paused

    def is_paused(self):
        """检查计时器是否暂停"""
        return self._paused

    def set_interval(self, interval_ms):
        """
        设置触发间隔

        Args:
            interval_ms: 间隔时间（毫秒）
        """
        with self._lock:
            self._interval = interval_ms / 1000.0

    def get_interval(self):
        """
        获取当前触发间隔

        Returns:
            float: 间隔时间（毫秒）
        """
        return self._interval * 1000

    def set_speed(self, speed_name):
        """
        根据预设名称设置速度

        Args:
            speed_name: 速度名称 ('very_slow', 'slow', 'normal', 'fast', 'very_fast', 'ultra_fast')

        Returns:
            bool: 是否设置成功
        """
        if speed_name in self.SPEED_LEVELS:
            self.set_interval(self.SPEED_LEVELS[speed_name])
            return True
        return False

    def get_speed_name(self):
        """
        获取当前速度对应的名称

        Returns:
            str: 速度名称
        """
        current_interval = self.get_interval()
        for name, interval in self.SPEED_LEVELS.items():
            if current_interval == interval:
                return name
        return 'custom'

    def speed_up(self):
        """加快速度"""
        current = self.get_interval()
        new_interval = max(10, current - 30)  # 最小10ms
        self.set_interval(new_interval)
        return new_interval

    def slow_down(self):
        """减慢速度"""
        current = self.get_interval()
        new_interval = min(1000, current + 30)  # 最大1000ms
        self.set_interval(new_interval)
        return new_interval

    def _run(self):
        """计时器主循环（在独立线程中运行）"""
        while self._running:
            with self._lock:
                if self._paused:
                    # 暂停时短暂休眠
                    time.sleep(0.05)
                    continue

                interval = self._interval

            # 触发回调
            if self._trigger_callback:
                try:
                    self._trigger_callback()
                except Exception as e:
                    print(f"Timer callback error: {e}")

            # 等待下一个周期
            time.sleep(interval)

    def __del__(self):
        """析构时停止计时器"""
        self.stop()


class SpeedController:
    """
    速度控制器
    提供更友好的速度控制接口
    """

    # 速度等级列表（从慢到快）
    SPEED_ORDER = ['very_slow', 'slow', 'normal', 'fast', 'very_fast', 'ultra_fast']

    # 速度显示名称
    SPEED_DISPLAY_NAMES = {
        'very_slow': '非常慢',
        'slow': '慢',
        'normal': '正常',
        'fast': '快',
        'very_fast': '非常快',
        'ultra_fast': '极速'
    }

    def __init__(self, timer):
        """
        初始化速度控制器

        Args:
            timer: GameTimer实例
        """
        self._timer = timer
        self._current_level = 2  # 默认 'normal'

    def set_level(self, level_name):
        """
        设置速度等级

        Args:
            level_name: 速度等级名称
        """
        if level_name in self.SPEED_ORDER:
            self._timer.set_speed(level_name)
            self._current_level = self.SPEED_ORDER.index(level_name)

    def get_level(self):
        """
        获取当前速度等级名称

        Returns:
            str: 速度等级名称
        """
        return self.SPEED_ORDER[self._current_level]

    def get_display_name(self):
        """
        获取当前速度的显示名称

        Returns:
            str: 速度显示名称
        """
        return self.SPEED_DISPLAY_NAMES.get(self.get_level(), '自定义')

    def increase_speed(self):
        """提高速度（降低间隔）"""
        if self._current_level < len(self.SPEED_ORDER) - 1:
            self._current_level += 1
            self._timer.set_speed(self.SPEED_ORDER[self._current_level])

    def decrease_speed(self):
        """降低速度（增加间隔）"""
        if self._current_level > 0:
            self._current_level -= 1
            self._timer.set_speed(self.SPEED_ORDER[self._current_level])

    def get_interval_ms(self):
        """
        获取当前间隔时间（毫秒）

        Returns:
            int: 间隔时间
        """
        return int(self._timer.get_interval())


if __name__ == '__main__':
    # 测试代码
    print("测试游戏计时器...")

    call_count = 0

    def on_trigger():
        global call_count
        call_count += 1
        print(f"触发 #{call_count}, 时间: {time.strftime('%H:%M:%S')}")

    timer = GameTimer(on_trigger, 500)
    speed_ctrl = SpeedController(timer)

    print(f"初始速度: {speed_ctrl.get_display_name()}")
    print(f"初始间隔: {speed_ctrl.get_interval_ms()}ms")

    print("\n启动计时器...")
    timer.start()

    time.sleep(2)

    print("\n暂停计时器...")
    timer.pause()
    time.sleep(1)

    print("\n恢复计时器...")
    timer.resume()
    time.sleep(1)

    print("\n提高速度...")
    speed_ctrl.increase_speed()
    print(f"新速度: {speed_ctrl.get_display_name()}")
    time.sleep(1)

    print("\n停止计时器...")
    timer.stop()

    print(f"\n总触发次数: {call_count}")
