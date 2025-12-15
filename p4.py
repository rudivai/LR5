# Практична робота №5
# Тема: Розробка графічного інтерфейсу для розрахункових завдань і побудови графіків
# Мова: Python
# Бібліотеки: tkinter, matplotlib

import tkinter as tk
from tkinter import messagebox, filedialog
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure


class ControlObjectGUI(tk.Frame):
    """
    Клас реалізує графічний інтерфейс користувача та логіку розрахунку
    розрахункової задачі та побудови графіка
    """

    def __init__(self, parent):
        super().__init__(parent)
        self.parent = parent
        self.pack(fill=tk.BOTH, expand=True)

        # Налаштування сітки
        for i in range(10):
            self.grid_rowconfigure(i, weight=1)
            self.grid_columnconfigure(i, weight=1)

        # ---------------- ЗАДАЧА 2 (ГРАФІК) ----------------
        self.T = tk.DoubleVar(value=0.7)
        self.K = tk.DoubleVar(value=2.5)
        self.xi = tk.DoubleVar(value=2.2)
        self.U = tk.DoubleVar(value=1.0)
        self.N = tk.IntVar(value=200)

        tk.Label(self, text="T").grid(row=0, column=0, sticky=tk.NSEW)
        tk.Entry(self, textvariable=self.T).grid(row=0, column=1, sticky=tk.NSEW)

        tk.Label(self, text="K").grid(row=0, column=2, sticky=tk.NSEW)
        tk.Entry(self, textvariable=self.K).grid(row=0, column=3, sticky=tk.NSEW)

        tk.Label(self, text="ξ").grid(row=1, column=0, sticky=tk.NSEW)
        tk.Entry(self, textvariable=self.xi).grid(row=1, column=1, sticky=tk.NSEW)

        tk.Label(self, text="U, В").grid(row=1, column=2, sticky=tk.NSEW)
        tk.Entry(self, textvariable=self.U).grid(row=1, column=3, sticky=tk.NSEW)

        tk.Label(self, text="Кількість точок N").grid(row=2, column=0, sticky=tk.NSEW)
        tk.Entry(self, textvariable=self.N).grid(row=2, column=1, sticky=tk.NSEW)

        tk.Button(self, text="Створити файл", command=self.create_file)\
            .grid(row=3, column=0, sticky=tk.NSEW)
        tk.Button(self, text="Відкрити файл", command=self.open_file)\
            .grid(row=3, column=1, sticky=tk.NSEW)
        tk.Button(self, text="Побудувати графік", command=self.show_plot)\
            .grid(row=3, column=2, sticky=tk.NSEW)

        self.data = []
        self.canvas = None

        # ---------------- ЗАДАЧА 1 (ПАЛІНДРОМИ) ----------------
        tk.Label(self, text="10 цілих додатних чисел (через пробіл):")\
            .grid(row=5, column=0, columnspan=4, sticky=tk.NSEW)

        self.pal_entry = tk.Entry(self)
        self.pal_entry.grid(row=6, column=0, columnspan=3, sticky=tk.NSEW)

        tk.Button(self, text="Порахувати паліндроми",
                  command=self.count_palindromes)\
            .grid(row=6, column=3, sticky=tk.NSEW)

        self.pal_result = tk.StringVar()
        tk.Label(self, textvariable=self.pal_result)\
            .grid(row=7, column=0, columnspan=4, sticky=tk.NSEW)

    # ---------- ЗАДАЧА 1 ----------
    def IsPalindrome(self, K):
        """
        Повертає True, якщо число є паліндромом
        """
        s = str(K)
        return s == s[::-1]

    def count_palindromes(self):
        """
        Підрахунок кількості паліндромів у наборі з 10 чисел
        """
        try:
            numbers = list(map(int, self.pal_entry.get().split()))
            if len(numbers) != 10:
                raise ValueError("Потрібно ввести рівно 10 чисел")

            count = 0
            for n in numbers:
                if n > 0 and self.IsPalindrome(n):
                    count += 1

            self.pal_result.set(f"Кількість паліндромів: {count}")

        except Exception as e:
            messagebox.showerror("Помилка", str(e))

    # ---------- ЗАДАЧА 2 ----------
    def calculate_y(self):
        T = self.T.get()
        K = self.K.get()
        xi = self.xi.get()
        U = self.U.get()
        N = self.N.get()

        if N < 20:
            raise ValueError("N повинно бути ≥ 20")

        T0 = 2 * T / N
        y = [0.0, 0.0]
        result = []

        for k in range(2, N):
            yk = (2 * (1 - xi * T0 / T) * y[k - 1] +
                  (2 * xi * T0 / T - 1 - (T0 ** 2) / (T ** 2)) * y[k - 2] +
                  (K * (T0 ** 2) / (T ** 2)) * U)
            y.append(yk)

        for k in range(len(y)):
            result.append((k * T0, y[k]))

        return result

    def create_file(self):
        try:
            self.data = self.calculate_y()
            f = filedialog.asksaveasfile(mode='w', defaultextension='.txt')
            if not f:
                return
            for t, y in self.data:
                f.write(f"{t};{y}\n")
            f.close()
        except Exception as e:
            messagebox.showerror("Помилка", str(e))

    def open_file(self):
        f = filedialog.askopenfile(mode='r')
        if not f:
            return
        try:
            self.data = []
            for line in f:
                t, y = line.strip().split(';')
                self.data.append((float(t), float(y)))
        except:
            messagebox.showerror("Помилка", "Невірний формат файлу")

    def show_plot(self):
        if not self.data:
            messagebox.showwarning("Увага", "Немає даних")
            return

        if self.canvas:
            self.canvas.get_tk_widget().destroy()

        fig = Figure(figsize=(5, 4))
        ax = fig.add_subplot(111)

        x = [p[0] for p in self.data]
        y = [p[1] for p in self.data]

        ax.plot(x, y)
        ax.set_title("Кутова швидкість ω(t), рад/с")
        ax.set_xlabel("t, c")
        ax.set_ylabel("ω, рад/с")
        ax.grid(True)

        self.canvas = FigureCanvasTkAgg(fig, master=self)
        self.canvas.get_tk_widget().grid(row=8, column=0, columnspan=4, sticky=tk.NSEW)
        self.canvas.draw()


if __name__ == '__main__':
    root = tk.Tk()
    root.title("lab5-320-v15-Petrenko-Ivan")
    app = ControlObjectGUI(root)
    root.mainloop()
