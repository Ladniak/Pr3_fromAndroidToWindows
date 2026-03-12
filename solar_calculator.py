import customtkinter as ctk
from scipy.stats import norm

class SolarProfitCalculator(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Калькулятор прибутку СЕС")
        self.geometry("500x650")

        ctk.set_appearance_mode("dark")
        ctk.set_default_color_theme("blue")

        self.label_title = ctk.CTkLabel(self, text="Розрахунок прибутку СЕС", font=("Arial", 20, "bold"))
        self.label_title.pack(pady=20)

        self.create_input_fields()

        self.btn_calculate = ctk.CTkButton(self, text="Розрахувати", command=self.calculate_profit, fg_color="green",
                                           hover_color="#006400")
        self.btn_calculate.pack(pady=10)

        self.btn_load_example = ctk.CTkButton(self, text="Вставити дані з прикладу", command=self.load_example_data)
        self.btn_load_example.pack(pady=10)

        self.result_text = ctk.CTkTextbox(self, width=400, height=200)
        self.result_text.pack(pady=20)

    def create_input_fields(self):
        self.inputs = {}
        fields = [
            ("Середньодобова потужність (Pc), МВт", "pc"),
            ("Середньоквадратичне відхилення (σ), МВт", "sigma"),
            ("Вартість електроенергії (B), грн/кВт-год", "cost"),
            ("Допустима похибка (δ), %", "error")
        ]

        for text, key in fields:
            frame = ctk.CTkFrame(self, fg_color="transparent")
            frame.pack(fill="x", padx=40, pady=5)

            lbl = ctk.CTkLabel(frame, text=text)
            lbl.pack(side="top", anchor="w")

            entry = ctk.CTkEntry(frame)
            entry.pack(side="top", fill="x")
            self.inputs[key] = entry

    def load_example_data(self):
        self.inputs["pc"].delete(0, 'end')
        self.inputs["pc"].insert(0, "5")

        self.inputs["sigma"].delete(0, 'end')
        self.inputs["sigma"].insert(0, "0.25")

        self.inputs["cost"].delete(0, 'end')
        self.inputs["cost"].insert(0, "7")

        self.inputs["error"].delete(0, 'end')
        self.inputs["error"].insert(0, "5")

    def calculate_profit(self):
        try:
            Pc = float(self.inputs["pc"].get())
            sigma = float(self.inputs["sigma"].get())
            B = float(self.inputs["cost"].get())
            delta_percent = float(self.inputs["error"].get())

            # Розрахунок діапазону безбалансу (p = Pc ± delta)
            delta_val = Pc * (delta_percent / 100)
            lower_bound = Pc - delta_val
            upper_bound = Pc + delta_val

            # Частка енергії без небалансів (інтеграл нормального розподілу)
            # Ф-ція norm.cdf(x, loc, scale) дає значення інтеграла від -inf до x
            dw = norm.cdf(upper_bound, Pc, sigma) - norm.cdf(lower_bound, Pc, sigma)

            # Розрахунок за схемою з прикладу
            # 1. Прибуток за енергію без небалансів
            W_profit = Pc * 24 * dw
            Profit = W_profit * B

            # 2. Штраф за енергію з небалансами
            W_penalty = Pc * 24 * (1 - dw)
            Penalty = W_penalty * B

            # 3. Кінцевий результат
            Total = Profit - Penalty

            res = (
                f"Частка енергії без небалансів (δw): {dw * 100:.1f}%\n"
                f"Енергія з прибутком (W_пр): {W_profit:.2f} МВт*год\n"
                f"Сума прибутку (П): {Profit:.2f} тис. грн\n"
                f"Енергія зі штрафом (W_штр): {W_penalty:.2f} МВт*год\n"
                f"Сума штрафу (Ш): {Penalty:.2f} тис. грн\n"
                f"-----------------------------------\n"
                f"ЗАГАЛЬНИЙ ПРИБУТОК: {Total:.2f} тис. грн"
            )

            self.result_text.delete("1.0", "end")
            self.result_text.insert("1.0", res)

        except ValueError:
            self.result_text.delete("1.0", "end")
            self.result_text.insert("1.0", "Помилка: введіть коректні числові дані!")


if __name__ == "__main__":
    app = SolarProfitCalculator()
    app.mainloop()