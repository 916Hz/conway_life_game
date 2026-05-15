"""
康威生命游戏 - 游戏逻辑模块
负责游戏核心规则的实现和状态管理
"""

from game_map import GameMap, PATTERNS


class LifeGame:
    """
    生命游戏类
    实现康威生命游戏的核心逻辑
    """

    # 游戏状态常量
    STATE_IDLE = 'idle'       # 空闲状态
    STATE_RUNNING = 'running' # 运行中
    STATE_PAUSED = 'paused'   # 已暂停
    STATE_ENDED = 'ended'     # 已结束（稳定或灭绝）

    def __init__(self, map_rows=50, map_cols=50, life_init_ratio=0.3):
        """
        初始化游戏

        Args:
            map_rows: 地图行数
            map_cols: 地图列数
            life_init_ratio: 初始存活比例
        """
        self.map = GameMap(map_rows, map_cols)
        self.life_init_ratio = life_init_ratio
        self.generation = 0
        self.state = self.STATE_IDLE
        self._prev_alive_count = 0
        self._stable_count = 0  # 用于检测稳定状态

        # 回调函数
        self._on_update_callback = None
        self._on_state_change_callback = None

    def initialize(self):
        """初始化游戏，重置地图和状态"""
        self.map.reset(self.life_init_ratio)
        self.generation = 0
        self.state = self.STATE_IDLE
        self._prev_alive_count = self.map.count_alive()
        self._stable_count = 0

    def reset(self, life_ratio=None):
        """
        重置游戏

        Args:
            life_ratio: 新的存活比例，None则使用原比例
        """
        if life_ratio is not None:
            self.life_init_ratio = life_ratio
        self.initialize()

    def clear(self):
        """清空地图"""
        self.map.clear()
        self.generation = 0
        self.state = self.STATE_IDLE
        self._stable_count = 0

    def game_cycle(self):
        """
        执行一次游戏循环
        根据康威规则更新所有格子状态
        """
        if self.state == self.STATE_ENDED:
            return

        rows = self.map.rows
        cols = self.map.cols

        # 创建新地图存储下一状态
        new_grid = [[0] * cols for _ in range(rows)]

        # 遍历所有格子，应用规则
        for row in range(rows):
            for col in range(cols):
                neighbors = self.map.get_neighbor_count(row, col)
                current_state = self.map.get(row, col)

                if current_state == 1:
                    # 存活细胞的规则
                    # 2或3个邻居 -> 存活，否则死亡
                    if neighbors in [2, 3]:
                        new_grid[row][col] = 1
                    else:
                        new_grid[row][col] = 0
                else:
                    # 死亡细胞的规则
                    # 恰好3个邻居 -> 复活
                    if neighbors == 3:
                        new_grid[row][col] = 1
                    else:
                        new_grid[row][col] = 0

        # 更新地图
        self.map.grid = new_grid
        self.generation += 1

        # 检测游戏状态
        self._check_game_state()

        # 触发更新回调
        if self._on_update_callback:
            self._on_update_callback()

    def _check_game_state(self):
        """检查游戏状态（是否稳定或灭绝）"""
        alive_count = self.map.count_alive()

        # 检测灭绝
        if alive_count == 0:
            self.state = self.STATE_ENDED
            if self._on_state_change_callback:
                self._on_state_change_callback(self.state, "所有细胞已灭绝")
            return

        # 检测稳定状态（连续多代存活细胞数不变）
        if alive_count == self._prev_alive_count:
            self._stable_count += 1
            if self._stable_count >= 10:  # 连续10代不变认为稳定
                self.state = self.STATE_ENDED
                if self._on_state_change_callback:
                    self._on_state_change_callback(self.state, "游戏已达到稳定状态")
        else:
            self._stable_count = 0

        self._prev_alive_count = alive_count

    def start(self):
        """开始游戏"""
        if self.state == self.STATE_ENDED:
            self.initialize()
        self.state = self.STATE_RUNNING
        if self._on_state_change_callback:
            self._on_state_change_callback(self.state, "游戏开始")

    def pause(self):
        """暂停游戏"""
        if self.state == self.STATE_RUNNING:
            self.state = self.STATE_PAUSED
            if self._on_state_change_callback:
                self._on_state_change_callback(self.state, "游戏暂停")

    def resume(self):
        """恢复游戏"""
        if self.state == self.STATE_PAUSED:
            self.state = self.STATE_RUNNING
            if self._on_state_change_callback:
                self._on_state_change_callback(self.state, "游戏继续")

    def toggle_pause(self):
        """切换暂停/运行状态"""
        if self.state == self.STATE_RUNNING:
            self.pause()
        elif self.state == self.STATE_PAUSED:
            self.resume()
        elif self.state == self.STATE_IDLE:
            self.start()

    def step(self):
        """单步执行"""
        if self.state == self.STATE_RUNNING:
            self.pause()
        if self.state != self.STATE_ENDED:
            self.game_cycle()

    def toggle_cell(self, row, col):
        """
        切换指定格子的状态

        Args:
            row: 行索引
            col: 列索引
        """
        self.map.toggle(row, col)
        # 重置稳定计数
        self._stable_count = 0
        self._prev_alive_count = self.map.count_alive()
        if self._on_update_callback:
            self._on_update_callback()

    def set_cell(self, row, col, alive=True):
        """
        设置指定格子的状态

        Args:
            row: 行索引
            col: 列索引
            alive: True为存活，False为死亡
        """
        self.map.set(row, col, alive)
        self._stable_count = 0
        self._prev_alive_count = self.map.count_alive()
        if self._on_update_callback:
            self._on_update_callback()

    def load_pattern(self, pattern_name, row=None, col=None):
        """
        加载预设图案

        Args:
            pattern_name: 图案名称
            row: 起始行位置
            col: 起始列位置
        """
        pattern = PATTERNS.get(pattern_name)
        if pattern:
            self.map.load_pattern(pattern, row, col)
            self._stable_count = 0
            self._prev_alive_count = self.map.count_alive()
            if self._on_update_callback:
                self._on_update_callback()

    def get_stats(self):
        """
        获取游戏统计信息

        Returns:
            dict: 包含代数、存活细胞数、状态等信息
        """
        return {
            'generation': self.generation,
            'alive_count': self.map.count_alive(),
            'state': self.state,
            'map_size': (self.map.rows, self.map.cols)
        }

    def is_running(self):
        """检查游戏是否正在运行"""
        return self.state == self.STATE_RUNNING

    def is_paused(self):
        """检查游戏是否暂停"""
        return self.state == self.STATE_PAUSED

    def is_ended(self):
        """检查游戏是否结束"""
        return self.state == self.STATE_ENDED

    def set_on_update(self, callback):
        """
        设置更新回调函数

        Args:
            callback: 回调函数，无参数
        """
        self._on_update_callback = callback

    def set_on_state_change(self, callback):
        """
        设置状态变化回调函数

        Args:
            callback: 回调函数，参数为(state, message)
        """
        self._on_state_change_callback = callback

    def resize_map(self, rows, cols):
        """
        调整地图大小

        Args:
            rows: 新的行数
            cols: 新的列数
        """
        self.map.resize(rows, cols)
        self.generation = 0
        self.state = self.STATE_IDLE
        self._stable_count = 0


if __name__ == '__main__':
    # 测试代码
    game = LifeGame(10, 10, 0.3)

    def on_update():
        print(f"更新: 代数={game.generation}, 存活={game.map.count_alive()}")

    def on_state_change(state, msg):
        print(f"状态变化: {state} - {msg}")

    game.set_on_update(on_update)
    game.set_on_state_change(on_state_change)

    print("初始状态:")
    print(f"代数: {game.generation}")
    print(f"存活细胞: {game.map.count_alive()}")

    print("\n开始游戏并执行5代:")
    game.start()
    for i in range(5):
        game.game_cycle()

    print(f"\n最终状态: {game.state}")
    print(f"代数: {game.generation}")
    print(f"存活细胞: {game.map.count_alive()}")
