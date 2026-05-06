import pandas as pd
import random


mushroom_classes = {
    "Шампиньон": {
        "diameter": (5.0, 12.0),
        "height": (5.0, 10.0),
        "cap_shape": ["Выпуклая", "Плоская"],
        "cap_color": ["Белый"],
        "ring": 1,
        "hymenophore_type": ["Пластинчатый"],
        "hymenophore_color": ["Розовый", "Коричневый"],
        "stem_surface": ["Гладкая"]
    },
    "Лисичка": {
        "diameter": (1.0, 8.0),
        "height": (3.0, 7.0),
        "cap_shape": ["Вогнутая"],
        "cap_color": ["Жёлтый", "Оранжевый"],
        "ring": 0,
        "hymenophore_type": ["Складчатый"],
        "hymenophore_color": ["Жёлтый"],
        "stem_surface": ["Гладкая"]
    },
    "Подберезовик": {
        "diameter": (5.0, 18.0),
        "height": (8.0, 20.0),
        "cap_shape": ["Выпуклая"],
        "cap_color": ["Коричневый"],
        "ring": 0,
        "hymenophore_type": ["Губчатый"],
        "hymenophore_color": ["Белый", "Кремовый"],
        "stem_surface": ["Волокнистая"]
    },
    "Мухомор": {
        "diameter": (8.0, 25.0),
        "height": (10.0, 25.0),
        "cap_shape": ["Выпуклая", "Плоская"],
        "cap_color": ["Красный"],
        "ring": 1,
        "hymenophore_type": ["Пластинчатый"],
        "hymenophore_color": ["Белый"],
        "stem_surface": ["Чешуйчатая"]
    },
    "Опенок": {
        "diameter": (3.0, 10.0),
        "height": (4.0, 12.0),
        "cap_shape": ["Коническая", "Выпуклая"],
        "cap_color": ["Кремовый"],
        "ring": 1,
        "hymenophore_type": ["Пластинчатый"],
        "hymenophore_color": ["Жёлтый"],
        "stem_surface": ["Чешуйчатая"]
    },
    "Бледная поганка": {
        "diameter": (5.0, 15.0),
        "height": (8.0, 16.0),
        "cap_shape": ["Выпуклая", "Плоская"],
        "cap_color": ["Белый", "Кремовый"],
        "ring": 1,
        "hymenophore_type": ["Пластинчатый"],
        "hymenophore_color": ["Белый"],
        "stem_surface": ["Гладкая", "Волокнистая"]
    },
    "Маслёнок": {
        "diameter": (4.0, 12.0),
        "height": (4.0, 11.0),
        "cap_shape": ["Выпуклая"],
        "cap_color": ["Коричневый", "Жёлтый"],
        "ring": 0,
        "hymenophore_type": ["Губчатый"],
        "hymenophore_color": ["Жёлтый", "Кремовый"],
        "stem_surface": ["Гладкая"]
    }
}

num_per_class = 300 // len(mushroom_classes)
remainder = 300 % len(mushroom_classes)

data = []

for class_name, params in mushroom_classes.items():
    n = num_per_class + (1 if remainder > 0 else 0)
    remainder -= 1

    for _ in range(n):
        diameter = round(random.uniform(*params["diameter"]), 1)
        height = round(random.uniform(*params["height"]), 1)
        cap_shape = random.choice(params["cap_shape"])
        cap_color = random.choice(params["cap_color"])
        ring = params["ring"]
        hymenophore_type = random.choice(params["hymenophore_type"])
        hymenophore_color = random.choice(params["hymenophore_color"])
        stem_surface = random.choice(params["stem_surface"])

        data.append([
            class_name, diameter, height, cap_shape, cap_color,
            ring, hymenophore_type, hymenophore_color, stem_surface
        ])

columns = [
    "class", "cap_diameter_cm", "stem_height_cm", "cap_shape",
    "cap_color", "ring_present", "hymenophore_type",
    "hymenophore_color", "stem_surface"
]

df = pd.DataFrame(data, columns=columns)
df = df.sample(frac=1, random_state=42).reset_index(drop=True)
df.to_csv("mushroom_dataset.csv", index=False, encoding="utf-8")
