import tkinter as tk
from tkinter import ttk, messagebox
import random
from games.base_game import BaseGame

class RockPaperScissorsGame(BaseGame):
    """石头剪刀布游戏"""
    def init_game(self):
        # 创建游戏界面
        button_frame = ttk.Frame(self.parent)
        button_frame.pack(pady=20)

        ttk.Button(button_frame, text="石头",
                  command=lambda: self.play("石头")).pack(side='left', padx=5)
        ttk.Button(button_frame, text="剪刀",
                  command=lambda: self.play("剪刀")).pack(side='left', padx=5)
        ttk.Button(button_frame, text="布",
                  command=lambda: self.play("布")).pack(side='left', padx=5)

        # 结果显示
        self.result_label = ttk.Label(self.parent, text="选择你的出招")
        self.result_label.pack(pady=10)

        # 战绩统计框架
        self.stats_frame = ttk.LabelFrame(self.parent, text="战绩统计")
        self.stats_frame.pack(pady=10)

        # 获取玩家数据
        player_data = self.game_center.game_data["players"][self.player]["rock_paper_scissors"]

        # 显示战绩
        self.wins_label = ttk.Label(self.stats_frame,
                                   text=f"胜利: {player_data['wins']}场")
        self.wins_label.pack()

        self.losses_label = ttk.Label(self.stats_frame,
                                     text=f"失败: {player_data['losses']}场")
        self.losses_label.pack()

        self.draws_label = ttk.Label(self.stats_frame,
                                    text=f"平局: {player_data['draws']}场")
        self.draws_label.pack()

    def play(self, player_choice):
        """处理游戏逻辑"""
        choices = ["石头", "剪刀", "布"]
        computer_choice = random.choice(choices)

        # 判断输赢
        if player_choice == computer_choice:
            result = "平局"
            self.game_center.game_data["players"][self.player]["rock_paper_scissors"]["draws"] += 1
        elif (player_choice == "石头" and computer_choice == "剪刀") or \
             (player_choice == "剪刀" and computer_choice == "布") or \
             (player_choice == "布" and computer_choice == "石头"):
            result = "你赢了"
            self.game_center.game_data["players"][self.player]["rock_paper_scissors"]["wins"] += 1
        else:
            result = "你输了"
            self.game_center.game_data["players"][self.player]["rock_paper_scissors"]["losses"] += 1

        # 更新显示
        self.result_label.config(text=f"你出{player_choice}，电脑出{computer_choice}，{result}")
        self.update_stats()

        # 保存数据
        self.game_center.save_data()

    def update_stats(self):
        """更新战绩显示"""
        player_data = self.game_center.game_data["players"][self.player]["rock_paper_scissors"]
        self.wins_label.config(text=f"胜利: {player_data['wins']}场")
        self.losses_label.config(text=f"失败: {player_data['losses']}场")
        self.draws_label.config(text=f"平局: {player_data['draws']}场")

    def get_save_data(self):
        """石头剪刀布游戏不需要保存状态"""
        return None

    def load_save_data(self, data):
        """石头剪刀布游戏不需要加载状态"""
        pass
