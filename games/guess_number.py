import tkinter as tk
from tkinter import ttk, messagebox
import random
import time
import os
from games.base_game import BaseGame

class GuessNumberGame(BaseGame):
    """猜数字游戏"""
    def init_game(self):
        # 难度选择
        self.difficulty = tk.StringVar(value="简单")

        difficulty_frame = ttk.LabelFrame(self.parent, text="难度选择")
        difficulty_frame.pack(pady=10)

        ttk.Radiobutton(difficulty_frame, text="简单(1-50)",
                       variable=self.difficulty, value="简单").pack(side='left', padx=5)
        ttk.Radiobutton(difficulty_frame, text="中等(1-100)",
                       variable=self.difficulty, value="中等").pack(side='left', padx=5)
        ttk.Radiobutton(difficulty_frame, text="困难(1-200)",
                       variable=self.difficulty, value="困难").pack(side='left', padx=5)

        # 游戏信息显示
        self.info_frame = ttk.LabelFrame(self.parent, text="游戏信息")
        self.info_frame.pack(pady=10)

        player_data = self.game_center.game_data["players"][self.player]["guess_number"]
        self.score_label = ttk.Label(self.info_frame,
                                       text=f"最高分: {player_data['high_score']}")
        self.score_label.pack()

        self.games_label = ttk.Label(self.info_frame,
                                       text=f"游戏次数: {player_data['total_games']}")
        self.games_label.pack()

        best_time = player_data.get("best_time")
        self.best_time_label = ttk.Label(self.info_frame,
                                          text=f"最快时间: {best_time:.2f}秒" if best_time else "最快时间: 未记录")
        self.best_time_label.pack()

        self.attempts_label = ttk.Label(self.info_frame, text="尝试次数: 0")
        self.attempts_label.pack()

        # 计时器标签
        self.timer_label = ttk.Label(self.info_frame, text="用时: 0.00秒")
        self.timer_label.pack()

        # 开始游戏按钮
        self.start_button = ttk.Button(self.parent, text="开始新游戏",
                                         command=self.start_game)
        self.start_button.pack(pady=10)

        # 提示信息
        self.hint_label = ttk.Label(self.parent, text="点击'开始新游戏'开始游戏")
        self.hint_label.pack(pady=10)

        # 游戏控制框架（初始隐藏）
        self.control_frame = ttk.Frame(self.parent)

        # 初始化游戏变量
        self.target = 0
        self.attempts = 0
        self.max_attempts = 10
        self.range = 50
        self.start_time = None
        self.timer_running = False

    def start_game(self, resume=False):
        """开始新的猜数字游戏"""
        if not resume:
            # 根据难度设置范围
            if self.difficulty.get() == "简单":
                self.range = 50
                self.max_attempts = 10
            elif self.difficulty.get() == "中等":
                self.range = 100
                self.max_attempts = 15
            else:
                self.range = 200
                self.max_attempts = 20

            self.target = random.randint(1, self.range)
            self.attempts = 0
            self.start_time = time.time()

        self.attempts_label.config(text=f"尝试次数: {self.attempts}")
        self.hint_label.config(text=f"我已经想好了一个1-{self.range}的数字，开始猜吧！")

        # 显示游戏控制界面
        self.control_frame.pack(pady=10)

        # 清空并创建输入控件
        for widget in self.control_frame.winfo_children():
            widget.destroy()

        self.entry = ttk.Entry(self.control_frame, width=20)
        self.entry.pack(side='left', padx=5)

        ttk.Button(self.control_frame, text="提交",
                  command=self.check_guess).pack(side='left', padx=5)

        self.entry.focus()

        # 开始计时
        self.timer_running = True
        self.update_timer()

    def update_timer(self):
        """更新猜数字游戏计时器"""
        if self.timer_running and self.start_time is not None:
            elapsed = time.time() - self.start_time
            self.timer_label.config(text=f"用时: {elapsed:.2f}秒")
            self.game_center.root.after(100, self.update_timer)

    def check_guess(self):
        """检查猜的数字"""
        try:
            guess = int(self.entry.get())
            self.attempts += 1
            self.attempts_label.config(text=f"尝试次数: {self.attempts}")

            if guess == self.target:
                # 停止计时
                self.timer_running = False
                elapsed = time.time() - self.start_time

                score = max(100 - self.attempts * 5, 10)
                player_data = self.game_center.game_data["players"][self.player]["guess_number"]

                if score > player_data["high_score"]:
                    player_data["high_score"] = score
                    self.score_label.config(text=f"最高分: {score}")

                if player_data.get("best_time") is None or elapsed < player_data["best_time"]:
                    player_data["best_time"] = elapsed
                    self.best_time_label.config(text=f"最快时间: {elapsed:.2f}秒")

                player_data["total_games"] += 1
                self.games_label.config(text=f"游戏次数: {player_data['total_games']}")

                self.game_center.save_data()
                if os.path.exists(self.game_center.save_file):
                    os.remove(self.game_center.save_file)

                messagebox.showinfo("恭喜", f"你猜对了！\n得分：{score}\n用时：{elapsed:.2f}秒")
                self.end_game()
            elif guess < self.target:
                self.hint_label.config(text="太小了！再试试")
            else:
                self.hint_label.config(text="太大了！再试试")

            if self.attempts >= self.max_attempts and guess != self.target:
                self.timer_running = False
                elapsed = time.time() - self.start_time
                messagebox.showinfo("游戏结束", f"很遗憾，正确答案是{self.target}\n用时：{elapsed:.2f}秒")
                self.end_game()

            self.entry.delete(0, tk.END)
        except ValueError:
            messagebox.showerror("错误", "请输入有效的数字")

    def end_game(self):
        """结束猜数字游戏"""
        # 隐藏游戏控制界面
        self.control_frame.pack_forget()
        self.hint_label.config(text="点击'开始新游戏'开始新游戏")
        self.timer_label.config(text="用时: 0.00秒")

    def get_save_data(self):
        """获取游戏保存数据"""
        if self.timer_running:
            return {
                "target": self.target,
                "attempts": self.attempts,
                "max_attempts": self.max_attempts,
                "range": self.range,
                "start_time": self.start_time,
                "difficulty": self.difficulty.get()
            }
        return None

    def load_save_data(self, data):
        """加载游戏保存数据"""
        if data:
            self.target = data["target"]
            self.attempts = data["attempts"]
            self.max_attempts = data["max_attempts"]
            self.range = data["range"]
            self.start_time = data.get("start_time", time.time())
            if self.start_time is None:
                self.start_time = time.time()
            self.difficulty.set(data["difficulty"])
            self.start_game(resume=True)
