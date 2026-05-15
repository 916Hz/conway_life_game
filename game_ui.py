"""
康威生命游戏 - UI模块
包含初始界面和游戏界面
"""

import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import threading
import os
from life_game import LifeGame
from game_timer import GameTimer, SpeedController
from game_map import get_pattern_names

# 尝试导入pygame用于音乐播放
try:
    import pygame
    pygame.mixer.init()
    PYGAME_AVAILABLE = True
except ImportError:
    PYGAME_AVAILABLE = False


class MusicPlayer:
    def __init__(self):
        self._playing = False
        self._paused = False
        self._music_file = None
        self._use_pygame = PYGAME_AVAILABLE
        self._thread = None
        self._stop_event = threading.Event()

    def play(self, music_file=None, loop=True):
        if self._playing:
            self.stop()
        
        self._music_file = music_file
        self._playing = True
        self._paused = False
        
        if self._use_pygame and music_file and os.path.exists(music_file):
            try:
                pygame.mixer.music.load(music_file)
                pygame.mixer.music.play(-1 if loop else 0)
                return
            except:
                pass
        
        self._stop_event.clear()
        self._thread = threading.Thread(target=self._play_loop, args=(music_file, loop), daemon=True)
        self._thread.start()

    def _play_loop(self, music_file, loop):
        try:
            import winsound
            if music_file and os.path.exists(music_file) and music_file.lower().endswith('.wav'):
                flags = winsound.SND_FILENAME | winsound.SND_ASYNC
                if loop:
                    flags |= winsound.SND_LOOP
                winsound.PlaySound(music_file, flags)
                while not self._stop_event.is_set():
                    self._stop_event.wait(0.1)
                winsound.PlaySound(None, 0)
            else:
                self._play_beep_music(loop)
        except ImportError:
            self._play_beep_music(loop)

    def _play_beep_music(self, loop):
        try:
            import winsound
            notes = [(523, 200), (659, 200), (784, 200), (1047, 400), (784, 200), (659, 200), (523, 400), (587, 200), (698, 200), (880, 200), (1175, 400), (880, 200), (698, 200), (587, 400)]
            while not self._stop_event.is_set():
                for freq, duration in notes:
                    if self._stop_event.is_set():
                        break
                    if not self._paused:
                        winsound.Beep(freq, duration)
                if not loop:
                    break
                self._stop_event.wait(0.5)
        except:
            while not self._stop_event.is_set():
                self._stop_event.wait(1)

    def stop(self):
        self._stop_event.set()
        self._playing = False
        self._paused = False
        if self._use_pygame:
            try:
                pygame.mixer.music.stop()
            except:
                pass
        try:
            import winsound
            winsound.PlaySound(None, 0)
        except:
            pass

    def pause(self):
        self._paused = True
        if self._use_pygame:
            try:
                pygame.mixer.music.pause()
            except:
                pass

    def resume(self):
        self._paused = False
        if self._use_pygame:
            try:
                pygame.mixer.music.unpause()
            except:
                pass

    def is_playing(self):
        return self._playing

    def get_current_file(self):
        return self._music_file


class StartScreen:
    def __init__(self, master, on_start_callback, music_player):
        self.master = master
        self.on_start_callback = on_start_callback
        self.music_player = music_player
        self._music_enabled = music_player.is_playing()
        self.frame = tk.Frame(master, bg='#1a1a2e')
        self.frame.pack(fill='both', expand=True)
        self._create_widgets()
        self._update_music_btn()

    def _create_widgets(self):
        title_frame = tk.Frame(self.frame, bg='#1a1a2e')
        title_frame.pack(pady=40)
        
        tk.Label(title_frame, text="康威生命游戏", font=('Microsoft YaHei', 32, 'bold'), fg='#00d4ff', bg='#1a1a2e').pack()
        tk.Label(title_frame, text="Conway's Game of Life", font=('Arial', 16, 'italic'), fg='#888888', bg='#1a1a2e').pack(pady=5)
        
        tk.Frame(self.frame, height=2, bg='#00d4ff').pack(fill='x', padx=100, pady=10)
        
        settings_frame = tk.Frame(self.frame, bg='#16213e', padx=40, pady=30)
        settings_frame.pack(pady=20, padx=50)
        
        # 地图大小
        size_frame = tk.Frame(settings_frame, bg='#16213e')
        size_frame.pack(fill='x', pady=10)
        tk.Label(size_frame, text="地图大小:", font=('Microsoft YaHei', 12), fg='#ffffff', bg='#16213e').pack(side='left', padx=5)
        self.rows_var = tk.StringVar(value="50")
        self.cols_var = tk.StringVar(value="50")
        tk.Entry(size_frame, textvariable=self.rows_var, width=8, font=('Arial', 12), justify='center').pack(side='left', padx=5)
        tk.Label(size_frame, text="x", font=('Arial', 14, 'bold'), fg='#ffffff', bg='#16213e').pack(side='left')
        tk.Entry(size_frame, textvariable=self.cols_var, width=8, font=('Arial', 12), justify='center').pack(side='left', padx=5)
        
        # 存活率
        ratio_frame = tk.Frame(settings_frame, bg='#16213e')
        ratio_frame.pack(fill='x', pady=10)
        tk.Label(ratio_frame, text="初始存活率:", font=('Microsoft YaHei', 12), fg='#ffffff', bg='#16213e').pack(side='left', padx=5)
        self.ratio_var = tk.DoubleVar(value=30)
        tk.Scale(ratio_frame, from_=0, to=100, orient='horizontal', variable=self.ratio_var, length=200, bg='#16213e', fg='#ffffff', highlightthickness=0, troughcolor='#0f3460').pack(side='left', padx=10)
        tk.Label(ratio_frame, text="%", font=('Arial', 12), fg='#ffffff', bg='#16213e').pack(side='left')
        
        # 速度
        speed_frame = tk.Frame(settings_frame, bg='#16213e')
        speed_frame.pack(fill='x', pady=10)
        tk.Label(speed_frame, text="游戏速度:", font=('Microsoft YaHei', 12), fg='#ffffff', bg='#16213e').pack(side='left', padx=5)
        self.speed_var = tk.StringVar(value="正常")
        self._speed_map = {"非常慢": "very_slow", "慢": "slow", "正常": "normal", "快": "fast", "非常快": "very_fast", "极速": "ultra_fast"}
        speed_combo = ttk.Combobox(speed_frame, textvariable=self.speed_var, values=list(self._speed_map.keys()), state='readonly', width=10, font=('Microsoft YaHei', 11))
        speed_combo.current(2)
        speed_combo.pack(side='left', padx=10)
        
        # 音乐控制
        music_frame = tk.Frame(settings_frame, bg='#16213e')
        music_frame.pack(fill='x', pady=10)
        tk.Label(music_frame, text="背景音乐:", font=('Microsoft YaHei', 12), fg='#ffffff', bg='#16213e').pack(side='left', padx=5)
        
        self.music_btn = tk.Button(music_frame, text="开启", font=('Microsoft YaHei', 11), fg='#ffffff', bg='#00aa00', activebackground='#008800', width=8, cursor='hand2', relief='flat', command=self._toggle_music)
        self.music_btn.pack(side='left', padx=5)
        
        self.import_btn = tk.Button(music_frame, text="导入音乐", font=('Microsoft YaHei', 11), fg='#ffffff', bg='#0f3460', activebackground='#16213e', width=10, cursor='hand2', relief='flat', command=self._import_music)
        self.import_btn.pack(side='left', padx=5)
        
        self.music_label = tk.Label(music_frame, text="(未导入)", font=('Arial', 9), fg='#888888', bg='#16213e')
        self.music_label.pack(side='left', padx=5)
        
        # 按钮区域
        button_frame = tk.Frame(self.frame, bg='#1a1a2e')
        button_frame.pack(pady=30)
        
        tk.Button(button_frame, text="开始游戏", font=('Microsoft YaHei', 16, 'bold'), fg='#ffffff', bg='#00d4ff', activebackground='#00a8cc', width=15, height=2, cursor='hand2', relief='flat', command=self._on_start).pack(pady=10)
        tk.Button(button_frame, text="游戏说明", font=('Microsoft YaHei', 12), fg='#ffffff', bg='#0f3460', activebackground='#16213e', width=15, cursor='hand2', relief='flat', command=self._show_help).pack(pady=5)
        tk.Button(button_frame, text="退出游戏", font=('Microsoft YaHei', 12, 'bold'), fg='#ffffff', bg='#aa0000', activebackground='#880000', width=15, cursor='hand2', relief='flat', command=self._on_exit).pack(pady=5)
        tk.Label(self.frame, text="版本 1.5", font=('Arial', 10), fg='#555555', bg='#1a1a2e').pack(side='bottom', pady=10)

    def _update_music_btn(self):
        if self.music_player.is_playing():
            self.music_btn.config(text="关闭", bg='#aa0000')
            self._music_enabled = True
        else:
            self.music_btn.config(text="开启", bg='#00aa00')
            self._music_enabled = False
        
        if self.music_player.get_current_file():
            filename = os.path.basename(self.music_player.get_current_file())
            if len(filename) > 15:
                filename = filename[:12] + "..."
            self.music_label.config(text=filename, fg='#00ff00')

    def _toggle_music(self):
        if self._music_enabled:
            self.music_player.stop()
            self.music_btn.config(text="开启", bg='#00aa00')
            self._music_enabled = False
        else:
            self.music_player.play()
            self.music_btn.config(text="关闭", bg='#aa0000')
            self._music_enabled = True

    def _import_music(self):
        file_path = filedialog.askopenfilename(
            title="选择音乐文件",
            filetypes=[("音频文件", "*.wav;*.mp3"), ("WAV文件", "*.wav"), ("MP3文件", "*.mp3"), ("所有文件", "*.*")]
        )
        if file_path:
            self.music_player.play(file_path)
            self._music_enabled = True
            self.music_btn.config(text="关闭", bg='#aa0000')
            filename = os.path.basename(file_path)
            if len(filename) > 15:
                filename = filename[:12] + "..."
            self.music_label.config(text=filename, fg='#00ff00')

    def _on_start(self):
        try:
            rows = int(self.rows_var.get())
            cols = int(self.cols_var.get())
            if rows < 10 or cols < 10 or rows > 200 or cols > 200:
                messagebox.showwarning("警告", "地图大小必须在10-200之间")
                return
            ratio = self.ratio_var.get() / 100.0
            speed_name = self._speed_map.get(self.speed_var.get(), 'normal')
            settings = {'rows': rows, 'cols': cols, 'ratio': ratio, 'speed': speed_name}
            self.on_start_callback(settings)
        except ValueError:
            messagebox.showerror("错误", "请输入有效的数字")

    def _on_exit(self):
        self.music_player.stop()
        self.master.quit()

    def _show_help(self):
        help_text = """【康威生命游戏规则】

生命游戏是英国数学家约翰·康威于1970年发明的细胞自动机。

【基本规则】
1. 存活规则：活细胞周围有2或3个活邻居则继续存活
2. 死亡规则：少于2个邻居因孤独死亡，超过3个邻居因拥挤死亡
3. 繁殖规则：死细胞周围恰好有3个活邻居则复活

【操作说明】
- 鼠标左键：切换格子状态
- 空格键：开始/暂停
- N键：单步执行
- R键：重置游戏
- +/-键：调节速度
- ESC键：返回主菜单"""
        
        win = tk.Toplevel(self.master)
        win.title("游戏说明")
        win.geometry("450x500")
        win.configure(bg='#1a1a2e')
        text = tk.Text(win, font=('Microsoft YaHei', 11), fg='#ffffff', bg='#16213e', wrap='word', padx=20, pady=20)
        text.pack(fill='both', expand=True, padx=20, pady=20)
        text.insert('1.0', help_text)
        text.config(state='disabled')

    def show(self):
        self.frame.pack(fill='both', expand=True)
        self._update_music_btn()

    def hide(self):
        self.frame.pack_forget()

    def destroy(self):
        self.frame.destroy()


class GameScreen:
    THEMES = {
        'classic': {'bg': '#1a1a2e', 'grid_bg': '#0f0f1a', 'alive': '#00ff00', 'dead': '#1a1a1a', 'grid_line': '#333333'},
        'ocean': {'bg': '#0a1628', 'grid_bg': '#051020', 'alive': '#00d4ff', 'dead': '#0a1628', 'grid_line': '#1a3a5c'},
        'fire': {'bg': '#1a0a0a', 'grid_bg': '#0f0505', 'alive': '#ff4500', 'dead': '#1a0a0a', 'grid_line': '#3a1a1a'},
        'purple': {'bg': '#1a0a2e', 'grid_bg': '#0f051a', 'alive': '#bf00ff', 'dead': '#1a0a2e', 'grid_line': '#3a1a5c'}
    }

    def __init__(self, master, settings, on_back_callback):
        self.master = master
        self.settings = settings
        self.on_back_callback = on_back_callback
        self.rows = settings['rows']
        self.cols = settings['cols']
        self.ratio = settings['ratio']
        self.speed = settings['speed']
        self.cell_size = self._calculate_cell_size()
        self.current_theme = 'ocean'
        self.game = LifeGame(self.rows, self.cols, self.ratio)
        self.game.initialize()
        self.timer = GameTimer(self._on_timer_trigger, 150)
        self.speed_ctrl = SpeedController(self.timer)
        self.speed_ctrl.set_level(self.speed)
        self.frame = tk.Frame(master, bg='#1a1a2e')
        self.frame.pack(fill='both', expand=True)
        self._create_widgets()
        self._bind_events()
        self._draw_grid()
        self._update_info()

    def _calculate_cell_size(self):
        max_width, max_height = 700, 500
        cell_w = max_width // self.cols
        cell_h = max_height // self.rows
        return max(5, min(20, min(cell_w, cell_h)))

    def _create_widgets(self):
        theme = self.THEMES[self.current_theme]
        
        # 顶部信息栏
        info_frame = tk.Frame(self.frame, bg=theme['bg'], height=50)
        info_frame.pack(fill='x', padx=10, pady=5)
        info_frame.pack_propagate(False)
        
        # 代数
        gen_container = tk.Frame(info_frame, bg=theme['bg'])
        gen_container.pack(side='left', padx=15)
        tk.Label(gen_container, text="代数:", font=('Microsoft YaHei', 11), fg='#888888', bg=theme['bg']).pack(side='left')
        self.gen_label = tk.Label(gen_container, text="0", font=('Arial', 18, 'bold'), fg='#00d4ff', bg=theme['bg'])
        self.gen_label.pack(side='left', padx=5)
        
        # 存活细胞
        alive_container = tk.Frame(info_frame, bg=theme['bg'])
        alive_container.pack(side='left', padx=15)
        tk.Label(alive_container, text="存活:", font=('Microsoft YaHei', 11), fg='#888888', bg=theme['bg']).pack(side='left')
        self.alive_label = tk.Label(alive_container, text="0", font=('Arial', 18, 'bold'), fg='#00ff00', bg=theme['bg'])
        self.alive_label.pack(side='left', padx=5)
        
        # 状态
        state_container = tk.Frame(info_frame, bg=theme['bg'])
        state_container.pack(side='left', padx=15)
        tk.Label(state_container, text="状态:", font=('Microsoft YaHei', 11), fg='#888888', bg=theme['bg']).pack(side='left')
        self.state_label = tk.Label(state_container, text="空闲", font=('Microsoft YaHei', 12, 'bold'), fg='#ffaa00', bg=theme['bg'])
        self.state_label.pack(side='left', padx=5)
        
        # 速度
        speed_container = tk.Frame(info_frame, bg=theme['bg'])
        speed_container.pack(side='right', padx=15)
        tk.Label(speed_container, text="速度:", font=('Microsoft YaHei', 11), fg='#888888', bg=theme['bg']).pack(side='left')
        self.speed_label = tk.Label(speed_container, text=self.speed_ctrl.get_display_name(), font=('Microsoft YaHei', 12, 'bold'), fg='#ff88ff', bg=theme['bg'])
        self.speed_label.pack(side='left', padx=5)
        
        # 游戏区域
        main_frame = tk.Frame(self.frame, bg='#1a1a2e')
        main_frame.pack(fill='both', expand=True, padx=10, pady=5)
        
        canvas_frame = tk.Frame(main_frame, bg=theme['grid_bg'])
        canvas_frame.pack(side='left', fill='both', expand=True)
        
        canvas_width = min(self.cols * self.cell_size, 800)
        canvas_height = min(self.rows * self.cell_size, 600)
        self.canvas = tk.Canvas(canvas_frame, width=canvas_width, height=canvas_height, bg=theme['grid_bg'], highlightthickness=0, confine=True)
        self.canvas.pack(expand=True)
        
        # 绑定鼠标事件
        self.canvas.bind('<Button-1>', self._on_canvas_click)
        self.canvas.bind('<B1-Motion>', self._on_canvas_drag)
        
        # 右侧面板
        side_frame = tk.Frame(main_frame, bg=theme['bg'], width=150)
        side_frame.pack(side='right', fill='y', padx=(10, 0))
        side_frame.pack_propagate(False)
        
        tk.Label(side_frame, text="图案选择", font=('Microsoft YaHei', 11, 'bold'), fg='#ffffff', bg=theme['bg']).pack(pady=8)
        
        # 空白和随机
        tk.Button(side_frame, text="空白地图", font=('Microsoft YaHei', 9), fg='#ffffff', bg='#333333', activebackground='#444444', width=14, cursor='hand2', relief='flat', command=self._clear_map).pack(pady=2)
        tk.Button(side_frame, text="随机生成", font=('Microsoft YaHei', 9), fg='#ffffff', bg='#333333', activebackground='#444444', width=14, cursor='hand2', relief='flat', command=self._random_generate).pack(pady=2)
        
        tk.Frame(side_frame, height=2, bg='#333333').pack(fill='x', pady=8)
        tk.Label(side_frame, text="预设图案", font=('Microsoft YaHei', 10, 'bold'), fg='#888888', bg=theme['bg']).pack(pady=3)
        
        patterns = {'glider': '滑翔机', 'small_exploder': '小型爆炸', 'exploder': '爆炸', 'gosper_glider_gun': '滑翔机枪', 'spaceship': '太空船', 'pulsar': '脉冲星', 'beacon': '信标', 'toad': '蟾蜍'}
        for name, display in patterns.items():
            tk.Button(side_frame, text=display, font=('Microsoft YaHei', 9), fg='#ffffff', bg='#0f3460', activebackground='#16213e', width=14, cursor='hand2', relief='flat', command=lambda n=name: self._load_pattern(n)).pack(pady=1)
        
        tk.Frame(side_frame, height=2, bg='#333333').pack(fill='x', pady=8)
        tk.Label(side_frame, text="颜色主题", font=('Microsoft YaHei', 11, 'bold'), fg='#ffffff', bg=theme['bg']).pack(pady=5)
        
        # 4个主题
        themes = {'classic': '经典绿', 'ocean': '海洋蓝', 'fire': '烈焰红', 'purple': '梦幻紫'}
        for key, name in themes.items():
            tk.Button(side_frame, text=name, font=('Microsoft YaHei', 9), fg='#ffffff', bg='#0f3460', activebackground='#16213e', width=14, cursor='hand2', relief='flat', command=lambda t=key: self._change_theme(t)).pack(pady=2)
        
        # 控制栏
        control_frame = tk.Frame(self.frame, bg=theme['bg'], height=60)
        control_frame.pack(fill='x', side='bottom', padx=10, pady=10)
        control_frame.pack_propagate(False)
        
        btn_style = {'font': ('Microsoft YaHei', 10), 'width': 8, 'height': 1, 'cursor': 'hand2', 'relief': 'flat'}
        
        self.start_btn = tk.Button(control_frame, text="开始", fg='#ffffff', bg='#00aa00', activebackground='#008800', command=self._toggle_game, **btn_style)
        self.start_btn.pack(side='left', padx=5)
        tk.Button(control_frame, text="单步", fg='#ffffff', bg='#0088ff', activebackground='#0066cc', command=self._step, **btn_style).pack(side='left', padx=5)
        tk.Button(control_frame, text="重置", fg='#ffffff', bg='#ff8800', activebackground='#cc6600', command=self._reset, **btn_style).pack(side='left', padx=5)
        
        # 返回初始界面按钮 - 更明显
        return_btn = tk.Button(control_frame, text="返回主菜单", fg='#ffffff', bg='#aa0000', activebackground='#880000', width=12, height=1, cursor='hand2', relief='flat', font=('Microsoft YaHei', 11, 'bold'), command=self._go_back)
        return_btn.pack(side='right', padx=5)

    def _bind_events(self):
        self.master.bind('<space>', lambda e: self._toggle_game())
        self.master.bind('<n>', lambda e: self._step())
        self.master.bind('<N>', lambda e: self._step())
        self.master.bind('<r>', lambda e: self._reset())
        self.master.bind('<R>', lambda e: self._reset())
        self.master.bind('<plus>', lambda e: self._speed_up())
        self.master.bind('<equal>', lambda e: self._speed_up())
        self.master.bind('<minus>', lambda e: self._slow_down())
        self.master.bind('<Escape>', lambda e: self._go_back())
        self.game.set_on_update(self._on_game_update)
        self.game.set_on_state_change(self._on_state_change)

    def _draw_grid(self):
        theme = self.THEMES[self.current_theme]
        self.canvas.delete('all')
        for row in range(self.rows):
            for col in range(self.cols):
                x1, y1 = col * self.cell_size, row * self.cell_size
                x2, y2 = x1 + self.cell_size, y1 + self.cell_size
                color = theme['alive'] if self.game.map.get(row, col) == 1 else theme['dead']
                self.canvas.create_rectangle(x1, y1, x2, y2, fill=color, outline=theme['grid_line'], tags=f'cell_{row}_{col}')

    def _on_canvas_click(self, event):
        col = int(event.x) // self.cell_size
        row = int(event.y) // self.cell_size
        if 0 <= row < self.rows and 0 <= col < self.cols:
            self.game.toggle_cell(row, col)
            self._update_cell(row, col)
            self._update_info()

    def _on_canvas_drag(self, event):
        col = int(event.x) // self.cell_size
        row = int(event.y) // self.cell_size
        if 0 <= row < self.rows and 0 <= col < self.cols and self.game.map.get(row, col) == 0:
            self.game.set_cell(row, col, True)
            self._update_cell(row, col)
            self._update_info()

    def _update_cell(self, row, col):
        theme = self.THEMES[self.current_theme]
        color = theme['alive'] if self.game.map.get(row, col) == 1 else theme['dead']
        self.canvas.itemconfig(f'cell_{row}_{col}', fill=color)

    def _toggle_game(self):
        if self.game.is_running():
            self.game.pause()
            self.timer.pause()
            self.start_btn.config(text="继续", bg='#00aa00')
        else:
            if self.game.is_ended():
                self.game.initialize()
            self.game.start()
            self.timer.resume()
            if not self.timer.is_running():
                self.timer.start()
            self.start_btn.config(text="暂停", bg='#ff6600')
        self._update_info()

    def _step(self):
        if self.game.is_running():
            self._toggle_game()
        self.game.step()
        self._draw_grid()
        self._update_info()

    def _reset(self):
        self.timer.stop()
        self.game.reset(self.ratio)
        self.start_btn.config(text="开始", bg='#00aa00')
        self._draw_grid()
        self._update_info()

    def _clear_map(self):
        self.timer.stop()
        self.game.clear()
        self.start_btn.config(text="开始", bg='#00aa00')
        self._draw_grid()
        self._update_info()

    def _random_generate(self):
        self.timer.stop()
        self.game.initialize()
        self.start_btn.config(text="开始", bg='#00aa00')
        self._draw_grid()
        self._update_info()

    def _load_pattern(self, pattern_name):
        self.timer.stop()
        self.game.clear()
        self.game.load_pattern(pattern_name)
        self.start_btn.config(text="开始", bg='#00aa00')
        self._draw_grid()
        self._update_info()

    def _change_theme(self, theme_name):
        self.current_theme = theme_name
        theme = self.THEMES[theme_name]
        self.frame.config(bg=theme['bg'])
        self._draw_grid()

    def _speed_up(self):
        self.speed_ctrl.increase_speed()
        self.speed_label.config(text=self.speed_ctrl.get_display_name())

    def _slow_down(self):
        self.speed_ctrl.decrease_speed()
        self.speed_label.config(text=self.speed_ctrl.get_display_name())

    def _on_timer_trigger(self):
        if self.game.is_running():
            self.game.game_cycle()
            self._draw_grid()
            self._update_info()

    def _on_game_update(self):
        pass

    def _on_state_change(self, state, message):
        state_text = {'idle': '空闲', 'running': '运行中', 'paused': '已暂停', 'ended': '已结束'}
        self.state_label.config(text=state_text.get(state, state))
        if state == LifeGame.STATE_ENDED:
            self.timer.stop()
            self.start_btn.config(text="开始", bg='#00aa00')
            messagebox.showinfo("游戏结束", message)

    def _update_info(self):
        stats = self.game.get_stats()
        self.gen_label.config(text=str(stats['generation']))
        self.alive_label.config(text=str(stats['alive_count']))
        state = stats['state']
        state_text = {'idle': '空闲', 'running': '运行中', 'paused': '已暂停', 'ended': '已结束'}
        self.state_label.config(text=state_text.get(state, state))

    def _go_back(self):
        self.timer.stop()
        # 解除所有键盘绑定
        for key in ['<space>', '<n>', '<N>', '<r>', '<R>', '<plus>', '<equal>', '<minus>', '<Escape>']:
            try:
                self.master.unbind(key)
            except:
                pass
        # 销毁自己并通过回调返回
        self.destroy()
        self.on_back_callback()

    def show(self):
        self.frame.pack(fill='both', expand=True)

    def hide(self):
        self.frame.pack_forget()

    def destroy(self):
        self.timer.stop()
        try:
            self.frame.destroy()
        except tk.TclError:
            pass


class GameUI:
    def __init__(self, master):
        self.master = master
        self.start_screen = None
        self.game_screen = None
        # 音乐播放器提升到GameUI级别
        self.music_player = MusicPlayer()
        
        self.master.title("康威生命游戏 - Conway's Game of Life")
        self.master.geometry("1000x700")
        self.master.minsize(800, 600)
        self.master.configure(bg='#1a1a2e')
        self._center_window()
        self._show_start_screen()

    def _center_window(self):
        self.master.update_idletasks()
        width = self.master.winfo_width()
        height = self.master.winfo_height()
        x = (self.master.winfo_screenwidth() // 2) - (width // 2)
        y = (self.master.winfo_screenheight() // 2) - (height // 2)
        self.master.geometry(f'{width}x{height}+{x}+{y}')

    def _show_start_screen(self):
        if self.game_screen is not None:
            try:
                self.game_screen.destroy()
            except tk.TclError:
                pass
            self.game_screen = None
        self.start_screen = StartScreen(self.master, self._on_start_game, self.music_player)
        self.start_screen.show()

    def _on_start_game(self, settings):
        if self.start_screen is not None:
            try:
                self.start_screen.destroy()
            except tk.TclError:
                pass
            self.start_screen = None
        self.game_screen = GameScreen(self.master, settings, self._on_back_to_menu)
        self.game_screen.show()

    def _on_back_to_menu(self):
        self._show_start_screen()


if __name__ == '__main__':
    root = tk.Tk()
    app = GameUI(root)
    root.mainloop()
