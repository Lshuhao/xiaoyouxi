import tkinter as tk
from tkinter import ttk
import random
import time
from games.base_game import BaseGame

class IdiomChainGame(BaseGame):
    """成语接龙游戏"""
    def init_game(self):
        # 游戏信息显示
        self.info_frame = ttk.LabelFrame(self.parent, text="游戏信息")
        self.info_frame.pack(pady=10)

        player_data = self.game_center.game_data["players"][self.player]["idiom_chain"]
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

        self.count_label = ttk.Label(self.info_frame, text="连续接龙: 0")
        self.count_label.pack()

        # 计时器标签
        self.timer_label = ttk.Label(self.info_frame, text="用时: 0.00秒")
        self.timer_label.pack()

        # 开始游戏按钮
        self.start_button = ttk.Button(self.parent, text="开始新游戏",
                                        command=self.start_game)
        self.start_button.pack(pady=10)

        # 提示信息
        self.current_label = ttk.Label(self.parent, text="点击'开始新游戏'开始游戏")
        self.current_label.pack(pady=10)

        self.hint_label = ttk.Label(self.parent, text="")
        self.hint_label.pack(pady=10)

        # 游戏控制框架（初始隐藏）
        self.control_frame = ttk.Frame(self.parent)

        # 初始化游戏变量
        self.current = ""
        self.count = 0
        self.score = 0
        self.used = set()
        self.start_time = None
        self.timer_running = False

    def start_game(self, resume=False):
        """开始新的成语接龙游戏"""
        if not resume:
            self.current = random.choice(self.game_center.idioms)
            self.count = 0
            self.score = 0
            self.used = {self.current}
            self.start_time = time.time()

        self.current_label.config(text=f"当前成语: {self.current}")
        self.count_label.config(text="连续接龙: {self.count}")
        self.hint_label.config(text="请输入一个成语")

        # 显示游戏控制界面
        self.control_frame.pack(pady=10)

        # 清空并创建输入控件
        for widget in self.control_frame.winfo_children():
            widget.destroy()

        self.entry = ttk.Entry(self.control_frame, width=20)
        self.entry.pack(side='left', padx=5)

        ttk.Button(self.control_frame, text="提交",
                  command=self.check_idiom).pack(side='left', padx=5)

        self.entry.focus()

        # 开始计时
        self.timer_running = True
        self.update_timer()

    def update_timer(self):
        """更新成语接龙游戏计时器"""
        if self.timer_running and self.start_time is not None:
            elapsed = time.time() - self.start_time
            self.timer_label.config(text=f"用时: {elapsed:.2f}秒")
            self.game_center.root.after(100, self.update_timer)

    def check_idiom(self):
        """检查输入的成语"""
        input_idiom = self.entry.get().strip()

        if not input_idiom:
            messagebox.showerror("错误", "请输入一个成语")
            return

        if len(input_idiom) != 4:
            messagebox.showerror("错误", "成语必须是四个字")
            return

        if input_idiom in self.used:
            messagebox.showerror("错误", "这个成语已经用过了")
            return

        if input_idiom[0] != self.current[-1]:
            messagebox.showerror("错误", f"成语必须以'{self.current[-1]}'开头")
            return

        if input_idiom not in self.game_center.idioms:
            messagebox.showerror("错误", "这不是一个有效的成语")
            return

        # 更新游戏状态
        self.count += 1
        self.score += 10
        self.current = input_idiom
        self.used.add(input_idiom)

        self.current_label.config(text=f"当前成语: {self.current}")
        self.count_label.config(text="连续接龙: {self.count}")

        player_data = self.game_center.game_data["players"][self.player]["idiom_chain"]
        if self.score > player_data["high_score"]:
            player_data["high_score"] = self.score
            self.score_label.config(text=f"最高分: {self.score}")

        # 检查是否达到10个连续接龙
        if self.count >= 10:
            self.timer_running = False
            elapsed = time.time() - self.start_time

            if player_data.get("best_time") is None or elapsed < player_data["best_time"]:
                player_data["best_time"] = elapsed
                self.best_time_label.config(text=f"最快时间: {elapsed:.2f}秒")

            self.game_center.save_data()
            if os.path.exists(self.game_center.save_file):
                os.remove(self.game_center.save_file)

            messagebox.showinfo("恭喜", f"完成了10个成语接龙！\n得分：{self.score}\n用时：{elapsed:.2f}秒")
            self.end_game()

        self.game_center.save_data()
        self.entry.delete(0, tk.END)
        self.entry.focus()

    def end_game(self):
        """结束成语接龙游戏"""
        # 隐藏游戏控制界面
        self.control_frame.pack_forget()
        self.current_label.config(text="点击'开始新游戏'开始新游戏")
        self.timer_label.config(text="用时: 0.00秒")
        self.hint_label.config(text="")

    def get_save_data(self):
        """获取游戏保存数据"""
        if self.timer_running:
            return {
                "current": self.current,
                "count": self.count,
                "score": self.score,
                "used": list(self.used),
                "start_time": self.start_time
            }
        return None

    def load_save_data(self, data):
        """加载游戏保存数据"""
        if data:
            self.current = data["current"]
            self.count = data["count"]
            self.score = data["score"]
            self.used = set(data["used"])
            self.start_time = data.get("start_time", time.time())
            if self.start_time is None:
                self.start_time = time.time()
            self.start_game(resume=True)
