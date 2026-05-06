import tkinter as tk
from tkinter import ttk, messagebox
from database import Database


class ExpertWindow:
    def __init__(self, root, db: Database, on_close):
        self.root = root
        self.db = db
        self.on_close = on_close

        self.root.title("Редактор базы знаний - Эксперт")
        self.root.geometry("1000x700")

        self.setup_ui()
        self.refresh_data()

    def setup_ui(self):
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.mushrooms_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.mushrooms_frame, text="Виды грибов")
        self.setup_mushrooms_tab()

        self.properties_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.properties_frame, text="Свойства")
        self.setup_properties_tab()

        self.description_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.description_frame, text="Описание свойств вида")
        self.setup_description_tab()

        self.values_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.values_frame, text="Значения свойств")
        self.setup_values_tab()

        self.setup_completeness_tab()

        exit_btn = ttk.Button(self.root, text="Выйти", command=self.exit)
        exit_btn.pack(pady=10)

    def setup_mushrooms_tab(self):
        # Левая панель - список видов
        left_frame = ttk.Frame(self.mushrooms_frame)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH,
                        expand=True, padx=5, pady=5)

        ttk.Label(left_frame, text="Виды грибов:", font=(
            'Arial', 10, 'bold')).pack(anchor=tk.W)

        # Список видов
        self.mushrooms_listbox = tk.Listbox(left_frame, height=20)
        self.mushrooms_listbox.pack(fill=tk.BOTH, expand=True, pady=5)

        # Форма добавления
        add_frame = ttk.Frame(left_frame)
        add_frame.pack(fill=tk.X, pady=5)

        ttk.Label(add_frame, text="Название:").pack(side=tk.LEFT)
        self.mushroom_name_entry = ttk.Entry(add_frame)
        self.mushroom_name_entry.pack(
            side=tk.LEFT, fill=tk.X, expand=True, padx=5)

        add_btn = ttk.Button(add_frame, text="Добавить",
                             command=self.add_mushroom)
        add_btn.pack(side=tk.RIGHT)

        # Кнопка удаления
        del_btn = ttk.Button(
            left_frame, text="Удалить выбранный", command=self.delete_mushroom)
        del_btn.pack(pady=5)

    def setup_properties_tab(self):
        left_frame = ttk.Frame(self.properties_frame)
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH,
                        expand=True, padx=5, pady=5)

        ttk.Label(left_frame, text="Свойства:", font=(
            'Arial', 10, 'bold')).pack(anchor=tk.W)

        self.properties_listbox = tk.Listbox(left_frame, height=20)
        self.properties_listbox.pack(fill=tk.BOTH, expand=True, pady=5)
        self.properties_listbox.bind(
            '<<ListboxSelect>>', self.on_property_select)

        # Форма добавления
        add_frame = ttk.Frame(left_frame)
        add_frame.pack(fill=tk.X, pady=5)

        ttk.Label(add_frame, text="Название:").pack(side=tk.LEFT)
        self.property_name_entry = ttk.Entry(add_frame)
        self.property_name_entry.pack(
            side=tk.LEFT, fill=tk.X, expand=True, padx=5)

        ttk.Label(add_frame, text="Тип:").pack(side=tk.LEFT, padx=(5, 0))
        self.property_type_var = tk.StringVar()
        type_combo = ttk.Combobox(add_frame, textvariable=self.property_type_var,
                                  values=['real', 'categorical', 'binary'], state='readonly', width=12)
        type_combo.pack(side=tk.LEFT, padx=5)

        add_btn = ttk.Button(add_frame, text="Добавить",
                             command=self.add_property)
        add_btn.pack(side=tk.RIGHT)

        del_btn = ttk.Button(
            left_frame, text="Удалить выбранное", command=self.delete_property)
        del_btn.pack(pady=5)

        right_frame = ttk.Frame(self.properties_frame)
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH,
                         expand=True, pady=(1, 33))

        ttk.Label(right_frame, text="Настройка значений:",
                  font=('Arial', 10, 'bold')).pack(anchor=tk.W)

        self.possible_values_frame = ttk.Frame(right_frame)

        self.possible_values_listbox = tk.Listbox(
            self.possible_values_frame, height=10)
        self.possible_values_listbox.pack(fill=tk.BOTH, expand=True)

        pv_frame = ttk.Frame(self.possible_values_frame)
        pv_frame.pack(fill=tk.X, pady=5)

        ttk.Label(pv_frame, text="Значение:").pack(side=tk.LEFT)
        self.pv_entry = ttk.Entry(pv_frame)
        self.pv_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)

        add_pv_btn = ttk.Button(pv_frame, text="Добавить",
                                command=self.add_possible_value)
        add_pv_btn.pack(side=tk.RIGHT)

        self.domain_frame = ttk.Frame(right_frame)

        range_frame = ttk.Frame(self.domain_frame)
        range_frame.pack(fill=tk.X, pady=5)

        ttk.Label(range_frame, text="От:").pack(side=tk.LEFT)
        self.min_entry = ttk.Entry(range_frame, width=15)
        self.min_entry.pack(side=tk.LEFT, padx=5)

        ttk.Label(range_frame, text="До:").pack(
            side=tk.LEFT, padx=(10, 0))
        self.max_entry = ttk.Entry(range_frame, width=15)
        self.max_entry.pack(side=tk.LEFT, padx=5)

        set_range_btn = ttk.Button(
            range_frame, text="Установить", command=self.set_domain)
        set_range_btn.pack(side=tk.LEFT, padx=10)

        self.binary_info_frame = ttk.Frame(right_frame)
        binary_info_label = ttk.Label(
            self.binary_info_frame,
            text="Бинарные признаки имеют только значения 0 и 1",
            font=('Arial', 10),
            foreground='blue'
        )
        binary_info_label.pack(pady=20)

    def setup_description_tab(self):
        frame = ttk.Frame(self.description_frame)
        frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        ttk.Label(frame, text="Вид гриба:", font=(
            'Arial', 10, 'bold')).pack(anchor=tk.W)
        self.desc_mushroom_var = tk.StringVar()
        self.desc_mushroom_combo = ttk.Combobox(frame, textvariable=self.desc_mushroom_var,
                                                state='readonly', width=40)
        self.desc_mushroom_combo.pack(fill=tk.X, pady=5)
        self.desc_mushroom_combo.bind(
            '<<ComboboxSelected>>', self.on_desc_mushroom_select)

        properties_container = ttk.LabelFrame(
            frame, text="Свойства, применимые к виду", padding=10)
        properties_container.pack(fill=tk.BOTH, expand=True, pady=10)

        canvas_frame = ttk.Frame(properties_container)
        canvas_frame.pack(fill=tk.BOTH, expand=True)

        self.desc_canvas = tk.Canvas(canvas_frame, highlightthickness=0)
        scrollbar = ttk.Scrollbar(
            canvas_frame, orient=tk.VERTICAL, command=self.desc_canvas.yview)
        self.properties_checkboxes_frame = ttk.Frame(self.desc_canvas)

        self.properties_checkboxes_frame.bind(
            "<Configure>",
            lambda e: self.desc_canvas.configure(
                scrollregion=self.desc_canvas.bbox("all"))
        )

        self.desc_canvas.create_window(
            (0, 0), window=self.properties_checkboxes_frame, anchor="nw")
        self.desc_canvas.configure(yscrollcommand=scrollbar.set)

        self.desc_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        btn_frame = ttk.Frame(frame)
        btn_frame.pack(fill=tk.X, pady=10)

        select_all_btn = ttk.Button(
            btn_frame, text="Выбрать все", command=self.select_all_properties_checkboxes)
        select_all_btn.pack(side=tk.LEFT, padx=5)

        deselect_all_btn = ttk.Button(
            btn_frame, text="Снять все", command=self.deselect_all_properties_checkboxes)
        deselect_all_btn.pack(side=tk.LEFT, padx=5)

        save_desc_btn = ttk.Button(
            btn_frame, text="Сохранить", command=self.save_description_checkboxes)
        save_desc_btn.pack(side=tk.RIGHT, padx=5)

        self.property_checkbox_vars = {}

    def setup_values_tab(self):
        frame = ttk.Frame(self.values_frame)
        frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        top_frame = ttk.Frame(frame)
        top_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(top_frame, text="Вид гриба:", font=(
            'Arial', 10, 'bold')).pack(side=tk.LEFT)
        self.value_mushroom_var = tk.StringVar()
        self.value_mushroom_combo = ttk.Combobox(top_frame, textvariable=self.value_mushroom_var,
                                                 state='readonly', width=30)
        self.value_mushroom_combo.pack(side=tk.LEFT, padx=10)
        self.value_mushroom_combo.bind(
            '<<ComboboxSelected>>', self.on_value_mushroom_select)

        canvas_frame = ttk.Frame(frame)
        canvas_frame.pack(fill=tk.BOTH, expand=True)

        self.values_canvas = tk.Canvas(canvas_frame, highlightthickness=0)
        scrollbar = ttk.Scrollbar(
            canvas_frame, orient=tk.VERTICAL, command=self.values_canvas.yview)
        self.scrollable_frame = ttk.Frame(self.values_canvas)

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.values_canvas.configure(
                scrollregion=self.values_canvas.bbox("all"))
        )

        self.values_canvas.create_window(
            (0, 0), window=self.scrollable_frame, anchor="nw")
        self.values_canvas.configure(yscrollcommand=scrollbar.set)

        self.values_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        buttons_frame = ttk.Frame(frame)
        buttons_frame.pack(fill=tk.X, pady=10)

        save_btn = ttk.Button(buttons_frame, text="Сохранить все значения",
                              command=self.save_all_values)
        save_btn.pack(side=tk.RIGHT, padx=5)

        clear_btn = ttk.Button(buttons_frame, text="Очистить все",
                               command=self.clear_all_values)
        clear_btn.pack(side=tk.RIGHT, padx=5)

    def refresh_data(self):
        self.mushrooms_listbox.delete(0, tk.END)
        mushrooms = self.db.get_mushrooms()
        self.mushrooms = {m['id']: m['name'] for m in mushrooms}
        for m in mushrooms:
            self.mushrooms_listbox.insert(tk.END, m['name'])

        self.properties_listbox.delete(0, tk.END)
        properties = self.db.get_properties()
        self.properties = {p['id']: {'name': p['name'],
                                     'type': p['type_name']} for p in properties}
        for p in properties:
            self.properties_listbox.insert(
                tk.END, f"{p['name']} ({p['type_name']})")

        mushroom_names = [m['name'] for m in mushrooms]
        self.desc_mushroom_combo['values'] = mushroom_names
        self.value_mushroom_combo['values'] = mushroom_names

    def add_mushroom(self):
        name = self.mushroom_name_entry.get().strip()
        if name:
            try:
                self.db.add_mushroom(name)
                self.refresh_data()
                self.mushroom_name_entry.delete(0, tk.END)
                messagebox.showinfo("Успех", f"Вид '{name}' добавлен")
            except Exception as e:
                messagebox.showerror("Ошибка", str(e))
        else:
            messagebox.showwarning("Предупреждение", "Введите название вида")

    def delete_mushroom(self):
        selection = self.mushrooms_listbox.curselection()
        if selection:
            name = self.mushrooms_listbox.get(selection[0])
            mushroom_id = None
            for mid, mname in self.mushrooms.items():
                if mname == name:
                    mushroom_id = mid
                    break

            if messagebox.askyesno("Подтверждение", f"Удалить вид '{name}'?"):
                self.db.delete_mushroom(mushroom_id)
                self.refresh_data()

    def add_property(self):
        name = self.property_name_entry.get().strip()
        prop_type = self.property_type_var.get()

        if name and prop_type:
            try:
                prop_id = self.db.add_property(name, prop_type)

                if prop_type == 'binary':
                    self.db.add_possible_value(prop_id, "0")
                    self.db.add_possible_value(prop_id, "1")
                    messagebox.showinfo("Успех",
                                        f"Свойство '{name}' добавлено\nБинарному признаку автоматически присвоены значения 0 и 1")
                else:
                    messagebox.showinfo(
                        "Успех", f"Свойство '{name}' добавлено")

                self.refresh_data()
                self.property_name_entry.delete(0, tk.END)
                self.property_type_var.set('')
            except Exception as e:
                messagebox.showerror("Ошибка", str(e))
        else:
            messagebox.showwarning("Предупреждение", "Заполните все поля")

    def delete_property(self):
        selection = self.properties_listbox.curselection()
        if selection:
            prop_text = self.properties_listbox.get(selection[0])
            prop_name = prop_text.split(' (')[0]
            prop_id = None
            for pid, pinfo in self.properties.items():
                if pinfo['name'] == prop_name:
                    prop_id = pid
                    break

            if messagebox.askyesno("Подтверждение", f"Удалить свойство '{prop_name}'?"):
                self.db.delete_property(prop_id)
                self.refresh_data()
                self.possible_values_listbox.delete(0, tk.END)

    def on_property_select(self, event):
        selection = self.properties_listbox.curselection()
        if selection:
            prop_text = self.properties_listbox.get(selection[0])
            prop_name = prop_text.split(' (')[0]
            prop_id = None
            prop_type = None
            for pid, pinfo in self.properties.items():
                if pinfo['name'] == prop_name:
                    prop_id = pid
                    prop_type = pinfo['type']
                    break

            self.current_property_id = prop_id
            self.current_property_type = prop_type

            self.possible_values_frame.pack_forget()
            self.domain_frame.pack_forget()
            self.binary_info_frame.pack_forget()

            if prop_type == 'categorical':
                self.possible_values_frame.pack(
                    fill=tk.BOTH, expand=True, pady=10)

                self.possible_values_listbox.delete(0, tk.END)
                values = self.db.get_possible_values(prop_id)
                for v in values:
                    self.possible_values_listbox.insert(tk.END, v['value'])

            elif prop_type == 'real':
                self.domain_frame.pack(fill=tk.X, pady=10)

                domain = self.db.get_domain(prop_id)
                if domain:
                    self.min_entry.delete(0, tk.END)
                    self.min_entry.insert(0, str(domain['min_value']))
                    self.max_entry.delete(0, tk.END)
                    self.max_entry.insert(0, str(domain['max_value']))
                else:
                    self.min_entry.delete(0, tk.END)
                    self.max_entry.delete(0, tk.END)

            elif prop_type == 'binary':
                self.binary_info_frame.pack(fill=tk.X, pady=10)

    def add_possible_value(self):
        if hasattr(self, 'current_property_id') and self.current_property_type == 'categorical':
            value = self.pv_entry.get().strip()
            if value:
                try:
                    existing_values = self.db.get_possible_values(
                        self.current_property_id)
                    if any(v['value'] == value for v in existing_values):
                        messagebox.showwarning(
                            "Предупреждение", "Такое значение уже существует")
                        return

                    self.db.add_possible_value(self.current_property_id, value)
                    self.on_property_select(None)
                    self.pv_entry.delete(0, tk.END)
                    messagebox.showinfo(
                        "Успех", f"Значение '{value}' добавлено")
                except Exception as e:
                    messagebox.showerror("Ошибка", str(e))
            else:
                messagebox.showwarning("Предупреждение", "Введите значение")

    def set_domain(self):
        if hasattr(self, 'current_property_id') and self.current_property_type == 'real':
            try:
                min_val = float(self.min_entry.get())
                max_val = float(self.max_entry.get())

                if min_val >= max_val:
                    messagebox.showerror(
                        "Ошибка", "Минимум должен быть меньше максимума")
                    return

                self.db.add_domain(self.current_property_id, min_val, max_val)
                messagebox.showinfo(
                    "Успех", f"Диапазон [{min_val}, {max_val}] установлен")
            except ValueError:
                messagebox.showerror("Ошибка", "Введите корректные числа")

    def on_desc_mushroom_select(self, event):
        mushroom_name = self.desc_mushroom_var.get()
        mushroom_id = None
        for mid, mname in self.mushrooms.items():
            if mname == mushroom_name:
                mushroom_id = mid
                break

        if mushroom_id:
            attached_props = self.db.get_mushroom_properties(mushroom_id)
            attached_prop_ids = [p['id'] for p in attached_props]

            for widget in self.properties_checkboxes_frame.winfo_children():
                widget.destroy()

            self.property_checkbox_vars.clear()

            all_props = self.db.get_properties()
            self.all_props_list = list(all_props)

            for i, prop in enumerate(all_props):
                var = tk.BooleanVar(value=prop['id'] in attached_prop_ids)
                self.property_checkbox_vars[prop['id']] = var

                display_text = f"{prop['name']}"
                cb = ttk.Checkbutton(
                    self.properties_checkboxes_frame, text=display_text, variable=var)
                cb.grid(row=i, column=0, sticky=tk.W, padx=10, pady=3)

            if not all_props:
                info_label = ttk.Label(
                    self.properties_checkboxes_frame,
                    text="Нет доступных свойств.\nСначала добавьте свойства на вкладке 'Свойства'.",
                    foreground='gray',
                    justify=tk.CENTER
                )
                info_label.grid(row=0, column=0, pady=20)

    def select_all_properties_checkboxes(self):
        for var in self.property_checkbox_vars.values():
            var.set(True)

    def deselect_all_properties_checkboxes(self):
        for var in self.property_checkbox_vars.values():
            var.set(False)

    def save_description_checkboxes(self):
        mushroom_name = self.desc_mushroom_var.get()
        if not mushroom_name:
            messagebox.showwarning("Предупреждение", "Выберите вид гриба")
            return

        mushroom_id = None
        for mid, mname in self.mushrooms.items():
            if mname == mushroom_name:
                mushroom_id = mid
                break

        if mushroom_id:
            selected_prop_ids = [
                prop_id for prop_id, var in self.property_checkbox_vars.items() if var.get()]

            current_props = self.db.get_mushroom_properties(mushroom_id)
            current_prop_ids = [p['id'] for p in current_props]

            for prop_id in selected_prop_ids:
                if prop_id not in current_prop_ids:
                    self.db.add_mushroom_property(mushroom_id, prop_id)

            for prop_id in current_prop_ids:
                if prop_id not in selected_prop_ids:
                    self.db.remove_mushroom_property(mushroom_id, prop_id)

            messagebox.showinfo(
                "Успех", f"Описание свойств для вида '{mushroom_name}' сохранено")

    def on_value_mushroom_select(self, event):
        mushroom_name = self.value_mushroom_var.get()
        mushroom_id = None
        for mid, mname in self.mushrooms.items():
            if mname == mushroom_name:
                mushroom_id = mid
                break

        if mushroom_id:
            self.current_value_mushroom_id = mushroom_id
            self.load_property_values()

    def load_property_values(self):
        for widget in self.scrollable_frame.winfo_children():
            widget.destroy()

        if not hasattr(self, 'current_value_mushroom_id'):
            return

        properties = self.db.get_mushroom_properties(
            self.current_value_mushroom_id)

        if not properties:
            info_label = ttk.Label(self.scrollable_frame,
                                   text="Для этого вида гриба еще не выбраны свойства.\n"
                                   "Перейдите на вкладку 'Описание свойств вида' для выбора свойств.",
                                   font=('Arial', 10),
                                   foreground='gray')
            info_label.pack(pady=20)
            return

        self.value_widgets = {}

        for prop in properties:
            prop_frame = ttk.LabelFrame(
                self.scrollable_frame, text=prop['name'], padding=10)
            prop_frame.pack(fill=tk.X, pady=5, padx=5)

            type_label = ttk.Label(prop_frame, text=f"Тип: {prop['type_name']}",
                                   font=('Arial', 9), foreground='gray')
            type_label.pack(anchor=tk.W)

            if prop['type_name'] == 'real':
                self._load_real_property(prop_frame, prop)
            elif prop['type_name'] == 'categorical':
                self._load_categorical_property(prop_frame, prop)
            elif prop['type_name'] == 'binary':
                self._load_binary_property(prop_frame, prop)

    def _load_real_property(self, parent_frame, prop):
        domain = self.db.get_domain(prop['id'])

        range_frame = ttk.Frame(parent_frame)
        range_frame.pack(fill=tk.X, pady=5)

        ttk.Label(range_frame, text="Диапазон значений:",
                  font=('Arial', 10)).pack(side=tk.LEFT)

        min_frame = ttk.Frame(range_frame)
        min_frame.pack(side=tk.LEFT, padx=(10, 0))
        ttk.Label(min_frame, text="от").pack(side=tk.LEFT)
        min_var = tk.StringVar()
        min_entry = ttk.Entry(min_frame, textvariable=min_var, width=10)
        min_entry.pack(side=tk.LEFT, padx=5)

        max_frame = ttk.Frame(range_frame)
        max_frame.pack(side=tk.LEFT, padx=10)
        ttk.Label(max_frame, text="до").pack(side=tk.LEFT)
        max_var = tk.StringVar()
        max_entry = ttk.Entry(max_frame, textvariable=max_var, width=10)
        max_entry.pack(side=tk.LEFT, padx=5)

        val = self.db.get_property_value_range(
            self.current_value_mushroom_id, prop['id'])
        if val and val['min_value'] is not None and val['max_value'] is not None:
            min_var.set(str(val['min_value']))
            max_var.set(str(val['max_value']))

        if domain:
            info_label = ttk.Label(parent_frame,
                                   text=f"Допустимый диапазон: [{domain['min_value']}, {domain['max_value']}]",
                                   font=('Arial', 8), foreground='green')
            info_label.pack(anchor=tk.W, pady=(5, 0))

        self.value_widgets[prop['id']] = ('real', min_var, max_var, domain)

    def _load_categorical_property(self, parent_frame, prop):
        possible_values = self.db.get_possible_values(prop['id'])

        if not possible_values:
            info_label = ttk.Label(parent_frame,
                                   text="Нет доступных значений. Сначала добавьте возможные значения на вкладке 'Свойства'.",
                                   font=('Arial', 9), foreground='red')
            info_label.pack(anchor=tk.W, pady=5)
            return

        saved_values = self.db.get_property_value_categorical(
            self.current_value_mushroom_id, prop['id'])
        saved_value_ids = {v['possible_value_id'] for v in saved_values}

        checkboxes_frame = ttk.Frame(parent_frame)
        checkboxes_frame.pack(fill=tk.X, pady=5)

        checkboxes = []
        vars_list = []

        columns = 3
        for i, pv in enumerate(possible_values):
            row = i // columns
            col = i % columns

            var = tk.BooleanVar(value=pv['id'] in saved_value_ids)
            cb = ttk.Checkbutton(
                checkboxes_frame, text=pv['value'], variable=var)
            cb.grid(row=row, column=col, sticky=tk.W, padx=10, pady=2)

            checkboxes.append((pv['id'], var))
            vars_list.append(var)

        self.value_widgets[prop['id']] = (
            'categorical', checkboxes, possible_values)

        buttons_frame = ttk.Frame(parent_frame)
        buttons_frame.pack(fill=tk.X, pady=5)

        def select_all():
            for _, var in checkboxes:
                var.set(True)

        def deselect_all():
            for _, var in checkboxes:
                var.set(False)

        ttk.Button(buttons_frame, text="Выбрать все",
                   command=select_all, width=12).pack(side=tk.LEFT, padx=2)
        ttk.Button(buttons_frame, text="Снять все",
                   command=deselect_all, width=12).pack(side=tk.LEFT, padx=2)

    def _load_binary_property(self, parent_frame, prop):
        domain = self.db.get_domain(prop['id'])

        binary_frame = ttk.Frame(parent_frame)
        binary_frame.pack(fill=tk.X, pady=5)

        ttk.Label(binary_frame, text="Значение:",
                  font=('Arial', 10)).pack(side=tk.LEFT)

        binary_var = tk.StringVar()

        val = self.db.get_property_value_binary(
            self.current_value_mushroom_id, prop['id'])
        if val and val['min_value'] is not None:
            binary_var.set(str(int(val['min_value'])))

        ttk.Radiobutton(binary_frame, text="0", variable=binary_var,
                        value="0").pack(side=tk.LEFT, padx=10)
        ttk.Radiobutton(binary_frame, text="1", variable=binary_var,
                        value="1").pack(side=tk.LEFT, padx=10)

        info_label = ttk.Label(parent_frame,
                               text="Бинарные признаки принимают значения 0 или 1",
                               font=('Arial', 8), foreground='blue')
        info_label.pack(anchor=tk.W, pady=(5, 0))

        self.value_widgets[prop['id']] = ('binary', binary_var)

    def save_all_values(self):
        if not hasattr(self, 'current_value_mushroom_id'):
            messagebox.showwarning("Предупреждение", "Выберите вид гриба")
            return

        errors = []

        for prop_id, data in self.value_widgets.items():
            prop_type = data[0]

            try:
                if prop_type == 'real':
                    _, min_var, max_var, domain = data
                    min_val_str = min_var.get().strip()
                    max_val_str = max_var.get().strip()

                    if not min_val_str or not max_val_str:
                        errors.append(
                            f"Свойство: не заполнены оба поля диапазона")
                        continue

                    min_val = float(min_val_str)
                    max_val = float(max_val_str)

                    if min_val > max_val:
                        errors.append(
                            f"Свойство: минимальное значение должно быть меньше или равно максимальному")
                        continue

                    if domain:
                        if min_val < domain['min_value'] or max_val > domain['max_value']:
                            errors.append(f"Свойство: диапазон [{min_val}, {max_val}] выходит за допустимые границы "
                                          f"[{domain['min_value']}, {domain['max_value']}]")
                            continue

                    self.db.set_property_value_range(
                        self.current_value_mushroom_id, prop_id, min_val, max_val)

                elif prop_type == 'categorical':
                    _, checkboxes, possible_values = data
                    selected_ids = [pv_id for pv_id,
                                    var in checkboxes if var.get()]

                    if selected_ids:
                        self.db.set_property_value_categorical(
                            self.current_value_mushroom_id, prop_id, selected_ids)
                    else:
                        self.db.set_property_value_categorical(
                            self.current_value_mushroom_id, prop_id, [])

                elif prop_type == 'binary':
                    _, binary_var = data
                    value = binary_var.get()

                    if value:
                        self.db.set_property_value_binary(
                            self.current_value_mushroom_id, prop_id, float(value))
                    else:
                        errors.append(
                            f"Бинарное свойство: значение не выбрано")

            except ValueError as e:
                errors.append(f"Ошибка преобразования числа: {e}")
            except Exception as e:
                errors.append(f"Ошибка сохранения: {e}")

        if errors:
            error_msg = "Следующие свойства не были сохранены:\n" + \
                "\n".join(f"  • {err}" for err in errors[:5])
            if len(errors) > 5:
                error_msg += f"\n  ... и еще {len(errors) - 5} ошибок"
            messagebox.showerror("Ошибки при сохранении", error_msg)
        else:
            messagebox.showinfo("Успех", "Все значения успешно сохранены")

    def clear_all_values(self):
        if messagebox.askyesno("Подтверждение", "Вы уверены, что хотите очистить все значения для этого вида гриба?"):
            self.load_property_values()
            messagebox.showinfo("Информация", "Все значения сброшены")

    def setup_completeness_tab(self):
        frame = ttk.Frame(self.notebook)
        self.notebook.add(frame, text="Проверка полноты знаний")

        top_frame = ttk.Frame(frame)
        top_frame.pack(fill=tk.X, padx=10, pady=10)

        check_btn = ttk.Button(top_frame, text="Проверить полноту знаний",
                               command=self.check_completeness, width=25)
        check_btn.pack(pady=10)

        result_frame = ttk.LabelFrame(
            frame, text="Результат проверки", padding=10)
        result_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.completeness_status_label = ttk.Label(
            result_frame, text="", font=('Arial', 12, 'bold'), anchor=tk.W)
        self.completeness_status_label.pack(anchor=tk.W, pady=10)

        canvas_frame = ttk.Frame(result_frame)
        canvas_frame.pack(fill=tk.BOTH, expand=True)

        self.completeness_canvas = tk.Canvas(
            canvas_frame, highlightthickness=0)
        scrollbar = ttk.Scrollbar(
            canvas_frame, orient=tk.VERTICAL, command=self.completeness_canvas.yview)
        self.completeness_scrollable = ttk.Frame(self.completeness_canvas)

        self.completeness_scrollable.bind(
            "<Configure>",
            lambda e: self.completeness_canvas.configure(
                scrollregion=self.completeness_canvas.bbox("all"))
        )

        self.completeness_canvas.create_window(
            (0, 0), window=self.completeness_scrollable, anchor="nw")
        self.completeness_canvas.configure(yscrollcommand=scrollbar.set)

        self.completeness_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

    def check_completeness(self):
        for widget in self.completeness_scrollable.winfo_children():
            widget.destroy()

        result = self.db.check_knowledge_completeness()

        if result['is_complete']:
            self.completeness_status_label.config(
                text="База знаний заполнена полностью!",
                foreground='green'
            )
            success_label = ttk.Label(
                self.completeness_scrollable,
                text="• Все свойства имеют области определения.\n"
                "• Все категориальные свойства имеют возможные значения.\n"
                "• Для всех видов грибов заполнены все значения свойств.",
                font=('Arial', 10),
                foreground='green',
                justify=tk.LEFT
            )
            success_label.pack(anchor=tk.W, pady=10)
        else:
            self.completeness_status_label.config(
                text="База знаний заполнена не полностью!",
                foreground='red'
            )

            self._show_completeness_issues(result)


    def _show_completeness_issues(self, result):
        if result['missing_domains']:
            section_label = ttk.Label(
                self.completeness_scrollable,
                text="Вещественные свойства без области определения:",
                font=('Arial', 10, 'bold'),
                anchor=tk.W
            )
            section_label.pack(anchor=tk.W, pady=(10, 5))

            for item in result['missing_domains']:
                ttk.Label(
                    self.completeness_scrollable,
                    text=f"  • {item['property_name']}",
                    anchor=tk.W
                ).pack(anchor=tk.W, pady=2)

        if result['missing_possible_values']:
            section_label = ttk.Label(
                self.completeness_scrollable,
                text="Категориальные свойства без возможных значений:",
                font=('Arial', 10, 'bold'),
                anchor=tk.W
            )
            section_label.pack(anchor=tk.W, pady=(10, 5))

            for item in result['missing_possible_values']:
                ttk.Label(
                    self.completeness_scrollable,
                    text=f"  • {item['property_name']}",
                    anchor=tk.W
                ).pack(anchor=tk.W, pady=2)

        if result['missing_mushroom_values']:
            section_label = ttk.Label(
                self.completeness_scrollable,
                text="Виды грибов с незаполненными значениями:",
                font=('Arial', 10, 'bold'),
                anchor=tk.W
            )
            section_label.pack(anchor=tk.W, pady=(10, 5))

            from collections import defaultdict
            grouped = defaultdict(list)
            for item in result['missing_mushroom_values']:
                grouped[item['mushroom_name']].append(item)

            for mushroom_name, items in grouped.items():
                ttk.Label(
                    self.completeness_scrollable,
                    text=f"  {mushroom_name}:",
                    font=('Arial', 9, 'bold'),
                    anchor=tk.W
                ).pack(anchor=tk.W, pady=(5, 0))

                for item in items:
                    ttk.Label(
                        self.completeness_scrollable,
                        text=f"    • {item['property_name']} ({item['property_type']})",
                        anchor=tk.W
                    ).pack(anchor=tk.W, padx=20, pady=1)

        if (not result['missing_domains'] and
            not result['missing_possible_values'] and
                not result['missing_mushroom_values']):
            ttk.Label(
                self.completeness_scrollable,
                text="Не удалось определить проблемы. Попробуйте обновить базу данных.",
                foreground='gray'
            ).pack(anchor=tk.W, pady=10)

    def exit(self):
        if messagebox.askyesno("Выход", "Вы уверены, что хотите выйти?"):
            self.root.destroy()
            self.on_close()
