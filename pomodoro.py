import tkinter as tk
from tkinter import ttk
import winsound
import threading
import math

WORK_MIN = 25
SHORT_BREAK_MIN = 5
LONG_BREAK_MIN = 15
POMODOROS_BEFORE_LONG = 4


class PomodoroTimer:
    def __init__(self, root):
        self.root = root
        self.root.title("Pomodoro Timer")
        self.root.geometry("360x460")
        self.root.resizable(False, False)
        self.root.configure(bg="#1e1e2e")

        # 窗口置顶
        self.always_on_top = tk.BooleanVar(value=True)
        self.root.attributes("-topmost", True)

        # 状态变量
        self.remaining_seconds = WORK_MIN * 60
        self.is_running = False
        self.is_working = True
        self.pomodoro_count = 0
        self.after_id = None

        self._build_ui()
        self._update_display()

    def _build_ui(self):
        # 标题
        title = tk.Label(
            self.root,
            text="Pomodoro",
            font=("Segoe UI", 18, "bold"),
            bg="#1e1e2e",
            fg="#cdd6f4",
        )
        title.pack(pady=(24, 8))

        # 状态标签
        self.status_label = tk.Label(
            self.root,
            text="Focus",
            font=("Segoe UI", 12),
            bg="#1e1e2e",
            fg="#a6e3a1",
        )
        self.status_label.pack()

        # 圆形进度 + 时间
        self.canvas_size = 240
        self.canvas = tk.Canvas(
            self.root,
            width=self.canvas_size,
            height=self.canvas_size,
            bg="#1e1e2e",
            highlightthickness=0,
        )
        self.canvas.pack(pady=(12, 8))

        # 绘制背景圆环
        self._draw_bg_ring()
        # 进度弧
        self.progress_arc = self.canvas.create_arc(
            12, 12, self.canvas_size - 12, self.canvas_size - 12,
            start=90, extent=359.999, fill="",
            outline="#a6e3a1", width=10,
            style="arc",
        )
        # 时间文字
        self.time_text = self.canvas.create_text(
            self.canvas_size // 2, self.canvas_size // 2,
            text="25:00",
            font=("Segoe UI", 36, "bold"),
            fill="#cdd6f4",
        )

        # 按钮框架
        btn_frame = tk.Frame(self.root, bg="#1e1e2e")
        btn_frame.pack(pady=(8, 4))

        btn_style = {
            "font": ("Segoe UI", 11),
            "width": 8,
            "relief": "flat",
            "borderwidth": 0,
        }

        self.start_btn = tk.Button(
            btn_frame, text="Start", command=self.toggle_timer,
            bg="#a6e3a1", fg="#1e1e2e", activebackground="#94d89a",
            activeforeground="#1e1e2e", cursor="hand2", **btn_style,
        )
        self.start_btn.pack(side="left", padx=4)

        self.reset_btn = tk.Button(
            btn_frame, text="Reset", command=self.reset_timer,
            bg="#45475a", fg="#cdd6f4", activebackground="#585b70",
            activeforeground="#cdd6f4", cursor="hand2", **btn_style,
        )
        self.reset_btn.pack(side="left", padx=4)

        # 跳过按钮
        self.skip_btn = tk.Button(
            btn_frame, text="Skip", command=self.skip,
            bg="#45475a", fg="#cdd6f4", activebackground="#585b70",
            activeforeground="#cdd6f4", cursor="hand2", **btn_style,
        )
        self.skip_btn.pack(side="left", padx=4)

        # 底部信息
        info_frame = tk.Frame(self.root, bg="#1e1e2e")
        info_frame.pack(pady=(8, 12))

        self.session_label = tk.Label(
            info_frame,
            text="Session: 0",
            font=("Segoe UI", 10),
            bg="#1e1e2e",
            fg="#6c7086",
        )
        self.session_label.pack(side="left", padx=12)

        self.cycle_label = tk.Label(
            info_frame,
            text="1/4",
            font=("Segoe UI", 10),
            bg="#1e1e2e",
            fg="#6c7086",
        )
        self.cycle_label.pack(side="left", padx=12)

        # 置顶复选框
        top_cb = tk.Checkbutton(
            info_frame, text="Pin", variable=self.always_on_top,
            command=self._toggle_top, bg="#1e1e2e", fg="#6c7086",
            selectcolor="#313244", activebackground="#1e1e2e",
            activeforeground="#cdd6f4",
        )
        top_cb.pack(side="left", padx=12)

    def _draw_bg_ring(self):
        self.canvas.create_arc(
            12, 12, self.canvas_size - 12, self.canvas_size - 12,
            start=90, extent=359.999, fill="",
            outline="#313244", width=10,
            style="arc",
        )

    def _toggle_top(self):
        self.root.attributes("-topmost", self.always_on_top.get())

    def toggle_timer(self):
        if self.is_running:
            self.pause()
        else:
            self.start()

    def start(self):
        self.is_running = True
        self.start_btn.config(text="Pause", bg="#f38ba8", activebackground="#eba0ac")
        self._tick()

    def pause(self):
        self.is_running = False
        self.start_btn.config(text="Start", bg="#a6e3a1", activebackground="#94d89a")
        if self.after_id:
            self.root.after_cancel(self.after_id)
            self.after_id = None

    def reset_timer(self):
        self.pause()
        self.is_working = True
        self.pomodoro_count = 0
        self.remaining_seconds = WORK_MIN * 60
        self.status_label.config(text="Focus", fg="#a6e3a1")
        self.canvas.itemconfig(self.progress_arc, outline="#a6e3a1")
        self.session_label.config(text="Session: 0")
        self.cycle_label.config(text="1/4")
        self._update_display()

    def skip(self):
        self.pause()
        self.remaining_seconds = 0
        self._finish_cycle()

    def _tick(self):
        if not self.is_running:
            return

        if self.remaining_seconds > 0:
            self.remaining_seconds -= 1
            self._update_display()
            self.after_id = self.root.after(1000, self._tick)
        else:
            self._finish_cycle()

    def _finish_cycle(self):
        self.is_running = False
        self.start_btn.config(text="Start", bg="#a6e3a1", activebackground="#94d89a")

        duration = WORK_MIN * 60 if self.is_working else (
            SHORT_BREAK_MIN * 60 if self.pomodoro_count % POMODOROS_BEFORE_LONG != 0
            else LONG_BREAK_MIN * 60
        )
        completed = self.remaining_seconds == 0

        if self.is_working:
            self.pomodoro_count += 1
            self.session_label.config(text=f"Session: {self.pomodoro_count}")

            if completed:
                self._play_sound()

            if self.pomodoro_count % POMODOROS_BEFORE_LONG == 0:
                self.is_working = False
                self.remaining_seconds = LONG_BREAK_MIN * 60
                self.status_label.config(text="Long Break", fg="#fab387")
                self.canvas.itemconfig(self.progress_arc, outline="#fab387")
            else:
                self.is_working = False
                self.remaining_seconds = SHORT_BREAK_MIN * 60
                self.status_label.config(text="Break", fg="#89b4fa")
                self.canvas.itemconfig(self.progress_arc, outline="#89b4fa")
        else:
            self.is_working = True
            self.remaining_seconds = WORK_MIN * 60
            self.status_label.config(text="Focus", fg="#a6e3a1")
            self.canvas.itemconfig(self.progress_arc, outline="#a6e3a1")
            if completed:
                self._play_sound()

        cycle_in_block = (self.pomodoro_count % POMODOROS_BEFORE_LONG) + 1
        if not self.is_working and self.pomodoro_count % POMODOROS_BEFORE_LONG == 0:
            cycle_in_block = POMODOROS_BEFORE_LONG
        self.cycle_label.config(
            text=f"{cycle_in_block}/{POMODOROS_BEFORE_LONG}"
        )
        self._update_display()

    def _update_display(self):
        m, s = divmod(self.remaining_seconds, 60)
        self.canvas.itemconfig(self.time_text, text=f"{m:02d}:{s:02d}")

        if self.is_working:
            total = WORK_MIN * 60
        elif self.pomodoro_count % POMODOROS_BEFORE_LONG == 0:
            total = LONG_BREAK_MIN * 60
        else:
            total = SHORT_BREAK_MIN * 60

        # 更新弧度: 满圈360°, 逆时针(counter-clockwise)
        fraction = self.remaining_seconds / total if total > 0 else 0

        # tkinter arc: extent 从 start 逆时针; 用 90-top 方向
        extent = -fraction * 359.999
        self.canvas.itemconfig(self.progress_arc, start=90, extent=extent)

    def _play_sound(self):
        threading.Thread(target=self._beep, daemon=True).start()

    def _beep(self):
        for _ in range(3):
            winsound.Beep(880, 180)
            winsound.Beep(660, 180)
            winsound.Beep(440, 140)

    def on_close(self):
        self.pause()
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = PomodoroTimer(root)
    root.protocol("WM_DELETE_WINDOW", app.on_close)
    root.mainloop()
