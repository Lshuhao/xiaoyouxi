import tkinter as tk
from tkinter import ttk, messagebox
import json
import os
from datetime import datetime
import sys

# 添加项目根目录到系统路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 导入所有游戏
from games.base_game import BaseGame
from games.guess_number import GuessNumberGame
from games.idiom_chain import IdiomChainGame
from games.rock_paper_scissors import RockPaperScissorsGame
from games.memory_card import MemoryCardGame
from games.blackjack import BlackjackGame

class GameCenter:
    def __init__(self, root):
        self.root = root
        self.root.title("游戏中心")
        self.root.geometry("800x600")

        # 初始化数据存储
        self.data_dir = "data"
        self.saves_dir = "saves"
        self.data_file = os.path.join(self.data_dir, "game_data.json")
        self.idioms_file = os.path.join(self.data_dir, "idioms.json")
        self.save_file = os.path.join(self.saves_dir, "game_save.json")
        self.current_player = ""

        # 确保目录存在
        os.makedirs(self.data_dir, exist_ok=True)
        os.makedirs(self.saves_dir, exist_ok=True)

        # 游戏注册表
        self.games = {
            "猜数字": GuessNumberGame,
            "成语接龙": IdiomChainGame,
            "石头剪刀布": RockPaperScissorsGame,
            "记忆翻牌": MemoryCardGame,
            "21点": BlackjackGame,
        }

        # 初始化游戏实例字典
        self.game_instances = {}

        # 创建登录界面
        self.create_login_interface()

        # 绑定窗口关闭事件
        self.root.protocol("WM_DELETE_WINDOW", self.on_closing)

    def create_login_interface(self):
        """创建登录界面"""
        if hasattr(self, 'login_frame'):
            self.login_frame.destroy()

        self.login_frame = ttk.Frame(self.root)
        self.login_frame.pack(expand=True)

        ttk.Label(self.login_frame, text="欢迎来到游戏中心", font=('Arial', 16)).pack(pady=20)

        button_frame = ttk.Frame(self.login_frame)
        button_frame.pack(pady=20)

        ttk.Button(button_frame, text="开始新游戏",
                  command=self.show_new_game_dialog).pack(pady=10)
        ttk.Button(button_frame, text="登录",
                  command=self.show_login_dialog).pack(pady=10)

    def show_new_game_dialog(self):
        """显示新游戏对话框"""
        dialog = tk.Toplevel(self.root)
        dialog.title("开始新游戏")
        dialog.geometry("300x150")

        dialog.transient(self.root)
        dialog.grab_set()

        ttk.Label(dialog, text="请输入你的名字（不超过8个字符）：").pack(pady=10)

        name_frame = ttk.Frame(dialog)
        name_frame.pack(pady=10)

        name_entry = ttk.Entry(name_frame, width=20)
        name_entry.pack(side='left', padx=5)
        name_entry.focus()

        def confirm():
            name = name_entry.get().strip()
            if not name:
                messagebox.showerror("错误", "请输入名字")
                return

            if len(name) > 8:
                messagebox.showerror("错误", "名字不能超过8个字符")
                return

            if os.path.exists(self.save_file):
                with open(self.save_file, 'r', encoding='utf-8') as f:
                    save_data = json.load(f)
                    if save_data.get("player") == name:
                        if not messagebox.askyesno("提示", "该玩家已有存档，是否覆盖？"):
                            return

            self.current_player = name
            dialog.destroy()
            self.login_frame.destroy()
            self.init_data()
            self.create_main_interface()

        ttk.Button(name_frame, text="确定", command=confirm).pack(side='left', padx=5)
        name_entry.bind('<Return>', lambda e: confirm())

    def show_login_dialog(self):
        """显示登录对话框"""
        dialog = tk.Toplevel(self.root)
        dialog.title("登录")
        dialog.geometry("300x150")

        dialog.transient(self.root)
        dialog.grab_set()

        ttk.Label(dialog, text="请输入你的名字：").pack(pady=10)

        name_frame = ttk.Frame(dialog)
        name_frame.pack(pady=10)

        name_entry = ttk.Entry(name_frame, width=20)
        name_entry.pack(side='left', padx=5)
        name_entry.focus()

        def confirm():
            name = name_entry.get().strip()
            if not name:
                messagebox.showerror("错误", "请输入名字")
                return

            if not os.path.exists(self.save_file):
                messagebox.showerror("错误", "没有找到存档")
                return

            with open(self.save_file, 'r', encoding='utf-8') as f:
                save_data = json.load(f)
                if save_data.get("player") != name:
                    messagebox.showerror("错误", "没有找到该玩家的存档")
                    return

            self.current_player = name
            dialog.destroy()
            self.login_frame.destroy()
            self.init_data()
            self.load_game(save_data)
            self.create_main_interface()

        ttk.Button(name_frame, text="确定", command=confirm).pack(side='left', padx=5)
        name_entry.bind('<Return>', lambda e: confirm())

    def init_data(self):
        """初始化或加载游戏数据"""
        if not os.path.exists(self.data_file):
            self.game_data = {
                "players": {},
                "guess_number": {},
                "idiom_chain": {},
                "rock_paper_scissors": {},
                "memory_card": {},
                "blackjack": {}
            }
            self.save_data()
        else:
            with open(self.data_file, 'r', encoding='utf-8') as f:
                self.game_data = json.load(f)

        if self.current_player not in self.game_data["players"]:
            self.game_data["players"][self.current_player] = {
                "guess_number": {
                    "high_score": 0,
                    "total_games": 0,
                    "best_time": None
                },
                "idiom_chain": {
                    "high_score": 0,
                    "total_games": 0,
                    "best_time": None
                },
                "rock_paper_scissors": {
                    "wins": 0,
                    "losses": 0,
                    "draws": 0
                },
                "memory_card": {
                    "best_time": None,
                    "total_games": 0
                },
                "blackjack": {
                    "wins": 0,
                    "losses": 0,
                    "draws": 0,
                    "best_win_streak": 0
                }
            }
            self.save_data()

        self.load_idioms()

    def load_idioms(self):
        """加载成语库"""
        if not os.path.exists(self.idioms_file):
            default_idioms = {
                "idioms": [
                    "一心一意", "意气风发", "发扬光大", "大公无私", "私心杂念",
                    "念念不忘", "忘恩负义", "义不容辞", "辞不达意", "意气相投",
                    "投机取巧", "巧夺天工", "工力悉敌", "敌众我寡", "寡不敌众"
                ]
            }
            with open(self.idioms_file, 'w', encoding='utf-8') as f:
                json.dump(default_idioms, f, ensure_ascii=False, indent=4)

        with open(self.idioms_file, 'r', encoding='utf-8') as f:
            self.idioms_data = json.load(f)
            self.idioms = self.idioms_data["idioms"]

    def create_main_interface(self):
        """创建主界面"""
        info_frame = ttk.Frame(self.root)
        info_frame.pack(fill='x', padx=10, pady=5)

        self.player_label = ttk.Label(info_frame, text=f"玩家: {self.current_player}", font=('Arial', 12))
        self.player_label.pack(side='left', padx=5)

        ttk.Button(info_frame, text="排行榜", command=self.show_leaderboard).pack(side='right', padx=5)
        ttk.Button(info_frame, text="保存进度", command=self.save_game).pack(side='right', padx=5)
        ttk.Button(info_frame, text="退出登录", command=self.logout).pack(side='right', padx=5)

        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill='both', expand=True, padx=10, pady=10)

        self.game_frames = {}

        for game_name, game_class in self.games.items():
            frame = ttk.Frame(self.notebook)
            self.notebook.add(frame, text=game_name)
            self.game_frames[game_name] = frame
            self.game_instances[game_name] = game_class(frame, self)

    def save_game(self):
        """保存游戏进度"""
        save_data = {
            "player": self.current_player,
            "timestamp": datetime.now().isoformat(),
            "games": {}
        }

        for game_name, game_instance in self.game_instances.items():
            save_data["games"][game_name] = game_instance.get_save_data()

        with open(self.save_file, 'w', encoding='utf-8') as f:
            json.dump(save_data, f, ensure_ascii=False, indent=4)
        messagebox.showinfo("保存成功", "游戏进度已保存")

    def load_game(self, save_data):
        """加载游戏进度"""
        for game_name, game_data in save_data.get("games", {}).items():
            if game_name in self.game_instances:
                self.game_instances[game_name].load_save_data(game_data)

    def logout(self):
        """退出登录"""
        if hasattr(self, 'gn_timer_running') and self.gn_timer_running or \
           hasattr(self, 'ic_timer_running') and self.ic_timer_running:
            if messagebox.askyesno("保存进度", "是否保存当前游戏进度？"):
                self.save_game()

        self.notebook.pack_forget()

        for widget in self.root.winfo_children():
            if isinstance(widget, ttk.Frame) and widget != self.login_frame:
                widget.pack_forget()

        self.create_login_interface()
        self.current_player = ""
        self.cleanup_game_state()

    def cleanup_game_state(self):
        """清理游戏状态"""
        if hasattr(self, 'gn_timer_running'):
            self.gn_timer_running = False
        if hasattr(self, 'gn_control_frame'):
            self.gn_control_frame.pack_forget()

        if hasattr(self, 'ic_timer_running'):
            self.ic_timer_running = False
        if hasattr(self, 'ic_control_frame'):
            self.ic_control_frame.pack_forget()

        if os.path.exists(self.save_file):
            os.remove(self.save_file)

    def on_closing(self):
        """处理窗口关闭事件"""
        if hasattr(self, 'gn_timer_running') and self.gn_timer_running or \
           hasattr(self, 'ic_timer_running') and self.ic_timer_running:
            if messagebox.askyesno("保存进度", "是否保存当前游戏进度？"):
                self.save_game()
        self.root.destroy()

    def save_data(self):
        """保存游戏数据"""
        with open(self.data_file, 'w', encoding='utf-8') as f:
            json.dump(self.game_data, f, ensure_ascii=False, indent=4)

    def show_leaderboard(self):
        """显示排行榜"""
        leaderboard_window = tk.Toplevel(self.root)
        leaderboard_window.title("排行榜")
        leaderboard_window.geometry("500x500")

        notebook = ttk.Notebook(leaderboard_window)
        notebook.pack(fill='both', expand=True, padx=10, pady=10)

        for game_name in self.games.keys():
            frame = ttk.Frame(notebook)
            notebook.add(frame, text=game_name)

            tree = ttk.Treeview(frame, columns=('rank', 'name', 'score'), show='headings')
            tree.heading('rank', text='排名')
            tree.heading('name', text='玩家')
            tree.heading('score', text='统计')
            tree.pack(fill='both', expand=True)

            self.update_leaderboard(tree, game_name)

    def update_leaderboard(self, tree, game_name):
        """更新排行榜数据"""
        scores = []
        for player, data in self.game_data["players"].items():
            if game_name in data:
                game_data = data[game_name]
                if game_name == "guess_number" or game_name == "idiom_chain":
                    score = game_data["high_score"]
                    if score > 0:
                        scores.append((player, f"最高分: {score}"))
                elif game_name == "rock_paper_scissors" or game_name == "blackjack":
                    wins = game_data.get("wins", 0)
                    if wins > 0:
                        scores.append((player, f"胜利: {wins}场"))
                elif game_name == "memory_card":
                    best_time = game_data.get("best_time")
                    if best_time:
                        scores.append((player, f"最快时间: {best_time:.2f}秒"))

        scores.sort(key=lambda x: x[1], reverse=True)

        for item in tree.get_children():
            tree.delete(item)

        for rank, (player, score) in enumerate(scores, 1):
            tree.insert('', 'end', values=(rank, player, score))

if __name__ == "__main__":
    root = tk.Tk()
    app = GameCenter(root)
    root.mainloop()
