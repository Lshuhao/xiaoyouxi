import tkinter as tk
from tkinter import ttk, messagebox
import random
import time
from games.base_game import BaseGame

class BlackjackGame(BaseGame):
    """21点游戏"""
    def init_game(self):
        # 初始化游戏变量
        self.deck = []
        self.player_hand = []
        self.dealer_hand = []
        self.game_active = False
        self.player_score = 0
        self.dealer_score = 0

        # 创建游戏界面
        self.create_game_ui()

        # 初始化牌组
        self.init_deck()

    def create_game_ui(self):
        """创建游戏界面"""
        # 游戏信息框架
        info_frame = ttk.LabelFrame(self.parent, text="游戏信息")
        info_frame.pack(pady=10)

        # 玩家牌显示
        self.player_cards_label = ttk.Label(info_frame, text="你的牌：")
        self.player_cards_label.pack()

        # 庄家牌显示
        self.dealer_cards_label = ttk.Label(info_frame, text="庄家的牌：")
        self.dealer_cards_label.pack()

        # 点数显示
        self.score_label = ttk.Label(info_frame, text="点数：")
        self.score_label.pack()

        # 控制按钮框架
        control_frame = ttk.Frame(self.parent)
        control_frame.pack(pady=10)

        # 发牌按钮
        self.deal_button = ttk.Button(control_frame, text="发牌", command=self.deal_cards)
        self.deal_button.pack(side='left', padx=5)

        # 要牌按钮
        self.hit_button = ttk.Button(control_frame, text="要牌", command=self.hit, state='disabled')
        self.hit_button.pack(side='left', padx=5)

        # 停牌按钮
        self.stand_button = ttk.Button(control_frame, text="停牌", command=self.stand, state='disabled')
        self.stand_button.pack(side='left', padx=5)

        # 提示信息
        self.hint_label = ttk.Label(self.parent, text="点击'发牌'开始游戏")
        self.hint_label.pack(pady=10)

        # 战绩统计框架
        self.stats_frame = ttk.LabelFrame(self.parent, text="战绩统计")
        self.stats_frame.pack(pady=10)

        # 获取玩家数据
        player_data = self.game_center.game_data["players"][self.player]["blackjack"]

        # 显示战绩
        self.wins_label = ttk.Label(self.stats_frame, text=f"胜利: {player_data['wins']}场")
        self.wins_label.pack()

        self.losses_label = ttk.Label(self.stats_frame, text=f"失败: {player_data['losses']}场")
        self.losses_label.pack()

        self.draws_label = ttk.Label(self.stats_frame, text=f"平局: {player_data['draws']}场")
        self.draws_label.pack()

        self.streak_label = ttk.Label(self.stats_frame, text=f"最长连胜: {player_data['best_win_streak']}场")
        self.streak_label.pack()

    def init_deck(self):
        """初始化牌组"""
        suits = ['♠', '♥', '♦', '♣']
        ranks = ['A', '2', '3', '4', '5', '6', '7', '8', '9', '10', 'J', 'Q', 'K']
        self.deck = [(suit, rank) for suit in suits for rank in ranks]
        random.shuffle(self.deck)

    def deal_cards(self):
        """发牌"""
        # 重新初始化牌组
        self.init_deck()

        # 清空手牌
        self.player_hand = []
        self.dealer_hand = []

        # 发两张牌给玩家和庄家
        for _ in range(2):
            self.player_hand.append(self.deck.pop())
            self.dealer_hand.append(self.deck.pop())

        # 更新显示
        self.update_display()

        # 设置游戏状态
        self.game_active = True

        # 更新按钮状态
        self.deal_button.config(state='disabled')
        self.hit_button.config(state='normal')
        self.stand_button.config(state='normal')

        # 更新提示
        self.hint_label.config(text="选择要牌或停牌")

    def hit(self):
        """玩家要牌"""
        if self.game_active:
            # 玩家要一张牌
            self.player_hand.append(self.deck.pop())

            # 更新显示
            self.update_display()

            # 检查是否爆牌
            if self.calculate_score(self.player_hand) > 21:
                self.game_over("爆牌了！你输了！")

    def stand(self):
        """玩家停牌"""
        if self.game_active:
            # 庄家抽牌，直到点数达到17或以上
            while self.calculate_score(self.dealer_hand) < 17:
                self.dealer_hand.append(self.deck.pop())

            # 更新显示
            self.update_display()

            # 判断输赢
            player_score = self.calculate_score(self.player_hand)
            dealer_score = self.calculate_score(self.dealer_hand)

            if dealer_score > 21:
                self.game_over("庄家爆牌！你赢了！")
            elif player_score > dealer_score:
                self.game_over("你赢了！")
            elif dealer_score > player_score:
                self.game_over("你输了！")
            else:
                self.game_over("平局！")

    def calculate_score(self, hand):
        """计算手牌点数"""
        score = 0
        aces = 0

        for _, rank in hand:
            if rank in ['J', 'Q', 'K']:
                score += 10
            elif rank == 'A':
                score += 11
                aces += 1
            else:
                score += int(rank)

        # 处理A的情况
        while score > 21 and aces:
            score -= 10
            aces -= 1

        return score

    def update_display(self):
        """更新显示"""
        # 显示玩家的牌
        player_cards = ' '.join(f"{rank}{suit}" for suit, rank in self.player_hand)
        self.player_cards_label.config(text=f"你的牌：{player_cards}")

        # 显示庄家的牌（游戏进行中只显示第一张）
        if self.game_active:
            dealer_cards = f"{self.dealer_hand[0][1]}{self.dealer_hand[0][0]} ?"
        else:
            dealer_cards = ' '.join(f"{rank}{suit}" for suit, rank in self.dealer_hand)
        self.dealer_cards_label.config(text=f"庄家的牌：{dealer_cards}")

        # 更新点数显示
        if self.game_active:
            self.score_label.config(text=f"你的点数：{self.calculate_score(self.player_hand)}")
        else:
            self.score_label.config(text=f"你的点数：{self.calculate_score(self.player_hand)} 庄家点数：{self.calculate_score(self.dealer_hand)}")

    def game_over(self, message):
        """游戏结束"""
        self.game_active = False
        self.update_display()
        self.hint_label.config(text=message)

        # 更新玩家数据
        player_data = self.game_center.game_data["players"][self.player]["blackjack"]

        if "赢" in message:
            player_data["wins"] += 1
        elif "输" in message:
            player_data["losses"] += 1
        else:
            player_data["draws"] += 1

        # 更新显示
        self.update_stats()

        # 保存数据
        self.game_center.save_data()

        # 重置按钮状态
        self.deal_button.config(state='normal')
        self.hit_button.config(state='disabled')
        self.stand_button.config(state='disabled')

    def update_stats(self):
        """更新战绩显示"""
        player_data = self.game_center.game_data["players"][self.player]["blackjack"]
        self.wins_label.config(text=f"胜利: {player_data['wins']}场")
        self.losses_label.config(text=f"失败: {player_data['losses']}场")
        self.draws_label.config(text=f"平局: {player_data['draws']}场")
        self.streak_label.config(text=f"最长连胜: {player_data['best_win_streak']}场")

    def get_save_data(self):
        """获取游戏保存数据"""
        if self.game_active:
            return {
                "player_hand": self.player_hand,
                "dealer_hand": self.dealer_hand,
                "deck": self.deck,
                "game_active": self.game_active
            }
        return None

    def load_save_data(self, data):
        """加载游戏保存数据"""
        if data:
            self.player_hand = data["player_hand"]
            self.dealer_hand = data["dealer_hand"]
            self.deck = data["deck"]
            self.game_active = data["game_active"]

            # 更新显示
            self.update_display()

            # 如果游戏进行中，更新按钮状态
            if self.game_active:
                self.deal_button.config(state='disabled')
                self.hit_button.config(state='normal')
                self.stand_button.config(state='normal')
                self.hint_label.config(text="选择要牌或停牌")
