import tkinter as tk
from tkinter import ttk, messagebox
import random
import time
import os
from games.base_game import BaseGame

class MemoryCardGame(BaseGame):
    """记忆翻牌游戏"""
    def init_game(self):
        # 初始化游戏变量
        self.cards = []
        self.flipped = []
        self.matches = 0
        self.attempts = 0
        self.start_time = None
        self.timer_running = False
        self.checking_match = False
        self.matched_pairs = []  # 添加已匹配的卡片对

        # 创建游戏信息框架
        self.info_frame = ttk.LabelFrame(self.parent, text="游戏信息")
        self.info_frame.pack(pady=10)

        player_data = self.game_center.game_data["players"][self.player]["memory_card"]
        self.best_time_label = ttk.Label(self.info_frame,
                                       text=f"最快时间: {player_data['best_time']:.2f}秒" if player_data.get("best_time") else "最快时间: 未记录")
        self.best_time_label.pack()

        self.games_label = ttk.Label(self.info_frame, text=f"游戏次数: {player_data['total_games']}")
        self.games_label.pack()

        self.timer_label = ttk.Label(self.info_frame, text="用时: 0.00秒")
        self.timer_label.pack()

        self.start_button = ttk.Button(self.parent, text="开始新游戏", command=self.start_game)
        self.start_button.pack(pady=10)

        self.card_frame = ttk.Frame(self.parent)
        self.card_frame.pack(pady=10)

    def start_game(self):
        """开始新游戏"""
        self.cards = ['♠', '♥', '♦', '♣'] * 4
        random.shuffle(self.cards)
        self.flipped = [False] * 16
        self.matches = 0
        self.attempts = 0
        self.matched_pairs = []  # 重置已匹配的卡片对
        self.start_time = time.time()
        self.timer_running = True
        self.checking_match = False

        self.create_card_grid()
        self.update_timer()

    def create_card_grid(self):
        """创建卡片网格"""
        for widget in self.card_frame.winfo_children():
            widget.destroy()

        self.card_buttons = []  # 保存按钮引用
        for i in range(16):
            btn = ttk.Button(self.card_frame, text='?', width=5,
                           command=lambda idx=i: self.flip_card(idx))
            btn.grid(row=i//4, column=i%4, padx=2, pady=2)
            self.card_buttons.append(btn)

    def flip_card(self, index):
        """翻牌逻辑"""
        # 如果正在检查匹配、卡片已翻开或已匹配，返回
        if self.checking_match or self.flipped[index] or index in self.matched_pairs:
            return

        # 翻开卡片
        self.flipped[index] = True
        self.update_card_display()

        # 检查是否翻开了两张牌
        flipped_indices = [i for i, f in enumerate(self.flipped) if f and i not in self.matched_pairs]
        if len(flipped_indices) == 2:
            self.checking_match = True
            self.attempts += 1
            self.game_center.root.after(1000, lambda: self.check_match(flipped_indices))

    def check_match(self, flipped_indices):
        """检查两张翻开的牌是否匹配"""
        if len(flipped_indices) == 2:
            if self.cards[flipped_indices[0]] == self.cards[flipped_indices[1]]:
                # 匹配成功
                self.matches += 1
                self.matched_pairs.extend(flipped_indices)
                # 禁用已匹配的按钮
                for idx in flipped_indices:
                    self.card_buttons[idx].config(state='disabled')

                if self.matches == 8:
                    self.end_game()
            else:
                # 不匹配，翻回卡片
                for i in flipped_indices:
                    self.flipped[i] = False

        # 更新显示
        self.update_card_display()
        # 重置检查标志
        self.checking_match = False

    def update_card_display(self):
        """更新卡片显示"""
        for i, btn in enumerate(self.card_buttons):
            if i in self.matched_pairs:
                # 已匹配的卡片保持显示
                btn.config(text=self.cards[i], state='disabled')
            elif self.flipped[i]:
                # 当前翻开的卡片
                btn.config(text=self.cards[i])
            else:
                # 未翻开的卡片
                btn.config(text='?', state='normal')

    def update_timer(self):
        """更新计时器"""
        if self.timer_running and self.start_time is not None:
            elapsed = time.time() - self.start_time
            self.timer_label.config(text=f"用时: {elapsed:.2f}秒")
            self.game_center.root.after(100, self.update_timer)

    def end_game(self):
        """游戏结束"""
        self.timer_running = False
        elapsed = time.time() - self.start_time

        player_data = self.game_center.game_data["players"][self.player]["memory_card"]
        player_data["total_games"] += 1

        if player_data.get("best_time") is None or elapsed < player_data["best_time"]:
            player_data["best_time"] = elapsed
            self.best_time_label.config(text=f"最快时间: {elapsed:.2f}秒")

        self.games_label.config(text=f"游戏次数: {player_data['total_games']}")
        self.game_center.save_data()

        messagebox.showinfo("恭喜", f"完成游戏！\n用时：{elapsed:.2f}秒\n尝试次数：{self.attempts}")

    def get_save_data(self):
        """获取游戏保存数据"""
        if self.timer_running:
            return {
                "cards": self.cards,
                "flipped": self.flipped,
                "matches": self.matches,
                "attempts": self.attempts,
                "start_time": self.start_time,
                "matched_pairs": self.matched_pairs
            }
        return None

    def load_save_data(self, data):
        """加载游戏保存数据"""
        if data:
            self.cards = data["cards"]
            self.flipped = data["flipped"]
            self.matches = data["matches"]
            self.attempts = data["attempts"]
            self.matched_pairs = data.get("matched_pairs", [])
            self.start_time = data.get("start_time", time.time())
            if self.start_time is None:
                self.start_time = time.time()
            self.timer_running = True
            self.create_card_grid()
            self.update_timer()
