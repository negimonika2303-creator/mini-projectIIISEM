import tkinter as tk
from tkinter import ttk, messagebox
import sqlite3

# ==========================================
# RECIPEBOOK PRO
# Python + Tkinter + SQLite
# ==========================================

DB_NAME = "recipebook_pro_recipeorganizer.db"

BG = "#FFF8F1"
CARD = "#FFFFFF"
BROWN = "#70452F"
ACCENT = "#C07850"
TEXT = "#342820"
MUTED = "#806F63"
LIGHT = "#F0E2D5"


# ==========================================
# DATABASE CONNECTION
# ==========================================

def get_connection():
    return sqlite3.connect(DB_NAME)


# ==========================================
# 15 DEFAULT RECIPES
# ==========================================

recipes_data = [

    ("Poha", "Breakfast",
     "2 cups poha\n1 onion\nPeanuts\nTurmeric\nSalt\nLemon",
     "1. Wash poha gently.\n2. Cook onion and peanuts.\n3. Add turmeric and salt.\n4. Add poha and mix.\n5. Serve hot.",
     20),

    ("Vegetable Sandwich", "Breakfast",
     "4 bread slices\n1 cucumber\n1 tomato\nButter\nCheese",
     "1. Apply butter on bread.\n2. Add cucumber and tomato.\n3. Add cheese.\n4. Cover with another slice.\n5. Serve fresh.",
     15),

    ("Paneer Masala", "Lunch",
     "200g paneer\n2 tomatoes\n1 onion\nGinger garlic paste\nSpices",
     "1. Chop onion and tomatoes.\n2. Cook onion in a pan.\n3. Add tomatoes and spices.\n4. Add paneer.\n5. Cook and serve.",
     35),

    ("Vegetable Pulao", "Dinner",
     "1 cup rice\nMixed vegetables\nWhole spices\nSalt\nWater",
     "1. Wash rice.\n2. Cook spices and vegetables.\n3. Add rice and water.\n4. Cover and cook.\n5. Serve hot.",
     30),

    ("Chocolate Cake", "Snacks",
     "1 cup flour\nCocoa powder\nSugar\nMilk\nOil\nBaking powder",
     "1. Mix flour and cocoa powder.\n2. Add sugar and baking powder.\n3. Add milk and oil.\n4. Prepare batter.\n5. Bake until ready.",
     40),

    ("Masala Dosa", "Breakfast",
     "Dosa batter\nPotatoes\nOnion\nMustard seeds\nSpices",
     "1. Prepare potato masala.\n2. Spread dosa batter on a pan.\n3. Add potato filling.\n4. Cook until crispy.\n5. Serve with chutney.",
     30),

    ("Veg Momos", "Snacks",
     "Flour\nCabbage\nCarrot\nOnion\nSalt",
     "1. Prepare dough.\n2. Chop vegetables.\n3. Prepare filling.\n4. Fill and shape momos.\n5. Steam until cooked.",
     35),

    ("Chole Bhature", "Lunch",
     "Chickpeas\nFlour\nOnion\nTomatoes\nSpices",
     "1. Boil chickpeas.\n2. Prepare onion tomato gravy.\n3. Add chickpeas and spices.\n4. Prepare bhature dough.\n5. Cook and serve.",
     45),

    ("Aloo Paratha", "Breakfast",
     "Wheat flour\nBoiled potatoes\nGreen chilli\nCoriander\nSalt",
     "1. Prepare wheat dough.\n2. Mash boiled potatoes.\n3. Add spices.\n4. Fill dough with potato mixture.\n5. Roll and cook.",
     25),

    ("White Sauce Pasta", "Dinner",
     "Pasta\nMilk\nButter\nFlour\nCheese\nVegetables",
     "1. Boil pasta.\n2. Prepare white sauce.\n3. Add vegetables.\n4. Add boiled pasta.\n5. Mix and serve.",
     30),

    ("Veg Manchurian", "Snacks",
     "Cabbage\nCarrot\nCornflour\nOnion\nSoy sauce",
     "1. Prepare vegetable mixture.\n2. Make small balls.\n3. Cook the balls.\n4. Prepare Manchurian sauce.\n5. Mix and serve.",
     35),

    ("Spring Rolls", "Snacks",
     "Spring roll sheets\nCabbage\nCarrot\nCapsicum\nSauces",
     "1. Chop vegetables.\n2. Prepare vegetable filling.\n3. Fill the sheets.\n4. Roll properly.\n5. Cook until crispy.",
     25),

    ("Gulab Jamun", "Snacks",
     "Milk powder\nFlour\nMilk\nSugar\nCardamom",
     "1. Prepare soft dough.\n2. Make small balls.\n3. Cook until golden.\n4. Prepare sugar syrup.\n5. Soak balls in syrup.",
     40),

    ("Cold Coffee", "Snacks",
     "Milk\nCoffee powder\nSugar\nIce cubes\nChocolate syrup",
     "1. Add milk to a blender.\n2. Add coffee and sugar.\n3. Add ice cubes.\n4. Blend until smooth.\n5. Serve chilled.",
     10),

    ("Pizza", "Dinner",
     "Pizza base\nPizza sauce\nCapsicum\nOnion\nCheese\nOregano",
     "1. Spread pizza sauce.\n2. Add vegetables.\n3. Add cheese.\n4. Sprinkle oregano.\n5. Bake until cheese melts.",
     30)
]


# ==========================================
# DATABASE SETUP
# ==========================================

def setup_database():

    with get_connection() as conn:

        conn.execute("""
            CREATE TABLE IF NOT EXISTS recipes(

                id INTEGER PRIMARY KEY AUTOINCREMENT,

                name TEXT NOT NULL,

                category TEXT NOT NULL,

                ingredients TEXT NOT NULL,

                instructions TEXT NOT NULL,

                prep_time INTEGER NOT NULL

            )
        """)

        # Keep all stored recipes within the four approved food categories.
        # Older versions used Dessert and Drinks; these are now grouped under Snacks.
        conn.execute("""
            UPDATE recipes
            SET category = CASE
                WHEN category IN ('Dessert', 'Drinks', 'Other') THEN 'Snacks'
                WHEN category NOT IN ('Breakfast', 'Lunch', 'Snacks', 'Dinner') THEN 'Snacks'
                ELSE category
            END
        """)

        # Insert missing default recipes
        existing = {
            row[0] for row in conn.execute(
                "SELECT name FROM recipes"
            ).fetchall()
        }

        for recipe in recipes_data:

            if recipe[0] not in existing:

                conn.execute("""
                    INSERT INTO recipes
                    (name, category, ingredients,
                     instructions, prep_time)

                    VALUES (?, ?, ?, ?, ?)
                """, recipe)


# ==========================================
# MAIN APPLICATION
# ==========================================

class RecipeBookPro:

    def __init__(self, root):

        self.root = root

        self.root.title("RecipeBook Pro - Kitchen Companion")

        self.root.geometry("1200x750")

        self.root.minsize(950, 600)

        try:
            self.root.state("zoomed")
        except tk.TclError:
            pass

        self.selected_id = None

        self.search_var = tk.StringVar()

        self.build_layout()

        self.show_home()

    # ======================================
    # MAIN LAYOUT
    # ======================================

    def build_layout(self):

        self.root.configure(bg=BG)

        # Header

        header = tk.Frame(
            self.root,
            bg=BROWN,
            height=80
        )

        header.pack(fill="x")

        header.pack_propagate(False)

        tk.Label(
            header,
            text="🍲  RecipeBook Pro Recipe Organizer",
            bg=BROWN,
            fg="white",
            font=("Arial", 24, "bold")
        ).pack(side="left", padx=25, pady=15)

        tk.Label(
            header,
            text="SAVE  •  SEARCH  •  COOK  •  ENJOY",
            bg=BROWN,
            fg="#F8E8DC",
            font=("Arial", 11)
        ).pack(side="right", padx=25)

        # Body

        body = tk.Frame(
            self.root,
            bg=BG
        )

        body.pack(fill="both", expand=True)

        # Sidebar

        sidebar = tk.Frame(
            body,
            bg=LIGHT,
            width=220
        )

        sidebar.pack(side="left", fill="y")

        sidebar.pack_propagate(False)

        tk.Label(
            sidebar,
            text="MAIN MENU",
            bg=LIGHT,
            fg=MUTED,
            font=("Arial", 11, "bold")
        ).pack(anchor="w", padx=20, pady=(25, 15))

        menu = [

            ("⌂   Home", self.show_home),

            ("＋   Add Recipe", self.show_add),

            ("▤   View Recipes", self.show_recipes),

            ("⌕   Search Recipes", self.focus_search)

        ]

        for text, command in menu:

            tk.Button(
                sidebar,
                text=text,
                command=command,
                bg=LIGHT,
                fg=TEXT,
                activebackground="#E2CBBB",
                relief="flat",
                anchor="w",
                font=("Arial", 12),
                padx=20,
                pady=14
            ).pack(fill="x")

        tk.Frame(
            sidebar,
            bg="#D9C4B3",
            height=1
        ).pack(fill="x", padx=18, pady=15)

        tk.Label(
            sidebar,
            text="QUICK SEARCH",
            bg=LIGHT,
            fg=MUTED,
            font=("Arial", 10, "bold")
        ).pack(anchor="w", padx=20, pady=8)

        self.search_entry = tk.Entry(
            sidebar,
            textvariable=self.search_var,
            font=("Arial", 11),
            relief="flat"
        )

        self.search_entry.pack(
            fill="x",
            padx=15,
            ipady=10
        )

        self.search_entry.bind(
            "<Return>",
            lambda event: self.search_recipes()
        )

        tk.Button(
            sidebar,
            text="Search →",
            command=self.search_recipes,
            bg=ACCENT,
            fg="white",
            relief="flat",
            pady=10
        ).pack(fill="x", padx=15, pady=8)

        tk.Button(
            sidebar,
            text="↻  Show All Recipes",
            command=self.show_recipes,
            bg=LIGHT,
            fg=TEXT,
            relief="flat",
            anchor="w",
            padx=20,
            pady=12
        ).pack(fill="x")

        tk.Button(
            sidebar,
            text="✕  Exit",
            command=self.close_app,
            bg=LIGHT,
            fg="#A9473D",
            relief="flat",
            anchor="w",
            padx=20,
            pady=12
        ).pack(side="bottom", fill="x", pady=15)

        # Main Content

        self.content = tk.Frame(
            body,
            bg=BG
        )

        self.content.pack(
            side="right",
            fill="both",
            expand=True,
            padx=25,
            pady=22
        )

        # Status Bar

        self.status = tk.Label(
            self.root,
            text="Welcome to RecipeBook Pro",
            bg=LIGHT,
            fg=MUTED,
            anchor="w",
            padx=15,
            pady=7
        )

        self.status.pack(fill="x", side="bottom")

    # ======================================
    # COMMON FUNCTIONS
    # ======================================

    def clear_content(self):

        for widget in self.content.winfo_children():

            widget.destroy()

    def page_title(self, title, subtitle=""):

        tk.Label(
            self.content,
            text=title,
            bg=BG,
            fg=BROWN,
            font=("Arial", 23, "bold")
        ).pack(anchor="w")

        if subtitle:

            tk.Label(
                self.content,
                text=subtitle,
                bg=BG,
                fg=MUTED,
                font=("Arial", 10)
            ).pack(anchor="w", pady=(5, 15))

    # ======================================
    # STATISTICS CARD
    # ======================================

    def stat_card(self, parent, label, value, column, command=None):

        card = tk.Frame(
            parent,
            bg=CARD,
            padx=20,
            pady=18,
            highlightthickness=1,
            highlightbackground="#EAD9CC",
            cursor="hand2" if command else "arrow"
        )

        card.grid(
            row=0,
            column=column,
            sticky="ew",
            padx=7
        )

        parent.columnconfigure(
            column,
            weight=1
        )

        label_widget = tk.Label(
            card,
            text=label,
            bg=CARD,
            fg=MUTED,
            font=("Arial", 10, "bold"),
            cursor="hand2" if command else "arrow"
        )
        label_widget.pack(anchor="w")

        value_widget = tk.Label(
            card,
            text=value,
            bg=CARD,
            fg=ACCENT,
            font=("Arial", 23, "bold"),
            cursor="hand2" if command else "arrow"
        )
        value_widget.pack(anchor="w", pady=5)

        # Make the complete CATEGORIES box clickable.
        if command:
            for widget in (card, label_widget, value_widget):
                widget.bind("<Button-1>", lambda event: command())

    # ======================================
    # HOME PAGE
    # ======================================

    def show_home(self):

        self.clear_content()

        self.page_title(
            "Welcome to RecipeBook Pro!",
            "Your personal kitchen companion."
        )

        # Welcome Banner

        banner = tk.Frame(
            self.content,
            bg=BROWN,
            padx=30,
            pady=30
        )

        banner.pack(fill="x", pady=12)

        tk.Label(
            banner,
            text="COOK SOMETHING DELICIOUS!",
            bg=BROWN,
            fg="white",
            font=("Arial", 24, "bold")
        ).pack(anchor="w")

        tk.Label(
            banner,
            text="Discover recipes, save your favourites and enjoy cooking.",
            bg=BROWN,
            fg="#F8E8DC",
            font=("Arial", 12)
        ).pack(anchor="w", pady=8)

        tk.Button(
            banner,
            text="＋  Add New Recipe",
            command=self.show_add,
            bg=ACCENT,
            fg="white",
            relief="flat",
            padx=20,
            pady=11,
            font=("Arial", 11, "bold")
        ).pack(anchor="w", pady=10)

        # Statistics

        with get_connection() as conn:

            total = conn.execute(
                "SELECT COUNT(*) FROM recipes"
            ).fetchone()[0]

            categories = conn.execute(
                "SELECT COUNT(DISTINCT category) FROM recipes"
            ).fetchone()[0]

        stats = tk.Frame(
            self.content,
            bg=BG
        )

        stats.pack(fill="x", pady=12)

        self.stat_card(
            stats,
            "TOTAL RECIPES",
            str(total),
            0
        )

        self.stat_card(
            stats,
            "CATEGORIES",
            str(categories),
            1,
            command=self.show_categories
        )

        self.stat_card(
            stats,
            "DATABASE",
            "ACTIVE",
            2
        )

        # Quick Actions

        tk.Label(
            self.content,
            text="Explore Your Kitchen",
            bg=BG,
            fg=BROWN,
            font=("Arial", 17, "bold")
        ).pack(anchor="w", pady=12)

        actions = tk.Frame(
            self.content,
            bg=BG
        )

        actions.pack(anchor="w")

        tk.Button(
            actions,
            text="▤  View Recipes",
            command=self.show_recipes,
            bg=ACCENT,
            fg="white",
            relief="flat",
            padx=20,
            pady=12
        ).pack(side="left", padx=5)

        tk.Button(
            actions,
            text="⌕  Search Recipes",
            command=self.focus_search,
            bg="#EAD9CC",
            fg=BROWN,
            relief="flat",
            padx=20,
            pady=12
        ).pack(side="left", padx=5)

        # Recently Added

        tk.Label(
            self.content,
            text="Recently Added Recipes",
            bg=BG,
            fg=BROWN,
            font=("Arial", 17, "bold")
        ).pack(anchor="w", pady=(20, 10))

        recent = tk.Frame(
            self.content,
            bg=CARD,
            padx=18,
            pady=12
        )

        recent.pack(fill="x")

        with get_connection() as conn:

            rows = conn.execute("""
                SELECT id, name, category, prep_time
                FROM recipes
                ORDER BY id DESC
                LIMIT 5
            """).fetchall()

        for rid, name, category, minutes in rows:

            row = tk.Frame(
                recent,
                bg=CARD
            )

            row.pack(fill="x", pady=6)

            tk.Label(
                row,
                text=f"🍲  {name}",
                bg=CARD,
                fg=TEXT,
                font=("Arial", 11, "bold")
            ).pack(side="left")

            tk.Label(
                row,
                text=f"{category}  •  {minutes} min",
                bg=CARD,
                fg=MUTED
            ).pack(side="right")

    # ======================================
    # OPEN CATEGORY LIST FROM THE HOME PAGE
    # ======================================

    def show_categories(self):

        self.clear_content()
        self.page_title(
            "Recipe Categories",
            "Choose a category to view its recipes."
        )

        tk.Button(
            self.content,
            text="← Back to Home",
            command=self.show_home,
            bg="#EAD9CC",
            fg=BROWN,
            relief="flat",
            padx=16,
            pady=9
        ).pack(anchor="w", pady=(0, 18))

        category_frame = tk.Frame(self.content, bg=BG)
        category_frame.pack(fill="x", pady=8)

        category_items = [
            ("🍳  BREAKFAST", "Breakfast"),
            ("🍛  LUNCH", "Lunch"),
            ("🥪  SNACKS", "Snacks"),
            ("🍽️  DINNER", "Dinner")
        ]

        for index, (label, category_name) in enumerate(category_items):
            with get_connection() as conn:
                count = conn.execute(
                    "SELECT COUNT(*) FROM recipes WHERE category=?",
                    (category_name,)
                ).fetchone()[0]

            category_button = tk.Button(
                category_frame,
                text=f"{label}\n{count} Recipe(s)\nClick to View",
                command=lambda value=category_name: self.show_category(value),
                bg=CARD,
                fg=BROWN,
                activebackground=LIGHT,
                activeforeground=BROWN,
                relief="raised",
                bd=1,
                font=("Arial", 12, "bold"),
                padx=18,
                pady=22,
                cursor="hand2"
            )
            category_button.grid(
                row=index // 2,
                column=index % 2,
                sticky="nsew",
                padx=8,
                pady=8
            )
            category_frame.columnconfigure(index % 2, weight=1)

    # ======================================
    # FILTER RECIPES BY SELECTED CATEGORY
    # ======================================

    def show_category(self, category_name):

        self.search_var.set("")

        with get_connection() as conn:
            rows = conn.execute("""
                SELECT id, name, category, ingredients, instructions, prep_time
                FROM recipes
                WHERE category=?
                ORDER BY name COLLATE NOCASE
            """, (category_name,)).fetchall()

        self.show_recipes(rows, f"{category_name} Recipes")

        if not rows:
            self.status.config(text=f"No {category_name.lower()} recipes found.")

    # ======================================
    # ADD RECIPE
    # ======================================

    def show_add(self):

        self.show_form("Add New Recipe")

    # ======================================
    # ADD / EDIT FORM
    # ======================================

    def show_form(self, title, recipe=None):

        self.clear_content()

        self.page_title(
            title,
            "Fill in the recipe details. All fields are required."
        )

        self.selected_id = recipe[0] if recipe else None

        form = tk.Frame(
            self.content,
            bg=CARD,
            padx=22,
            pady=18,
            highlightthickness=1,
            highlightbackground="#EAD9CC"
        )

        form.pack(fill="both", expand=True)

        form.columnconfigure(1, weight=1)

        self.form_name = tk.StringVar(
            value=recipe[1] if recipe else ""
        )

        self.form_category = tk.StringVar(
            value=recipe[2] if recipe else "Breakfast"
        )

        self.form_time = tk.StringVar(
            value=str(recipe[5]) if recipe else ""
        )

        def add_label(text, row):

            tk.Label(
                form,
                text=text,
                bg=CARD,
                fg=TEXT,
                font=("Arial", 10, "bold")
            ).grid(
                row=row,
                column=0,
                sticky="nw",
                padx=(0, 15),
                pady=9
            )

        add_label("Recipe Name *", 0)

        tk.Entry(
            form,
            textvariable=self.form_name,
            font=("Arial", 11)
        ).grid(
            row=0,
            column=1,
            sticky="ew",
            pady=7
        )

        add_label("Category *", 1)

        ttk.Combobox(
            form,
            textvariable=self.form_category,
            values=[
                "Breakfast",
                "Lunch",
                "Snacks",
                "Dinner"
            ],
            state="readonly"
        ).grid(
            row=1,
            column=1,
            sticky="ew",
            pady=7
        )

        add_label("Preparation Time (Minutes) *", 2)

        tk.Entry(
            form,
            textvariable=self.form_time,
            font=("Arial", 11)
        ).grid(
            row=2,
            column=1,
            sticky="ew",
            pady=7
        )

        add_label("Ingredients *", 3)

        self.form_ingredients = tk.Text(
            form,
            height=5,
            font=("Arial", 10),
            wrap="word"
        )

        self.form_ingredients.grid(
            row=3,
            column=1,
            sticky="ew",
            pady=7
        )

        add_label("Cooking Instructions *", 4)

        self.form_instructions = tk.Text(
            form,
            height=6,
            font=("Arial", 10),
            wrap="word"
        )

        self.form_instructions.grid(
            row=4,
            column=1,
            sticky="ew",
            pady=7
        )

        if recipe:

            self.form_ingredients.insert(
                "1.0",
                recipe[3]
            )

            self.form_instructions.insert(
                "1.0",
                recipe[4]
            )

        buttons = tk.Frame(
            form,
            bg=CARD
        )

        buttons.grid(
            row=5,
            column=0,
            columnspan=2,
            sticky="w",
            pady=15
        )

        save_text = (
            "Add Recipe"
            if recipe is None
            else "Save Update"
        )

        tk.Button(
            buttons,
            text=save_text,
            command=self.save_recipe,
            bg=ACCENT,
            fg="white",
            relief="flat",
            padx=18,
            pady=10
        ).pack(side="left", padx=5)

        tk.Button(
            buttons,
            text="Clear Form",
            command=self.clear_form,
            bg="#EAD9CC",
            fg=BROWN,
            relief="flat",
            padx=18,
            pady=10
        ).pack(side="left", padx=5)

        tk.Button(
            buttons,
            text="Cancel",
            command=self.show_recipes,
            bg="#F1EEEE",
            fg=TEXT,
            relief="flat",
            padx=18,
            pady=10
        ).pack(side="left", padx=5)

    # ======================================
    # CLEAR FORM
    # ======================================

    def clear_form(self):

        self.form_name.set("")

        self.form_category.set("Breakfast")

        self.form_time.set("")

        self.form_ingredients.delete(
            "1.0",
            "end"
        )

        self.form_instructions.delete(
            "1.0",
            "end"
        )

    # ======================================
    # SAVE / UPDATE RECIPE
    # ======================================

    def save_recipe(self):

        name = self.form_name.get().strip()

        category = self.form_category.get().strip()

        ingredients = self.form_ingredients.get(
            "1.0",
            "end"
        ).strip()

        instructions = self.form_instructions.get(
            "1.0",
            "end"
        ).strip()

        time_text = self.form_time.get().strip()

        if not all([
            name,
            category,
            ingredients,
            instructions,
            time_text
        ]):

            messagebox.showwarning(
                "Missing Details",
                "Please fill in all required fields."
            )

            return

        try:

            minutes = int(time_text)

            if minutes <= 0:

                raise ValueError

        except ValueError:

            messagebox.showwarning(
                "Invalid Time",
                "Enter a positive whole number."
            )

            return

        try:

            with get_connection() as conn:

                if self.selected_id is None:

                    conn.execute("""
                        INSERT INTO recipes
                        (name, category, ingredients,
                         instructions, prep_time)

                        VALUES (?, ?, ?, ?, ?)
                    """, (
                        name,
                        category,
                        ingredients,
                        instructions,
                        minutes
                    ))

                    message = "Recipe added successfully!"

                else:

                    conn.execute("""
                        UPDATE recipes

                        SET name=?,
                            category=?,
                            ingredients=?,
                            instructions=?,
                            prep_time=?

                        WHERE id=?
                    """, (
                        name,
                        category,
                        ingredients,
                        instructions,
                        minutes,
                        self.selected_id
                    ))

                    message = "Recipe updated successfully!"

            messagebox.showinfo(
                "RecipeBook Pro",
                message
            )

            self.status.config(text=message)

            self.show_recipes()

        except sqlite3.Error as e:

            messagebox.showerror(
                "Database Error",
                str(e)
            )

    # ======================================
    # VIEW ALL RECIPES
    # ======================================

    def show_recipes(self, rows=None, heading="All Recipes"):

        self.clear_content()

        self.page_title(
            heading,
            "Select a recipe to view, edit or delete."
        )

        if rows is None:

            with get_connection() as conn:

                rows = conn.execute("""
                    SELECT id, name, category,
                    ingredients, instructions, prep_time

                    FROM recipes

                    ORDER BY name COLLATE NOCASE
                """).fetchall()

        table_frame = tk.Frame(
            self.content,
            bg=CARD,
            padx=10,
            pady=10
        )

        table_frame.pack(
            fill="both",
            expand=True
        )

        columns = (
            "id",
            "name",
            "category",
            "time"
        )

        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=15
        )

        self.tree.heading(
            "id",
            text="Recipe ID"
        )

        self.tree.heading(
            "name",
            text="Recipe Name"
        )

        self.tree.heading(
            "category",
            text="Category"
        )

        self.tree.heading(
            "time",
            text="Preparation Time"
        )

        self.tree.column("id", width=90)

        self.tree.column("name", width=280)

        self.tree.column("category", width=180)

        self.tree.column("time", width=160)

        scrollbar = ttk.Scrollbar(
            table_frame,
            orient="vertical",
            command=self.tree.yview
        )

        self.tree.configure(
            yscrollcommand=scrollbar.set
        )

        self.tree.pack(
            side="left",
            fill="both",
            expand=True
        )

        scrollbar.pack(
            side="right",
            fill="y"
        )

        for row in rows:

            self.tree.insert(
                "",
                "end",
                values=(
                    row[0],
                    row[1],
                    row[2],
                    str(row[5]) + " min"
                )
            )

        controls = tk.Frame(
            self.content,
            bg=BG
        )

        controls.pack(fill="x", pady=12)

        tk.Button(
            controls,
            text="View Details",
            command=self.view_selected,
            bg=ACCENT,
            fg="white",
            relief="flat",
            padx=15,
            pady=10
        ).pack(side="left", padx=5)

        tk.Button(
            controls,
            text="Edit / Update",
            command=self.edit_selected,
            bg="#EAD9CC",
            fg=BROWN,
            relief="flat",
            padx=15,
            pady=10
        ).pack(side="left", padx=5)

        tk.Button(
            controls,
            text="Delete Recipe",
            command=self.delete_selected,
            bg="#A9473D",
            fg="white",
            relief="flat",
            padx=15,
            pady=10
        ).pack(side="left", padx=5)

        tk.Button(
            controls,
            text="Clear Search",
            command=self.clear_search,
            bg="#F1EEEE",
            fg=TEXT,
            relief="flat",
            padx=15,
            pady=10
        ).pack(side="left", padx=5)

        self.status.config(
            text=f"{len(rows)} recipe(s) displayed."
        )

    # ======================================
    # GET SELECTED RECIPE
    # ======================================

    def get_selected_recipe(self):

        selection = self.tree.selection()

        if not selection:

            messagebox.showwarning(
                "Select Recipe",
                "Please select a recipe first."
            )

            return None

        recipe_id = self.tree.item(
            selection[0],
            "values"
        )[0]

        with get_connection() as conn:

            recipe = conn.execute("""
                SELECT id, name, category,
                ingredients, instructions, prep_time

                FROM recipes

                WHERE id=?
            """, (recipe_id,)).fetchone()

        return recipe

    # ======================================
    # VIEW RECIPE DETAILS
    # ======================================

    def view_selected(self):

        recipe = self.get_selected_recipe()

        if recipe:

            self.show_details(recipe)

    def show_details(self, recipe):

        self.clear_content()

        self.page_title(
            recipe[1],
            f"Recipe ID: {recipe[0]}  •  "
            f"{recipe[2]}  •  {recipe[5]} Minutes"
        )

        panel = tk.Frame(
            self.content,
            bg=CARD,
            padx=25,
            pady=22,
            highlightthickness=1,
            highlightbackground="#EAD9CC"
        )

        panel.pack(
            fill="both",
            expand=True
        )

        tk.Label(
            panel,
            text="🥕 INGREDIENTS",
            bg=CARD,
            fg=ACCENT,
            font=("Arial", 13, "bold")
        ).pack(anchor="w")

        tk.Label(
            panel,
            text=recipe[3],
            bg=CARD,
            fg=TEXT,
            justify="left",
            anchor="w",
            font=("Arial", 11),
            wraplength=850
        ).pack(
            fill="x",
            anchor="w",
            pady=(8, 20)
        )

        tk.Label(
            panel,
            text="👩‍🍳 COOKING INSTRUCTIONS",
            bg=CARD,
            fg=ACCENT,
            font=("Arial", 13, "bold")
        ).pack(anchor="w")

        tk.Label(
            panel,
            text=recipe[4],
            bg=CARD,
            fg=TEXT,
            justify="left",
            anchor="w",
            font=("Arial", 11),
            wraplength=850
        ).pack(
            fill="x",
            anchor="w",
            pady=(8, 20)
        )

        tk.Label(
            panel,
            text=f"⏱ Preparation Time: {recipe[5]} Minutes",
            bg=CARD,
            fg=BROWN,
            font=("Arial", 11, "bold")
        ).pack(anchor="w", pady=8)

        buttons = tk.Frame(
            panel,
            bg=CARD
        )

        buttons.pack(anchor="w", pady=15)

        tk.Button(
            buttons,
            text="Edit / Update",
            command=lambda: self.show_form(
                "Edit Recipe",
                recipe
            ),
            bg=ACCENT,
            fg="white",
            relief="flat",
            padx=15,
            pady=10
        ).pack(side="left", padx=5)

        tk.Button(
            buttons,
            text="Delete Recipe",
            command=lambda: self.delete_by_id(
                recipe[0]
            ),
            bg="#A9473D",
            fg="white",
            relief="flat",
            padx=15,
            pady=10
        ).pack(side="left", padx=5)

        tk.Button(
            buttons,
            text="Back to Recipes",
            command=self.show_recipes,
            bg="#EAD9CC",
            fg=BROWN,
            relief="flat",
            padx=15,
            pady=10
        ).pack(side="left", padx=5)

    # ======================================
    # EDIT RECIPE
    # ======================================

    def edit_selected(self):

        recipe = self.get_selected_recipe()

        if recipe:

            self.show_form(
                "Edit / Update Recipe",
                recipe
            )

    # ======================================
    # DELETE RECIPE
    # ======================================

    def delete_selected(self):

        recipe = self.get_selected_recipe()

        if recipe:

            self.delete_by_id(recipe[0])

    def delete_by_id(self, recipe_id):

        confirm = messagebox.askyesno(
            "Confirm Delete",
            "Are you sure you want to delete this recipe?"
        )

        if not confirm:

            return

        with get_connection() as conn:

            conn.execute(
                "DELETE FROM recipes WHERE id=?",
                (recipe_id,)
            )

        messagebox.showinfo(
            "RecipeBook Pro",
            "Recipe deleted successfully!"
        )

        self.show_recipes()

    # ======================================
    # SEARCH RECIPE
    # ======================================

    def search_recipes(self):

        query = self.search_var.get().strip()

        if not query:

            self.show_recipes()

            return

        with get_connection() as conn:

            rows = conn.execute("""
                SELECT id, name, category,
                ingredients, instructions, prep_time

                FROM recipes

                WHERE CAST(id AS TEXT)=?
                OR name LIKE ?
                OR category LIKE ?

                ORDER BY name COLLATE NOCASE

            """, (
                query,
                f"%{query}%",
                f"%{query}%"
            )).fetchall()

        self.show_recipes(
            rows,
            f"Search Results: {query}"
        )

        if not rows:

            self.status.config(
                text="No recipes found."
            )

    # ======================================
    # CLEAR SEARCH
    # ======================================

    def clear_search(self):

        self.search_var.set("")

        self.show_recipes()

    # ======================================
    # FOCUS SEARCH
    # ======================================

    def focus_search(self):

        self.search_entry.focus_set()

        self.search_entry.select_range(
            0,
            tk.END
        )

    # ======================================
    # EXIT APPLICATION
    # ======================================

    def close_app(self):

        confirm = messagebox.askyesno(
            "Exit RecipeBook Pro",
            "Do you want to close the application?"
        )

        if confirm:

            self.root.destroy()


# ==========================================
# START APPLICATION
# ==========================================

if __name__ == "__main__":

    setup_database()

    root = tk.Tk()

    app = RecipeBookPro(root)

    root.mainloop()
