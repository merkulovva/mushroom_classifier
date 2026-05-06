import numpy as np
import joblib
import os
from typing import List, Dict, Any, Tuple


class AIClassifier:
    def __init__(self, db, model_path='mushroom_classifier.pkl'):
        self.db = db
        self.model_path = model_path
        self.model = None
        self.label_encoders = {}
        self.feature_names = []
        self.classes = []
        self.is_trained = False
        self.russian_to_english = {}
        self.numeric_features = []
        self.categorical_features = []

    def _load_name_mapping(self):
        properties = self.db.get_properties()
        for prop in properties:
            try:
                en_name = prop['en_name'] if 'en_name' in prop.keys() else None
                if en_name:
                    self.russian_to_english[prop['name']] = en_name
            except (KeyError, IndexError):
                pass

    def load_model(self):
        if not os.path.exists(self.model_path):
            print(f"Файл модели {self.model_path} не найден!")
            return False

        try:
            saved_data = joblib.load(self.model_path)

            if isinstance(saved_data, dict):
                self.model = saved_data.get('model')
                self.label_encoders = saved_data.get('label_encoders', {})
                self.feature_names = saved_data.get('feature_names', [])
                self.classes = saved_data.get('classes', [])
                self.numeric_features = saved_data.get('numeric_features', [])
                self.categorical_features = saved_data.get('categorical_features', [])

                if 'russian_to_english' in saved_data:
                    self.russian_to_english = saved_data['russian_to_english']
            else:
                self.model = saved_data
                if hasattr(self.model, 'classes_'):
                    self.classes = list(self.model.classes_)
                if hasattr(self.model, 'feature_names_in_'):
                    self.feature_names = list(self.model.feature_names_in_)
                self._determine_feature_types()

            if self.model is None:
                print("Ошибка: модель не загружена")
                return False

            if not self.feature_names:
                self._load_feature_names_from_db()
                self._determine_feature_types()

            if not self.classes and hasattr(self.model, 'classes_'):
                self.classes = list(self.model.classes_)

            self.is_trained = True
            print(f"Модель успешно загружена из {self.model_path}")
            print(f"Признаки: {self.feature_names}")
            print(f"Классы: {self.classes}")
            return True

        except Exception as e:
            print(f"Ошибка загрузки модели: {e}")
            import traceback
            traceback.print_exc()
            return False

    def _determine_feature_types(self):
        numeric_patterns = ['diameter', 'height', 'cm', 'size', 'length', 'width', 'weight']
        
        self.numeric_features = []
        self.categorical_features = []
        
        for feature in self.feature_names:
            feature_lower = feature.lower()
            if any(pattern in feature_lower for pattern in numeric_patterns):
                self.numeric_features.append(feature)
            else:
                self.categorical_features.append(feature)

    def _load_feature_names_from_db(self):
        properties = self.db.get_properties()
        self.feature_names = []
        for prop in properties:
            try:
                eng_name = prop['en_name'] if 'en_name' in prop.keys() else None
                if eng_name:
                    self.feature_names.append(eng_name)
                else:
                    self.feature_names.append(prop['name'])
            except (KeyError, IndexError):
                self.feature_names.append(prop['name'])

    def _get_english_feature_name(self, prop_id: int, prop_name: str) -> str:
        if not self.russian_to_english:
            self._load_name_mapping()

        properties = self.db.get_properties()
        for prop in properties:
            if prop['id'] == prop_id:
                try:
                    en_name = prop['en_name'] if 'en_name' in prop.keys() else None
                    if en_name:
                        return en_name
                except (KeyError, IndexError):
                    pass
                break

        if prop_name in self.russian_to_english:
            return self.russian_to_english[prop_name]

        return prop_name

    def _prepare_features(self, feature_dict: Dict[str, Any]) -> np.ndarray:
        feature_vector = []
        
        for feature in self.feature_names:
            if feature in feature_dict and feature_dict[feature] is not None and feature_dict[feature] != "":
                value = feature_dict[feature]
            else:
                value = None
            
            if feature in self.categorical_features:
                # Категориальный признак
                if value is None:
                    encoded_value = 0
                else:
                    str_value = str(value)
                    if feature in self.label_encoders:
                        le = self.label_encoders[feature]
                        try:
                            encoded_value = le.transform([str_value])[0]
                        except (ValueError, KeyError):
                            encoded_value = 0
                    else:
                        encoded_value = hash(str_value) % 1000
                feature_vector.append(float(encoded_value))
            
            else:  # Числовой признак
                if value is None:
                    feature_vector.append(0.0)
                else:
                    try:
                        feature_vector.append(float(value))
                    except (ValueError, TypeError):
                        feature_vector.append(0.0)
        
        result = np.array(feature_vector, dtype=np.float64).reshape(1, -1)
        return result

    def predict(self, input_data: Dict[int, Any]) -> Tuple[str, float]:
        if not self.is_trained or self.model is None:
            raise Exception("Модель не загружена. Выполните load_model() сначала.")

        all_properties = self.db.get_properties()
        prop_dict = {p['id']: p for p in all_properties}

        feature_dict = {}
        for prop_id, value in input_data.items():
            if prop_id in prop_dict:
                prop_info = prop_dict[prop_id]
                try:
                    eng_name = prop_info['en_name'] if 'en_name' in prop_info.keys() else None
                    if eng_name:
                        feature_key = eng_name
                    else:
                        feature_key = prop_info['name']
                except (KeyError, IndexError):
                    feature_key = prop_info['name']
                feature_dict[feature_key] = value

        X_pred = self._prepare_features(feature_dict)
        
        prediction = self.model.predict(X_pred)[0]
        
        probability = 1.0
        if hasattr(self.model, 'predict_proba'):
            try:
                probabilities = self.model.predict_proba(X_pred)[0]
                class_list = list(self.model.classes_)
                if prediction in class_list:
                    idx = class_list.index(prediction)
                    probability = probabilities[idx]
            except Exception as e:
                print(f"Ошибка получения вероятности: {e}")

        return prediction, probability

    def predict_from_candidates(self, candidates: List[str], input_data: Dict[int, Any]) -> Tuple[str, float]:
        if not self.is_trained or self.model is None:
            raise Exception("Модель не загружена. Выполните load_model() сначала.")

        all_properties = self.db.get_properties()
        prop_dict = {p['id']: p for p in all_properties}

        feature_dict = {}
        for prop_id, value in input_data.items():
            if prop_id in prop_dict:
                prop_info = prop_dict[prop_id]
                try:
                    eng_name = prop_info['en_name'] if 'en_name' in prop_info.keys() else None
                    if eng_name:
                        feature_key = eng_name
                    else:
                        feature_key = prop_info['name']
                except (KeyError, IndexError):
                    feature_key = prop_info['name']
                feature_dict[feature_key] = value

        X_pred = self._prepare_features(feature_dict)

        if not candidates:
            return None, 0.0

        if hasattr(self.model, 'predict_proba'):
            try:
                probabilities = self.model.predict_proba(X_pred)[0]
                class_list = list(self.model.classes_)
                
                candidate_probs = []
                for i, class_name in enumerate(class_list):
                    if class_name in candidates:
                        candidate_probs.append((class_name, probabilities[i]))
                
                if not candidate_probs:
                    return candidates[0], 1.0
                
                best_class, best_prob = max(candidate_probs, key=lambda x: x[1])
                return best_class, best_prob
            except Exception as e:
                print(f"Ошибка в predict_from_candidates: {e}")
                return candidates[0], 1.0
        else:
            prediction = self.model.predict(X_pred)[0]
            if prediction in candidates:
                return prediction, 1.0
            else:
                return candidates[0], 1.0

    def should_use_ai(self, matched_mushrooms: List[str]) -> bool:
        return len(matched_mushrooms) >= 2