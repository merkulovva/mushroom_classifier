import sqlite3
from contextlib import contextmanager


class Database:
    def __init__(self, db_path='mushrooms.db'):
        self.db_path = db_path
        self.init_database()

    @contextmanager
    def get_connection(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
            conn.commit()
        except Exception as e:
            conn.rollback()
            raise e
        finally:
            conn.close()

    def init_database(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute('''
                CREATE TABLE IF NOT EXISTS property_types (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL UNIQUE
                )
            ''')

            cursor.execute('''
                CREATE TABLE IF NOT EXISTS property (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL UNIQUE,
                    property_type_id INTEGER NOT NULL,
                    FOREIGN KEY (property_type_id) REFERENCES property_types(id)
                )
            ''')

            cursor.execute('''
                CREATE TABLE IF NOT EXISTS domain (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    property_id INTEGER NOT NULL,
                    min_value REAL NOT NULL,
                    max_value REAL NOT NULL,
                    FOREIGN KEY (property_id) REFERENCES property(id)
                )
            ''')

            cursor.execute('''
                CREATE TABLE IF NOT EXISTS possible_value (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    property_id INTEGER NOT NULL,
                    value TEXT NOT NULL,
                    FOREIGN KEY (property_id) REFERENCES property(id),
                    UNIQUE(property_id, value)
                )
            ''')

            cursor.execute('''
                CREATE TABLE IF NOT EXISTS mushrooms (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    name TEXT NOT NULL UNIQUE
                )
            ''')

            cursor.execute('''
                CREATE TABLE IF NOT EXISTS mushroom_property (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    mushroom_id INTEGER NOT NULL,
                    property_id INTEGER NOT NULL,
                    FOREIGN KEY (mushroom_id) REFERENCES mushrooms(id),
                    FOREIGN KEY (property_id) REFERENCES property(id),
                    UNIQUE(mushroom_id, property_id)
                )
            ''')

            cursor.execute('''
                CREATE TABLE IF NOT EXISTS property_value (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    mushroom_property_id INTEGER NOT NULL,
                    min_value REAL,
                    max_value REAL,
                    FOREIGN KEY (mushroom_property_id) REFERENCES mushroom_property(id)
                )
            ''')

            cursor.execute('''
                CREATE TABLE IF NOT EXISTS property_value_item (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    property_value_id INTEGER NOT NULL,
                    possible_value_id INTEGER NOT NULL,
                    FOREIGN KEY (property_value_id) REFERENCES property_value(id),
                    FOREIGN KEY (possible_value_id) REFERENCES possible_value(id),
                    UNIQUE(property_value_id, possible_value_id)
                )
            ''')

            cursor.execute(
                "INSERT OR IGNORE INTO property_types (name) VALUES ('real'), ('categorical'), ('binary')")

    def add_mushroom(self, name):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("INSERT INTO mushrooms (name) VALUES (?)", (name,))
            return cursor.lastrowid

    def get_mushrooms(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM mushrooms ORDER BY name")
            return cursor.fetchall()

    def delete_mushroom(self, mushroom_id):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                DELETE FROM property_value_item 
                WHERE property_value_id IN (
                    SELECT pv.id FROM property_value pv
                    JOIN mushroom_property mp ON pv.mushroom_property_id = mp.id
                    WHERE mp.mushroom_id = ?
                )
            """, (mushroom_id,))
            cursor.execute("""
                DELETE FROM property_value 
                WHERE mushroom_property_id IN (
                    SELECT id FROM mushroom_property WHERE mushroom_id = ?
                )
            """, (mushroom_id,))
            cursor.execute(
                "DELETE FROM mushroom_property WHERE mushroom_id = ?", (mushroom_id,))
            cursor.execute(
                "DELETE FROM mushrooms WHERE id = ?", (mushroom_id,))

    def add_property(self, name, property_type):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id FROM property_types WHERE name = ?", (property_type,))
            type_id = cursor.fetchone()[0]
            cursor.execute(
                "INSERT INTO property (name, property_type_id) VALUES (?, ?)", (name, type_id))
            return cursor.lastrowid

    def get_properties(self):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT p.id, p.name, p.en_name, pt.name as type_name 
                FROM property p
                JOIN property_types pt ON p.property_type_id = pt.id
                ORDER BY p.name
            """)
            return cursor.fetchall()

    def get_property_by_id(self, property_id):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT p.id, p.name, pt.name as type_name 
                FROM property p
                JOIN property_types pt ON p.property_type_id = pt.id
                WHERE p.id = ?
            """, (property_id,))
            return cursor.fetchone()

    def delete_property(self, property_id):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM property_value_item WHERE property_value_id IN (SELECT id FROM property_value WHERE mushroom_property_id IN (SELECT id FROM mushroom_property WHERE property_id = ?))", (property_id,))
            cursor.execute(
                "DELETE FROM property_value WHERE mushroom_property_id IN (SELECT id FROM mushroom_property WHERE property_id = ?)", (property_id,))
            cursor.execute(
                "DELETE FROM mushroom_property WHERE property_id = ?", (property_id,))
            cursor.execute(
                "DELETE FROM possible_value WHERE property_id = ?", (property_id,))
            cursor.execute(
                "DELETE FROM domain WHERE property_id = ?", (property_id,))
            cursor.execute("DELETE FROM property WHERE id = ?", (property_id,))

    def add_possible_value(self, property_id, value):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO possible_value (property_id, value) VALUES (?, ?)", (property_id, value))

    def get_possible_values(self, property_id):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM possible_value WHERE property_id = ? ORDER BY value", (property_id,))
            return cursor.fetchall()

    def delete_possible_value(self, value_id):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "DELETE FROM possible_value WHERE id = ?", (value_id,))

    def add_domain(self, property_id, min_val, max_val):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "DELETE FROM domain WHERE property_id = ?", (property_id,))
            cursor.execute("INSERT INTO domain (property_id, min_value, max_value) VALUES (?, ?, ?)",
                           (property_id, min_val, max_val))

    def get_domain(self, property_id):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM domain WHERE property_id = ?", (property_id,))
            return cursor.fetchone()

    def add_mushroom_property(self, mushroom_id, property_id):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("INSERT OR IGNORE INTO mushroom_property (mushroom_id, property_id) VALUES (?, ?)",
                           (mushroom_id, property_id))

    def remove_mushroom_property(self, mushroom_id, property_id):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM mushroom_property WHERE mushroom_id = ? AND property_id = ?",
                           (mushroom_id, property_id))

    def get_mushroom_properties(self, mushroom_id):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT p.id, p.name, pt.name as type_name
                FROM mushroom_property mp
                JOIN property p ON mp.property_id = p.id
                JOIN property_types pt ON p.property_type_id = pt.id
                WHERE mp.mushroom_id = ?
                ORDER BY p.name
            """, (mushroom_id,))
            return cursor.fetchall()

    def set_property_value_range(self, mushroom_id, property_id, min_val, max_val):
        with self.get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute("SELECT id FROM mushroom_property WHERE mushroom_id = ? AND property_id = ?",
                           (mushroom_id, property_id))
            mp = cursor.fetchone()
            if not mp:
                cursor.execute("INSERT INTO mushroom_property (mushroom_id, property_id) VALUES (?, ?)",
                               (mushroom_id, property_id))
                mp_id = cursor.lastrowid
            else:
                mp_id = mp['id']

            cursor.execute(
                "DELETE FROM property_value_item WHERE property_value_id IN (SELECT id FROM property_value WHERE mushroom_property_id = ?)", (mp_id,))
            cursor.execute(
                "DELETE FROM property_value WHERE mushroom_property_id = ?", (mp_id,))

            cursor.execute("""
                INSERT INTO property_value (mushroom_property_id, min_value, max_value) 
                VALUES (?, ?, ?)
            """, (mp_id, min_val, max_val))

    def set_property_value_categorical(self, mushroom_id, property_id, possible_value_ids):
        with self.get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute("SELECT id FROM mushroom_property WHERE mushroom_id = ? AND property_id = ?",
                           (mushroom_id, property_id))
            mp = cursor.fetchone()
            if not mp:
                cursor.execute("INSERT INTO mushroom_property (mushroom_id, property_id) VALUES (?, ?)",
                               (mushroom_id, property_id))
                mp_id = cursor.lastrowid
            else:
                mp_id = mp['id']

            cursor.execute(
                "DELETE FROM property_value_item WHERE property_value_id IN (SELECT id FROM property_value WHERE mushroom_property_id = ?)", (mp_id,))
            cursor.execute(
                "DELETE FROM property_value WHERE mushroom_property_id = ?", (mp_id,))

            cursor.execute(
                "INSERT INTO property_value (mushroom_property_id) VALUES (?)", (mp_id,))
            pv_id = cursor.lastrowid

            for pv_id_val in possible_value_ids:
                cursor.execute("INSERT INTO property_value_item (property_value_id, possible_value_id) VALUES (?, ?)",
                               (pv_id, pv_id_val))

    def set_property_value_binary(self, mushroom_id, property_id, value):
        with self.get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute("SELECT id FROM mushroom_property WHERE mushroom_id = ? AND property_id = ?",
                           (mushroom_id, property_id))
            mp = cursor.fetchone()
            if not mp:
                cursor.execute("INSERT INTO mushroom_property (mushroom_id, property_id) VALUES (?, ?)",
                               (mushroom_id, property_id))
                mp_id = cursor.lastrowid
            else:
                mp_id = mp['id']

            cursor.execute(
                "DELETE FROM property_value_item WHERE property_value_id IN (SELECT id FROM property_value WHERE mushroom_property_id = ?)", (mp_id,))
            cursor.execute(
                "DELETE FROM property_value WHERE mushroom_property_id = ?", (mp_id,))

            cursor.execute("""
                INSERT INTO property_value (mushroom_property_id, min_value, max_value) 
                VALUES (?, ?, ?)
            """, (mp_id, value, value))

    def get_property_value_range(self, mushroom_id, property_id):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT pv.min_value, pv.max_value
                FROM property_value pv
                JOIN mushroom_property mp ON pv.mushroom_property_id = mp.id
                WHERE mp.mushroom_id = ? AND mp.property_id = ?
            """, (mushroom_id, property_id))
            return cursor.fetchone()

    def get_property_value_categorical(self, mushroom_id, property_id):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT pv.id as pv_id
                FROM property_value pv
                JOIN mushroom_property mp ON pv.mushroom_property_id = mp.id
                WHERE mp.mushroom_id = ? AND mp.property_id = ?
            """, (mushroom_id, property_id))
            pv = cursor.fetchone()
            if pv:
                cursor.execute("""
                    SELECT pv_item.possible_value_id, pv_val.value
                    FROM property_value_item pv_item
                    JOIN possible_value pv_val ON pv_item.possible_value_id = pv_val.id
                    WHERE pv_item.property_value_id = ?
                    ORDER BY pv_val.value
                """, (pv['pv_id'],))
                return cursor.fetchall()
            return []

    def get_property_value_binary(self, mushroom_id, property_id):
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                SELECT pv.min_value
                FROM property_value pv
                JOIN mushroom_property mp ON pv.mushroom_property_id = mp.id
                WHERE mp.mushroom_id = ? AND mp.property_id = ?
            """, (mushroom_id, property_id))
            return cursor.fetchone()

    def check_knowledge_completeness(self):
        result = {
            'is_complete': True,
            'missing_domains': [],  # свойства без области определения
            'missing_possible_values': [],  # категориальные свойства без возможных значений
            'missing_mushroom_values': []  # виды грибов с незаполненными значениями
        }

        properties = self.get_properties()
        for prop in properties:
            if prop['type_name'] == 'real':
                domain = self.get_domain(prop['id'])
                if not domain:
                    result['is_complete'] = False
                    result['missing_domains'].append({
                        'property_id': prop['id'],
                        'property_name': prop['name']
                    })

        for prop in properties:
            if prop['type_name'] == 'categorical':
                possible_values = self.get_possible_values(prop['id'])
                if not possible_values:
                    result['is_complete'] = False
                    result['missing_possible_values'].append({
                        'property_id': prop['id'],
                        'property_name': prop['name']
                    })

        mushrooms = self.get_mushrooms()
        for mushroom in mushrooms:
            mushroom_id = mushroom['id']
            mushroom_name = mushroom['name']

            mushroom_props = self.get_mushroom_properties(mushroom_id)

            for prop in mushroom_props:
                prop_id = prop['id']
                prop_name = prop['name']
                prop_type = prop['type_name']

                if prop_type == 'real':
                    val = self.get_property_value_range(mushroom_id, prop_id)
                    if not val or val['min_value'] is None or val['max_value'] is None:
                        result['is_complete'] = False
                        result['missing_mushroom_values'].append({
                            'mushroom_name': mushroom_name,
                            'property_name': prop_name,
                            'property_type': prop_type
                        })

                elif prop_type == 'categorical':
                    vals = self.get_property_value_categorical(
                        mushroom_id, prop_id)
                    if not vals:
                        result['is_complete'] = False
                        result['missing_mushroom_values'].append({
                            'mushroom_name': mushroom_name,
                            'property_name': prop_name,
                            'property_type': prop_type
                        })

                elif prop_type == 'binary':
                    val = self.get_property_value_binary(mushroom_id, prop_id)
                    if not val or val['min_value'] is None:
                        result['is_complete'] = False
                        result['missing_mushroom_values'].append({
                            'mushroom_name': mushroom_name,
                            'property_name': prop_name,
                            'property_type': prop_type
                        })

        return result
