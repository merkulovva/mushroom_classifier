from ai_classifier import AIClassifier
import tkinter as tk
from tkinter import ttk, messagebox
from database import Database
from solver import Solver


class SpecialistWindow:
    def __init__(self, root, db: Database, on_close):
        self.root = root
        self.db = db
        self.solver = Solver(db)
        self.ai_classifier = AIClassifier(db)
        self.on_close = on_close

        if not self.ai_classifier.load_model():
            print("модель не найдена")
        else:
            print("модель загружена")

        self.root.title("Классификация грибов - Специалист")
        self.root.geometry("800x700")

        self.setup_ui()
        self.load_properties()

    def setup_ui(self):
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.input_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.input_frame, text="Ввод данных")
        self.setup_input_tab()

        self.view_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.view_frame, text="Просмотр базы знаний")
        self.setup_view_tab()

        exit_btn = ttk.Button(self.root, text="Выйти", command=self.exit)
        exit_btn.pack(pady=10)

    def setup_input_tab(self):
        self.properties_frame = ttk.Frame(self.input_frame)
        self.properties_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        buttons_frame = ttk.Frame(self.input_frame)
        buttons_frame.pack(pady=10)

        self.classify_btn = ttk.Button(buttons_frame, text="Классифицировать гриб",
                                       command=self.classify)
        self.classify_btn.pack(side=tk.LEFT, padx=5)

        self.ai_btn = ttk.Button(buttons_frame, text="Использовать модуль ИИ",
                                 command=self.use_ai_classifier,
                                 state=tk.DISABLED)
        self.ai_btn.pack(side=tk.LEFT, padx=5)

        self.result_text = tk.Text(
            self.input_frame, height=15, width=80, state=tk.DISABLED)
        self.result_text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.last_classification_result = None

    def use_ai_classifier(self):
        matched_mushrooms = self.last_classification_result.matched_mushrooms

        if len(matched_mushrooms) == 0:
            messagebox.showinfo("Информация",
                                "Нет подходящих видов грибов.\n"
                                "Модель ИИ не может определить вид.")
            return
        elif len(matched_mushrooms) == 1:
            messagebox.showinfo("Информация",
                                f"Обычный классификатор уже определил единственный вид:\n\n"
                                f"{matched_mushrooms[0]}\n\n"
                                f"Модель ИИ не требуется, так как нет альтернатив.")
            return

        if not self.ai_classifier.is_trained:
            messagebox.showerror("Ошибка",
                                "Модель ИИ не загружена!\n\n"
                                "Убедитесь, что файл модели 'mushroom_classifier.pkl' существует "
                                "и находится в правильной директории.")
            return

        try:
            input_data = {}
            for prop_id, (prop_type, var) in self.input_widgets.items():
                value = var.get().strip()
                
                if not value:
                    continue
                    
                try:
                    if prop_type == 'real':
                        input_data[prop_id] = float(value)
                    elif prop_type == 'binary':
                        input_data[prop_id] = float(value)
                    elif prop_type == 'categorical':
                        input_data[prop_id] = value
                except ValueError:
                    messagebox.showerror("Ошибка",
                                        f"Неверное значение для свойства {self.properties[prop_id]['name']}\n"
                                        f"Ожидается число (например, 5.5)")
                    return

            if not input_data:
                messagebox.showwarning("Предупреждение",
                                    "Нет заполненных свойств для классификации ИИ.\n"
                                    "Заполните хотя бы одно свойство.")
                return

            best_class, probability = self.ai_classifier.predict_from_candidates(
                matched_mushrooms, input_data
            )

            if best_class:
                self.show_ai_result_window(
                    best_class, probability, matched_mushrooms)
            else:
                messagebox.showwarning("Предупреждение",
                                    "Модель ИИ не смогла определить вид из предложенных кандидатов.")

        except Exception as e:
            messagebox.showerror(
                "Ошибка", f"Ошибка при использовании ИИ:\n{str(e)}")

    def show_ai_result_window(self, predicted_class, probability, candidates):
        result_window = tk.Toplevel(self.root)
        result_window.title("Результат классификации ИИ")
        result_window.geometry("500x400")
        result_window.resizable(False, False)

        result_window.update_idletasks()
        x = (result_window.winfo_screenwidth() // 2) - (500 // 2)
        y = (result_window.winfo_screenheight() // 2) - (400 // 2)
        result_window.geometry(f'500x400+{x}+{y}')

        main_frame = ttk.Frame(result_window, padding="20")
        main_frame.pack(fill=tk.BOTH, expand=True)

        title_label = ttk.Label(
            main_frame,
            text="Результат работы модуля ИИ",
            font=('Arial', 14, 'bold')
        )
        title_label.pack(pady=(0, 20))

        result_label = ttk.Label(
            main_frame,
            text="Наиболее вероятный вид гриба:",
            font=('Arial', 11)
        )
        result_label.pack(pady=(10, 5))

        class_label = ttk.Label(
            main_frame,
            text=predicted_class,
            font=('Arial', 16, 'bold'),
            foreground='green'
        )
        class_label.pack()

        prob_percent = probability
        prob_label = ttk.Label(
            main_frame,
            text=f"Уверенность модели: {prob_percent:.1f}",
            font=('Arial', 10),
            foreground='blue'
        )
        prob_label.pack(pady=5)

        separator = ttk.Separator(main_frame, orient='horizontal')
        separator.pack(fill=tk.X, pady=15)

        candidates_label = ttk.Label(
            main_frame,
            text="Кандидаты, предложенные обычным классификатором:",
            font=('Arial', 10, 'bold')
        )
        candidates_label.pack(anchor=tk.W)

        candidates_text = tk.Text(
            main_frame, height=8, width=50, state=tk.NORMAL)
        candidates_text.pack(fill=tk.BOTH, expand=True, pady=5)

        for i, candidate in enumerate(candidates, 1):
            if candidate == predicted_class:
                candidates_text.insert(
                    tk.END, f"{i}. {candidate} - выбор модели ИИ\n", 'selected')
            else:
                candidates_text.insert(tk.END, f"{i}. {candidate}\n")

        candidates_text.tag_config(
            'selected', foreground='green', font=('Arial', 9, 'bold'))
        candidates_text.config(state=tk.DISABLED)

        explanation = ttk.Label(
            main_frame,
            text="\nМодель ИИ проанализировала введенные признаки\n"
            "и выбрала наиболее вероятный вид из предложенных кандидатов.",
            font=('Arial', 9),
            foreground='gray',
            justify=tk.CENTER
        )
        explanation.pack(pady=10)

        close_btn = ttk.Button(main_frame, text="Закрыть",
                               command=result_window.destroy)
        close_btn.pack(pady=10)

    def setup_view_tab(self):
        frame = ttk.Frame(self.view_frame)
        frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        ttk.Label(frame, text="Выберите вид гриба:", font=(
            'Arial', 10, 'bold')).pack(anchor=tk.W)
        self.view_mushroom_var = tk.StringVar()
        self.view_mushroom_combo = ttk.Combobox(frame, textvariable=self.view_mushroom_var,
                                                state='readonly', width=30)
        self.view_mushroom_combo.pack(fill=tk.X, pady=5)
        self.view_mushroom_combo.bind(
            '<<ComboboxSelected>>', self.on_view_mushroom_select)

        self.view_props_frame = ttk.Frame(frame)
        self.view_props_frame.pack(fill=tk.BOTH, expand=True, pady=10)

        self.view_text = tk.Text(
            self.view_props_frame, height=20, width=70, state=tk.DISABLED)
        scrollbar = ttk.Scrollbar(
            self.view_props_frame, orient=tk.VERTICAL, command=self.view_text.yview)
        self.view_text.configure(yscrollcommand=scrollbar.set)
        self.view_text.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def load_properties(self):
        for widget in self.properties_frame.winfo_children():
            widget.destroy()

        properties = self.db.get_properties()
        self.properties = {p['id']: {'name': p['name'],
                                    'type': p['type_name']} for p in properties}

        self.input_widgets = {}

        for prop in properties:
            prop_frame = ttk.Frame(self.properties_frame)
            prop_frame.pack(fill=tk.X, pady=5)

            label = ttk.Label(prop_frame, text=f"{prop['name']}:", width=34, anchor=tk.W)
            label.pack(side=tk.LEFT, padx=(0, 10))

            if prop['type_name'] == 'real':
                var = tk.StringVar()
                entry = ttk.Entry(prop_frame, textvariable=var, width=21)
                entry.pack(side=tk.LEFT, padx=5)
                self.input_widgets[prop['id']] = ('real', var)

                domain = self.db.get_domain(prop['id'])
                if domain:
                    hint = f" (диапазон: {domain['min_value']} - {domain['max_value']})"
                    ttk.Label(prop_frame, text=hint,
                            foreground='gray').pack(side=tk.LEFT)

            elif prop['type_name'] == 'binary':
                var = tk.StringVar()
                combo = ttk.Combobox(prop_frame, textvariable=var, values=['0', '1'],
                                    state='readonly', width=18)
                combo.pack(side=tk.LEFT, padx=5)
                self.input_widgets[prop['id']] = ('binary', var)

            elif prop['type_name'] == 'categorical':
                var = tk.StringVar()
                possible_values = self.db.get_possible_values(prop['id'])
                values_list = [''] + [v['value'] for v in possible_values]
                combo = ttk.Combobox(prop_frame, textvariable=var, values=values_list,
                                    state='readonly', width=18)
                combo.pack(side=tk.LEFT, padx=5)
                self.input_widgets[prop['id']] = ('categorical', var)

        mushrooms = self.db.get_mushrooms()
        self.view_mushroom_combo['values'] = [m['name'] for m in mushrooms]

    def classify(self):
        input_data = {}

        for prop_id, (prop_type, var) in self.input_widgets.items():
            value = var.get().strip()
            if value:
                try:
                    if prop_type == 'real':
                        float_val = float(value)
                        input_data[prop_id] = float_val
                    elif prop_type == 'binary':
                        float_val = float(value)
                        input_data[prop_id] = float_val
                    elif prop_type == 'categorical':
                        input_data[prop_id] = value
                except ValueError:
                    messagebox.showerror(
                        "Ошибка", f"Неверное значение для свойства {self.properties[prop_id]['name']}\n"
                        f"Ожидается число (например, 5.5 или 10)")
                    return

        if not input_data:
            messagebox.showwarning(
                "Предупреждение", "Введите хотя бы одно свойство")
            return

        result = self.solver.classify(input_data)

        self.last_classification_result = result

        if len(result.matched_mushrooms) >= 2:
            self.ai_btn.config(state=tk.NORMAL)
        else:
            self.ai_btn.config(state=tk.DISABLED)

        self.result_text.config(state=tk.NORMAL)
        self.result_text.delete(1.0, tk.END)

        if result.is_defined:
            self.result_text.insert(tk.END, "Подходящие виды грибов:\n")
            for mushroom in result.matched_mushrooms:
                self.result_text.insert(tk.END, f"  • {mushroom}\n")

            if result.rejected_mushrooms:
                self.result_text.insert(
                    tk.END, "\nДругие виды грибов опровергнуты по следующим причинам:\n")
                for mushroom_name, prop_name, value, expected in result.rejected_mushrooms:
                    if isinstance(expected, list):
                        expected_str = f"одно из {expected}"
                    else:
                        expected_str = str(expected)
                    self.result_text.insert(tk.END, f"  • Вид гриба '{mushroom_name}' опровергнут, так как значение '{value}' "
                                            f"свойства '{prop_name}' не соответствует описанию вида "
                                            f"(ожидалось: {expected_str})\n")
        else:
            self.result_text.insert(tk.END, "Вид гриба не определён.\n")
            self.result_text.insert(
                tk.END, "Знания об этом виде грибов не занесены в систему.\n")
            self.result_text.insert(
                tk.END, "Обратитесь к эксперту для разрешения проблемы.\n\n")

            if result.rejected_mushrooms:
                self.result_text.insert(
                    tk.END, "Все виды грибов опровергнуты по следующим причинам:\n")
                for mushroom_name, prop_name, value, expected in result.rejected_mushrooms:
                    if isinstance(expected, list):
                        expected_str = f"одно из {expected}"
                    else:
                        expected_str = str(expected)
                    self.result_text.insert(tk.END, f"  • Вид гриба '{mushroom_name}' опровергнут, так как значение '{value}' "
                                            f"свойства '{prop_name}' не соответствует описанию вида "
                                            f"(ожидалось: {expected_str})\n")

        self.result_text.config(state=tk.DISABLED)

    def on_view_mushroom_select(self, event):
        mushroom_name = self.view_mushroom_var.get()
        mushroom_id = None

        mushrooms = self.db.get_mushrooms()
        for m in mushrooms:
            if m['name'] == mushroom_name:
                mushroom_id = m['id']
                break

        if mushroom_id:
            properties = self.db.get_mushroom_properties(mushroom_id)

            self.view_text.config(state=tk.NORMAL)
            self.view_text.delete(1.0, tk.END)
            self.view_text.insert(tk.END, f"Вид гриба: {mushroom_name}\n")
            self.view_text.insert(tk.END, "=" * 50 + "\n\n")

            if not properties:
                self.view_text.insert(
                    tk.END, "Для этого вида не определены свойства.\n")
            else:
                for prop in properties:
                    self.view_text.insert(
                        tk.END, f"Свойство: {prop['name']} ({prop['type_name']})\n")

                    if prop['type_name'] == 'real':
                        val = self.db.get_property_value_range(
                            mushroom_id, prop['id'])
                        if val and val['min_value'] is not None and val['max_value'] is not None:
                            self.view_text.insert(
                                tk.END, f"Диапазон значений: [{val['min_value']}, {val['max_value']}]\n")
                        else:
                            self.view_text.insert(
                                tk.END, "Значение: не определено\n")

                    elif prop['type_name'] == 'binary':
                        val = self.db.get_property_value_binary(
                            mushroom_id, prop['id'])
                        if val and val['min_value'] is not None:
                            self.view_text.insert(
                                tk.END, f"Значение: {int(val['min_value'])}\n")
                        else:
                            self.view_text.insert(
                                tk.END, "Значение: не определено\n")

                    elif prop['type_name'] == 'categorical':
                        # Исправлено: используем get_property_value_categorical
                        vals = self.db.get_property_value_categorical(
                            mushroom_id, prop['id'])
                        if vals:
                            val_list = [v['value'] for v in vals]
                            self.view_text.insert(
                                tk.END, f"Значения: {', '.join(val_list)}\n")
                        else:
                            self.view_text.insert(
                                tk.END, "Значения: не определены\n")

                    possible_values = self.db.get_possible_values(prop['id'])
                    if possible_values:
                        pv_list = [v['value'] for v in possible_values]
                        self.view_text.insert(
                            tk.END, f"Возможные значения: {', '.join(pv_list)}\n")

                    if prop['type_name'] == 'real':
                        domain = self.db.get_domain(prop['id'])
                        if domain:
                            self.view_text.insert(
                                tk.END, f"Допустимый диапазон: {domain['min_value']} - {domain['max_value']}\n")

                    self.view_text.insert(tk.END, "\n")

            self.view_text.config(state=tk.DISABLED)

    def exit(self):
        if messagebox.askyesno("Выход", "Вы уверены, что хотите выйти?"):
            self.root.destroy()
            self.on_close()
