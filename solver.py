from typing import Dict, Any
from database import Database
from models import ClassificationResult


class Solver:
    def __init__(self, db: Database):
        self.db = db

    def classify(self, input_data: Dict[int, Any]) -> ClassificationResult:
        mushrooms = self.db.get_mushrooms()
        matched = []
        rejected = []

        for mushroom in mushrooms:
            mushroom_id = mushroom['id']
            mushroom_name = mushroom['name']
            is_match = True
            rejection_reasons = []

            mushroom_props = self.db.get_mushroom_properties(mushroom_id)
            mushroom_prop_ids = [p['id'] for p in mushroom_props]

            for prop_id, input_val in input_data.items():
                if prop_id not in mushroom_prop_ids:
                    continue

                prop_info = self.db.get_property_by_id(prop_id)
                if not prop_info:
                    continue

                prop_name = prop_info['name']
                prop_type = prop_info['type_name']

                if prop_type == 'real':
                    expected = self.db.get_property_value_range(
                        mushroom_id, prop_id)
                    if expected and expected['min_value'] is not None and expected['max_value'] is not None:
                        if input_val < expected['min_value'] or input_val > expected['max_value']:
                            is_match = False
                            rejection_reasons.append((
                                mushroom_name,
                                prop_name,
                                input_val,
                                f"[{expected['min_value']}, {expected['max_value']}]"
                            ))
                            break

                elif prop_type == 'categorical':
                    expected_values = self.db.get_property_value_categorical(
                        mushroom_id, prop_id)
                    expected_set = {v['value'] for v in expected_values}

                    if input_val not in expected_set:
                        is_match = False
                        rejection_reasons.append((
                            mushroom_name,
                            prop_name,
                            input_val,
                            f"{list(expected_set)}"
                        ))
                        break

                elif prop_type == 'binary':
                    expected = self.db.get_property_value_binary(
                        mushroom_id, prop_id)
                    if expected and expected['min_value'] is not None:
                        if input_val != expected['min_value']:
                            is_match = False
                            rejection_reasons.append((
                                mushroom_name,
                                prop_name,
                                int(input_val),
                                int(expected['min_value'])
                            ))
                            break

            if is_match:
                matched.append(mushroom_name)
            else:
                rejected.extend(rejection_reasons)

        return ClassificationResult(
            matched_mushrooms=matched,
            rejected_mushrooms=rejected,
            is_defined=len(matched) > 0
        )
