"""
康威生命游戏 - 地图模块
负责管理与地图相关的所有数据操作
"""

import random
import copy


class GameMap:
    """
    游戏地图类
    管理二维网格中所有格子的状态
    """

    def __init__(self, rows, cols):
        """
        初始化地图

        Args:
            rows: 行数
            cols: 列数
        """
        self.rows = rows
        self.cols = cols
        self.grid = [[0] * cols for _ in range(rows)]
        self._backup_grid = None  # 用于保存重置前的状态

    def reset(self, life_ratio=0.3):
        """
        重置地图并按life_ratio随机填充活细胞

        Args:
            life_ratio: 初始存活比例 (0.0 - 1.0)
        """
        self.grid = [[0] * self.cols for _ in range(self.rows)]

        # 随机填充活细胞
        for row in range(self.rows):
            for col in range(self.cols):
                if random.random() < life_ratio:
                    self.grid[row][col] = 1

    def clear(self):
        """清空地图，所有格子设为死亡"""
        self.grid = [[0] * self.cols for _ in range(self.rows)]

    def get_neighbor_count(self, row, col):
        """
        获取指定格子周围的活邻居数量

        Args:
            row: 行索引
            col: 列索引

        Returns:
            int: 活邻居数量 (0-8)
        """
        count = 0

        # 检查周围8个方向
        for dr in [-1, 0, 1]:
            for dc in [-1, 0, 1]:
                if dr == 0 and dc == 0:
                    continue  # 跳过自身

                nr, nc = row + dr, col + dc

                # 边界检查
                if 0 <= nr < self.rows and 0 <= nc < self.cols:
                    count += self.grid[nr][nc]

        return count

    def set(self, row, col, val):
        """
        设置指定格子的状态

        Args:
            row: 行索引
            col: 列索引
            val: 状态值 (0=死亡, 1=存活)
        """
        if 0 <= row < self.rows and 0 <= col < self.cols:
            self.grid[row][col] = 1 if val else 0

    def get(self, row, col):
        """
        获取指定格子的状态

        Args:
            row: 行索引
            col: 列索引

        Returns:
            int: 格子状态 (0=死亡, 1=存活)
        """
        if 0 <= row < self.rows and 0 <= col < self.cols:
            return self.grid[row][col]
        return 0

    def toggle(self, row, col):
        """
        切换指定格子的状态

        Args:
            row: 行索引
            col: 列索引

        Returns:
            int: 切换后的状态
        """
        if 0 <= row < self.rows and 0 <= col < self.cols:
            self.grid[row][col] = 1 - self.grid[row][col]
            return self.grid[row][col]
        return 0

    def count_alive(self):
        """
        统计当前存活的细胞数量

        Returns:
            int: 存活细胞总数
        """
        return sum(sum(row) for row in self.grid)

    def resize(self, rows, cols):
        """
        调整地图大小

        Args:
            rows: 新的行数
            cols: 新的列数
        """
        new_grid = [[0] * cols for _ in range(rows)]

        # 复制原有数据
        for row in range(min(rows, self.rows)):
            for col in range(min(cols, self.cols)):
                new_grid[row][col] = self.grid[row][col]

        self.rows = rows
        self.cols = cols
        self.grid = new_grid

    def save_backup(self):
        """保存当前地图状态到备份"""
        self._backup_grid = copy.deepcopy(self.grid)

    def restore_backup(self):
        """从备份恢复地图状态"""
        if self._backup_grid:
            self.grid = copy.deepcopy(self._backup_grid)

    def load_pattern(self, pattern, start_row=None, start_col=None):
        """
        加载预设图案到地图

        Args:
            pattern: 图案二维列表 (1=存活, 0=死亡)
            start_row: 起始行位置 (默认居中)
            start_col: 起始列位置 (默认居中)
        """
        if not pattern:
            return

        pattern_rows = len(pattern)
        pattern_cols = len(pattern[0]) if pattern else 0

        # 默认居中放置
        if start_row is None:
            start_row = (self.rows - pattern_rows) // 2
        if start_col is None:
            start_col = (self.cols - pattern_cols) // 2

        # 放置图案
        for r in range(pattern_rows):
            for c in range(pattern_cols):
                row = start_row + r
                col = start_col + c
                if 0 <= row < self.rows and 0 <= col < self.cols:
                    self.grid[row][col] = pattern[r][c]

    def export_state(self):
        """
        导出地图状态为字符串

        Returns:
            str: 地图状态的字符串表示
        """
        lines = []
        for row in self.grid:
            lines.append(''.join(['1' if cell else '0' for cell in row]))
        return '\n'.join(lines)

    def import_state(self, state_str):
        """
        从字符串导入地图状态

        Args:
            state_str: 地图状态的字符串表示
        """
        lines = state_str.strip().split('\n')
        for r, line in enumerate(lines):
            if r >= self.rows:
                break
            for c, char in enumerate(line):
                if c >= self.cols:
                    break
                self.grid[r][c] = 1 if char == '1' else 0


# 预设图案定义
PATTERNS = {
    'glider': [
        [0, 1, 0],
        [0, 0, 1],
        [1, 1, 1]
    ],
    'small_exploder': [
        [0, 1, 0],
        [1, 1, 1],
        [1, 0, 1],
        [0, 1, 0]
    ],
    'exploder': [
        [1, 0, 0, 0, 1],
        [0, 1, 0, 1, 0],
        [1, 0, 0, 0, 1],
        [1, 0, 0, 0, 1],
        [1, 0, 0, 0, 1]
    ],
    'gosper_glider_gun': [
        [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0],
        [0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,1,0,1,0,0,0,0,0,0,0,0,0,0,0],
        [0,0,0,0,0,0,0,0,0,0,0,0,1,1,0,0,0,0,0,0,1,1,0,0,0,0,0,0,0,0,0,0,0,0,1,1],
        [0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,1,0,0,0,0,1,1,0,0,0,0,0,0,0,0,0,0,0,0,1,1],
        [1,1,0,0,0,0,0,0,0,0,1,0,0,0,0,1,0,0,0,0,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
        [1,1,0,0,0,0,0,0,0,0,1,0,0,0,1,0,0,0,0,0,0,0,1,0,1,0,0,0,0,0,0,0,0,0,0,0],
        [0,0,0,0,0,0,0,0,0,0,0,1,0,0,0,0,1,0,0,0,0,0,0,0,1,0,0,0,0,0,0,0,0,0,0,0],
        [0,0,0,0,0,0,0,0,0,0,0,0,1,1,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0,0],
    ],
    'spaceship': [
        [0, 1, 1, 1, 1],
        [1, 0, 0, 0, 1],
        [0, 0, 0, 0, 1],
        [1, 0, 0, 1, 0]
    ],
    'pulsar': [
        [0,0,1,1,1,0,0,0,1,1,1,0,0],
        [0,0,0,0,0,0,0,0,0,0,0,0,0],
        [1,0,0,0,0,1,0,1,0,0,0,0,1],
        [1,0,0,0,0,1,0,1,0,0,0,0,1],
        [1,0,0,0,0,1,0,1,0,0,0,0,1],
        [0,0,1,1,1,0,0,0,1,1,1,0,0],
        [0,0,0,0,0,0,0,0,0,0,0,0,0],
        [0,0,1,1,1,0,0,0,1,1,1,0,0],
        [1,0,0,0,0,1,0,1,0,0,0,0,1],
        [1,0,0,0,0,1,0,1,0,0,0,0,1],
        [1,0,0,0,0,1,0,1,0,0,0,0,1],
        [0,0,0,0,0,0,0,0,0,0,0,0,0],
        [0,0,1,1,1,0,0,0,1,1,1,0,0]
    ],
    'beacon': [
        [1, 1, 0, 0],
        [1, 1, 0, 0],
        [0, 0, 1, 1],
        [0, 0, 1, 1]
    ],
    'toad': [
        [0, 1, 1, 1],
        [1, 1, 1, 0]
    ],
    'lwss': [  # Lightweight Spaceship
        [0, 1, 0, 0, 1],
        [1, 0, 0, 0, 0],
        [1, 0, 0, 0, 1],
        [1, 1, 1, 1, 0]
    ],
    'pentadecathlon': [
        [0, 0, 1, 0, 0, 0, 0, 1, 0, 0],
        [1, 1, 0, 1, 1, 1, 1, 0, 1, 1],
        [0, 0, 1, 0, 0, 0, 0, 1, 0, 0]
    ]
}


def get_pattern_names():
    """获取所有预设图案的名称列表"""
    return list(PATTERNS.keys())


def get_pattern(name):
    """
    根据名称获取预设图案

    Args:
        name: 图案名称

    Returns:
        list: 图案二维列表，如果不存在返回None
    """
    return PATTERNS.get(name)


if __name__ == '__main__':
    # 测试代码
    game_map = GameMap(10, 10)
    game_map.reset(0.3)

    print("初始地图:")
    for row in game_map.grid:
        print(''.join(['■' if cell else '□' for cell in row]))

    print(f"\n存活细胞数: {game_map.count_alive()}")

    # 测试邻居计数
    print(f"\n位置(5,5)的邻居数: {game_map.get_neighbor_count(5, 5)}")

    # 测试图案加载
    game_map.clear()
    game_map.load_pattern(PATTERNS['glider'])
    print("\n加载滑翔机图案后:")
    for row in game_map.grid:
        print(''.join(['■' if cell else '□' for cell in row]))
