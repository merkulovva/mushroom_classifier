import joblib
from sklearn.preprocessing import OrdinalEncoder
import pandas as pd
from sklearn.model_selection import train_test_split, GridSearchCV
from sklearn.tree import DecisionTreeClassifier
from sklearn.preprocessing import LabelEncoder
from sklearn.metrics import classification_report, accuracy_score
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer


df = pd.read_csv("mushroom_dataset.csv")

print(f"\nРазмер датасета: {df.shape}")
print(f"\nРаспределение классов:\n{df['class'].value_counts()}")

X = df.drop('class', axis=1)
y = df['class']

numeric_features = ['cap_diameter_cm', 'stem_height_cm']
categorical_features = ['cap_shape', 'cap_color', 'hymenophore_type',
                        'hymenophore_color', 'stem_surface']
binary_features = ['ring_present']

preprocessor = ColumnTransformer(
    transformers=[
        ('num', 'passthrough', numeric_features),
        ('cat', Pipeline([
            ('imputer', SimpleImputer(strategy='constant', fill_value='missing')),
            ('encoder', LabelEncoder())
        ]), categorical_features),
        ('bin', 'passthrough', binary_features)
    ]
)

preprocessor = ColumnTransformer(
    transformers=[
        ('num', 'passthrough', numeric_features),
        ('cat', OrdinalEncoder(handle_unknown='use_encoded_value',
         unknown_value=-1), categorical_features),
        ('bin', 'passthrough', binary_features)
    ]
)

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)

print(f"\nРазмер обучающей выборки: {X_train.shape}")
print(f"Размер тестовой выборки: {X_test.shape}")

pipeline = Pipeline([
    ('preprocessor', preprocessor),
    ('classifier', DecisionTreeClassifier(random_state=42))
])

print("\n--- Обучение базовой модели ---")
pipeline.fit(X_train, y_train)

y_pred = pipeline.predict(X_test)

accuracy = accuracy_score(y_test, y_pred)
print(f"\nТочность базовой модели: {accuracy:.4f}")
print("\nClassification Report:")
print(classification_report(y_test, y_pred))

print("\n--- Настройка гиперпараметров ---")
param_grid = {
    'classifier__max_depth': [5, 10, 15, 20, None],
    'classifier__min_samples_split': [2, 5, 10],
    'classifier__min_samples_leaf': [1, 2, 4],
    'classifier__criterion': ['gini', 'entropy']
}

grid_search = GridSearchCV(
    pipeline, param_grid, cv=5, scoring='accuracy',
    n_jobs=-1, verbose=1
)
grid_search.fit(X_train, y_train)

print(f"\nЛучшие параметры: {grid_search.best_params_}")
print(f"Лучшая точность на кросс-валидации: {grid_search.best_score_:.4f}")

best_model = grid_search.best_estimator_
y_pred_best = best_model.predict(X_test)
accuracy_best = accuracy_score(y_test, y_pred_best)

print(f"\nТочность лучшей модели на тесте: {accuracy_best:.4f}")
print("\nClassification Report лучшей модели:")
print(classification_report(y_test, y_pred_best))

joblib.dump(best_model, 'mushroom_classifier.pkl')
print("\nМодель сохранена в файл 'mushroom_classifier.pkl'")
