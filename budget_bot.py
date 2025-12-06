import tkinter as tk
from tkinter import scrolledtext, font
import threading
import keyboard
from PIL import ImageGrab, Image
import numpy as np
import cv2
import easyocr

reader = easyocr.Reader(['ru','en'])

class BudgetBot:
    def __init__(self, root):
        self.root = root
        self.root.title("Budget Bot")
        self.root.configure(bg="#2b2b2b")
        self.root.geometry("800x500")
        self.history = []
        self.daily_total = 0
        self.total = 0

        # ---------- Шрифты ----------
        self.font_main = font.Font(family="Segoe UI", size=12)
        self.font_buttons = font.Font(family="Segoe UI", size=12, weight="bold")
        self.font_counters = font.Font(family="Segoe UI", size=14, weight="bold")

        # ---------- История ----------
        self.text_area = scrolledtext.ScrolledText(root, width=60, height=20, bg="#1e1e1e",
                                                   fg="white", font=self.font_main, bd=0, relief=tk.FLAT)
        self.text_area.grid(row=0, column=0, padx=15, pady=15, rowspan=5)

        # ---------- Ввод ----------
        self.amount_entry = tk.Entry(root, width=25, font=self.font_main, bd=0, relief=tk.FLAT)
        self.amount_entry.insert(0, "Введите сумму")
        self.amount_entry.bind("<FocusIn>", lambda e: self.amount_entry.delete(0, tk.END))
        self.amount_entry.grid(row=0, column=1, padx=15, pady=5)

        self.comment_entry = tk.Entry(root, width=25, font=self.font_main, bd=0, relief=tk.FLAT)
        self.comment_entry.insert(0, "Введите комментарий")
        self.comment_entry.bind("<FocusIn>", lambda e: self.comment_entry.delete(0, tk.END))
        self.comment_entry.grid(row=1, column=1, padx=15, pady=5)

        # ---------- Кнопки ----------
        self.income_button = tk.Button(root, text="Доход $", bg="#28a745", fg="white",
                                       font=self.font_buttons, bd=0, relief=tk.RAISED, command=self.add_income)
        self.income_button.grid(row=2, column=1, padx=15, pady=5, sticky="ew")
        self.income_button.bind("<Enter>", lambda e: self.income_button.configure(bg="#3ec85e"))
        self.income_button.bind("<Leave>", lambda e: self.income_button.configure(bg="#28a745"))

        self.expense_button = tk.Button(root, text="Расход $", bg="#dc3545", fg="white",
                                        font=self.font_buttons, bd=0, relief=tk.RAISED, command=self.add_expense)
        self.expense_button.grid(row=3, column=1, padx=15, pady=5, sticky="ew")
        self.expense_button.bind("<Enter>", lambda e: self.expense_button.configure(bg="#e66778"))
        self.expense_button.bind("<Leave>", lambda e: self.expense_button.configure(bg="#dc3545"))

        # ---------- Счётчики ----------
        self.daily_label = tk.Label(root, text="Сегодня: 0$", fg="#ffffff", bg="#2b2b2b", font=self.font_counters)
        self.daily_label.grid(row=4, column=0, padx=15, pady=5, sticky="w")

        self.total_label = tk.Label(root, text="Всего: 0$", fg="#ffffff", bg="#2b2b2b", font=self.font_counters)
        self.total_label.grid(row=4, column=1, padx=15, pady=5, sticky="w")

        # ---------- F9 OCR ----------
        threading.Thread(target=self.ocr_listener, daemon=True).start()

    # ---------- Доход / Расход ----------
    def add_income(self):
        amount = self.amount_entry.get()
        comment = self.comment_entry.get()
        if amount:
            try:
                amt = float(amount)
                self.daily_total += amt
                self.total += amt
                self.history.append(f"[Доход] {amt}$ — {comment}")
                self.update_text_area()
            except:
                pass
        self.amount_entry.delete(0, tk.END)
        self.comment_entry.delete(0, tk.END)

    def add_expense(self):
        amount = self.amount_entry.get()
        comment = self.comment_entry.get()
        if amount:
            try:
                amt = float(amount)
                self.daily_total -= amt
                self.total -= amt
                self.history.append(f"[Расход] {amt}$ — {comment}")
                self.update_text_area()
            except:
                pass
        self.amount_entry.delete(0, tk.END)
        self.comment_entry.delete(0, tk.END)

    # ---------- Обновление истории ----------
    def update_text_area(self):
        self.text_area.delete(1.0, tk.END)
        for line in self.history:
            if "[Доход]" in line:
                self.text_area.insert(tk.END, line + "\n", "green")
            else:
                self.text_area.insert(tk.END, line + "\n", "red")
        self.text_area.tag_config("green", foreground="#28a745")
        self.text_area.tag_config("red", foreground="#dc3545")
        self.daily_label.config(text=f"Сегодня: {self.daily_total}$")
        self.total_label.config(text=f"Всего: {self.total}$")

    # ---------- OCR F9 ----------
    def ocr_listener(self):
        while True:
            keyboard.wait("F9")
            self.select_area_and_ocr()

    def select_area_and_ocr(self):
        # Скрываем главное окно
        self.root.withdraw()

        sel_root = tk.Tk()
        sel_root.attributes("-fullscreen", True)
        sel_root.attributes("-alpha", 0.3)
        sel_root.configure(bg="black")
        canvas = tk.Canvas(sel_root, cursor="cross", bg="black")
        canvas.pack(fill=tk.BOTH, expand=True)

        selection = {"x1": None, "y1": None, "rect": None, "coords": None}

        def on_click(event):
            selection["x1"] = event.x
            selection["y1"] = event.y
            if selection["rect"]:
                canvas.delete(selection["rect"])
            selection["rect"] = canvas.create_rectangle(selection["x1"], selection["y1"],
                                                         selection["x1"], selection["y1"], outline="red", width=2)

        def on_drag(event):
            canvas.coords(selection["rect"], selection["x1"], selection["y1"], event.x, event.y)

        def on_release(event):
            selection["coords"] = (min(selection["x1"], event.x), min(selection["y1"], event.y),
                                   max(selection["x1"], event.x), max(selection["y1"], event.y))
            sel_root.destroy()

        canvas.bind("<Button-1>", on_click)
        canvas.bind("<B1-Motion>", on_drag)
        canvas.bind("<ButtonRelease-1>", on_release)

        sel_root.mainloop()

        if selection["coords"]:
            x1, y1, x2, y2 = selection["coords"]
            screenshot = ImageGrab.grab(bbox=(x1, y1, x2, y2))

            # Предобработка
            img_gray = screenshot.convert("L")
            img_np = np.array(img_gray)
            img_np = np.clip(1.5 * img_np - 50, 0, 255).astype(np.uint8)
            _, img_bin = cv2.threshold(img_np, 130, 255, cv2.THRESH_BINARY)

            result = reader.readtext(img_bin)
            text = " ".join([t[1] for t in result]).strip()

            self.comment_entry.delete(0, tk.END)
            self.comment_entry.insert(0, text)

        self.root.deiconify()


# ---------- Запуск ----------
root = tk.Tk()
bot = BudgetBot(root)
root.mainloop()
