"""
Test fixture for dataclass detection.

Contains various dataclass patterns to validate detection.
"""
from dataclasses import dataclass, field
from typing import List, Optional


# Simple dataclass
@dataclass
class Person:
    """A simple person dataclass."""
    name: str
    age: int


# Dataclass with defaults
@dataclass
class Product:
    """Product with default values."""
    name: str
    price: float = 0.0
    in_stock: bool = True


# Dataclass with field()
@dataclass
class Order:
    """Order with complex fields."""
    order_id: int
    items: List[str] = field(default_factory=list)
    total: float = 0.0


# Frozen dataclass
@dataclass(frozen=True)
class Config:
    """Immutable configuration."""
    host: str
    port: int
    debug: bool = False


# Dataclass with post-init
@dataclass
class Temperature:
    """Temperature with validation."""
    celsius: float

    def __post_init__(self):
        if self.celsius < -273.15:
            raise ValueError("Temperature below absolute zero")


# Regular class for contrast
class RegularClass:
    """Regular class without @dataclass."""

    def __init__(self, value: str):
        self.value = value


# Dataclass with inheritance
@dataclass
class Employee(Person):
    """Employee extends Person."""
    employee_id: int
    department: str


# Total dataclasses: 6
# Total regular classes: 1
