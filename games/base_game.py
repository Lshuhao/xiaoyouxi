import tkinter as tk
from tkinter import ttk
import time

class BaseGame:
    """游戏基类"""
    def __init__(self, parent, game_center):
        self.parent = parent
        self.game_center = game_center
        self.player = game_center.current_player
        self.init_game()

    def init_game(self):
        """初始化游戏界面，子类需要实现"""
        raise NotImplementedError

    def get_save_data(self):
        """获取游戏保存数据，子类需要实现"""
        return None

    def load_save_data(self, data):
        """加载游戏保存数据，子类需要实现"""
        pass
