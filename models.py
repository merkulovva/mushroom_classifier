from dataclasses import dataclass
from typing import List, Union


@dataclass
class PropertyType:
    REAL = 'real'
    CATEGORICAL = 'categorical'
    BINARY = 'binary'


@dataclass
class Property:
    id: int
    name: str
    type: str


@dataclass
class Mushroom:
    id: int
    name: str


@dataclass
class PropertyValue:
    property_id: int
    value: Union[float, List[str], bool]


@dataclass
class ClassificationResult:
    matched_mushrooms: List[str]
    rejected_mushrooms: List[tuple]
    is_defined: bool
