import tkinter as tk

class ToolTip:
    def __init__(self, widget, text, delay=500, wraplength=250):
        self.widget = widget
        self.text = text
        self.delay = delay
        self.wraplength = wraplength
        self.tip_label = None
        self.schedule_id = None

        self.widget.bind("<Enter>", self.on_enter)
        self.widget.bind("<Leave>", self.on_leave)
        self.widget.bind("<ButtonPress>", self.on_leave)

    def on_enter(self, event=None):
        self.cancel_timer()
        self.schedule_id = self.widget.after(self.delay, self.show_tip)

    def cancel_timer(self):
        if self.schedule_id:
            self.widget.after_cancel(self.schedule_id)
            self.schedule_id = None

    def on_leave(self, event=None):
        self.cancel_timer()
        if self.tip_label:
            self.tip_label.destroy()
            self.tip_label = None

    def show_tip(self):
        if self.tip_label or not self.text:
            return

        root = self.widget.winfo_toplevel()

        # Widget's absolute position on screen minus root window's position on screen
        x = self.widget.winfo_rootx() - root.winfo_rootx() + 20
        y = self.widget.winfo_rooty() - root.winfo_rooty() + self.widget.winfo_height() + 5

        self.tip_label = tk.Label(
            root,
            text=self.text,
            padx=6,
            pady=4,
            relief="solid",
            borderwidth=1,
            bg="#ffffe0",
            fg="#000000",
            justify="left",
            wraplength=self.wraplength
        )
        self.tip_label.place(x=x, y=y)
        self.tip_label.lift()
    