#!/usr/bin/env python3
#pylint: disable=all
"""
Comprehensive Python sample module for testing code analysis toolkit.

This module demonstrates various Python features, patterns, and edge cases
to ensure thorough testing of the analyzer.
"""

import os
import sys
import json
import time
import logging
import re
import functools
import asyncio
from typing import (
    List, Dict, Tuple, Set, Optional, Union, Any, 
    TypeVar, Generic, Callable, Iterator, Coroutine
)
from dataclasses import dataclass, field
from abc import ABC, abstractmethod
from enum import Enum, auto
from contextlib import contextmanager
from collections import defaultdict, Counter, namedtuple

# Define type variables for generics
T = TypeVar('T')
S = TypeVar('S', bound='Serializable')

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Constants
MAX_RETRIES = 3
DEFAULT_TIMEOUT = 30.0
API_BASE_URL = "https://api.example.com/v1"


class Status(Enum):
    """Status enum for tracking processing state."""
    PENDING = auto()
    PROCESSING = auto()
    COMPLETED = auto()
    FAILED = auto()

    def __str__(self) -> str:
        return self.name.lower()


# Base ABC class for service interfaces
class Serializable(ABC):
    """Abstract base class for objects that can be serialized to dict/JSON."""
    
    @abstractmethod
    def to_dict(self) -> Dict[str, Any]:
        """Convert the object to a dictionary representation."""
        pass
    
    @classmethod
    @abstractmethod
    def from_dict(cls: type[S], data: Dict[str, Any]) -> S:
        """Create an instance from a dictionary representation."""
        pass
    
    def to_json(self) -> str:
        """Convert the object to a JSON string."""
        return json.dumps(self.to_dict())


@dataclass
class Address(Serializable):
    """Data class representing a physical address."""
    street: str
    city: str
    state: str
    zip_code: str
    country: str = "USA"
    is_primary: bool = True
    
    def formatted(self) -> str:
        """Return a formatted address string."""
        return f"{self.street}, {self.city}, {self.state} {self.zip_code}"
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert address to dictionary."""
        return {
            "street": self.street,
            "city": self.city,
            "state": self.state,
            "zip_code": self.zip_code,
            "country": self.country,
            "is_primary": self.is_primary
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Address':
        """Create an Address from a dictionary."""
        return cls(
            street=data["street"],
            city=data["city"],
            state=data["state"],
            zip_code=data["zip_code"],
            country=data.get("country", "USA"),
            is_primary=data.get("is_primary", True)
        )


class ValidationError(Exception):
    """Custom exception for validation errors."""
    def __init__(self, field: str, message: str):
        self.field = field
        self.message = message
        super().__init__(f"Validation error for {field}: {message}")


class Person(Serializable):
    """
    Class representing a person with various attributes and methods.
    
    This class demonstrates complex class design with properties, 
    validation, and method overloading.
    """
    
    def __init__(
        self, 
        first_name: str,
        last_name: str,
        age: int,
        email: Optional[str] = None,
        addresses: Optional[List[Address]] = None
    ):
        """Initialize a new Person instance with validation."""
        self.first_name = first_name
        self.last_name = last_name
        self._age = None
        self.age = age  # Use the property setter for validation
        self.email = email
        self.addresses = addresses or []
        self._created_at = time.time()
        
    @property
    def age(self) -> int:
        """Get the person's age."""
        return self._age
    
    @age.setter
    def age(self, value: int) -> None:
        """Set the person's age with validation."""
        if not isinstance(value, int):
            raise TypeError("Age must be an integer")
        if value < 0 or value > 120:
            raise ValidationError("age", "Age must be between 0 and 120")
        self._age = value
    
    @property
    def full_name(self) -> str:
        """Get the person's full name."""
        return f"{self.first_name} {self.last_name}"
    
    @property
    def primary_address(self) -> Optional[Address]:
        """Get the person's primary address."""
        for address in self.addresses:
            if address.is_primary:
                return address
        return None if not self.addresses else self.addresses[0]
    
    def add_address(self, address: Address) -> None:
        """Add an address to the person's addresses."""
        if address.is_primary:
            # Make sure only one address is primary
            for addr in self.addresses:
                if addr.is_primary:
                    addr.is_primary = False
        self.addresses.append(address)
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert person to dictionary."""
        return {
            "first_name": self.first_name,
            "last_name": self.last_name,
            "age": self.age,
            "email": self.email,
            "addresses": [addr.to_dict() for addr in self.addresses],
            "created_at": self._created_at
        }
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Person':
        """Create a Person from a dictionary."""
        addresses = [
            Address.from_dict(addr_data) 
            for addr_data in data.get("addresses", [])
        ]
        
        person = cls(
            first_name=data["first_name"],
            last_name=data["last_name"],
            age=data["age"],
            email=data.get("email"),
            addresses=addresses
        )
        
        if "created_at" in data:
            person._created_at = data["created_at"]
        
        return person
    
    def __eq__(self, other) -> bool:
        """Compare two Person instances for equality."""
        if not isinstance(other, Person):
            return False
        return (
            self.first_name == other.first_name and
            self.last_name == other.last_name and
            self.age == other.age and
            self.email == other.email
        )
    
    def __repr__(self) -> str:
        """Return a string representation of the Person."""
        return f"Person({self.full_name}, {self.age})"


class Employee(Person):
    """
    Class representing an employee, extending the Person class.
    
    This demonstrates inheritance, method overriding, and super() usage.
    """
    
    def __init__(
        self,
        first_name: str,
        last_name: str,
        age: int,
        employee_id: str,
        department: str,
        salary: float,
        email: Optional[str] = None,
        addresses: Optional[List[Address]] = None
    ):
        """Initialize a new Employee instance."""
        super().__init__(first_name, last_name, age, email, addresses)
        self.employee_id = employee_id
        self.department = department
        self._salary = salary
        self._hire_date = time.time()
    
    @property
    def salary(self) -> float:
        """Get the employee's salary."""
        return self._salary
    
    @salary.setter
    def salary(self, value: float) -> None:
        """Set the employee's salary with validation."""
        if not isinstance(value, (int, float)):
            raise TypeError("Salary must be a number")
        if value < 0:
            raise ValidationError("salary", "Salary cannot be negative")
        self._salary = float(value)
    
    def give_raise(self, amount: float) -> None:
        """Give the employee a raise."""
        self.salary += amount
    
    def to_dict(self) -> Dict[str, Any]:
        """Convert employee to dictionary, extending the person dictionary."""
        data = super().to_dict()
        data.update({
            "employee_id": self.employee_id,
            "department": self.department,
            "salary": self.salary,
            "hire_date": self._hire_date
        })
        return data
    
    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> 'Employee':
        """Create an Employee from a dictionary."""
        addresses = [
            Address.from_dict(addr_data) 
            for addr_data in data.get("addresses", [])
        ]
        
        employee = cls(
            first_name=data["first_name"],
            last_name=data["last_name"],
            age=data["age"],
            employee_id=data["employee_id"],
            department=data["department"],
            salary=data["salary"],
            email=data.get("email"),
            addresses=addresses
        )
        
        if "created_at" in data:
            employee._created_at = data["created_at"]
        
        if "hire_date" in data:
            employee._hire_date = data["hire_date"]
        
        return employee


class PersonRegistry:
    """
    A registry of people with various query capabilities.
    
    This class demonstrates singleton pattern, complex algorithms, 
    and generator functions.
    """
    
    _instance = None
    
    def __new__(cls):
        """Implement singleton pattern."""
        if cls._instance is None:
            cls._instance = super(PersonRegistry, cls).__new__(cls)
            cls._instance._people = []
        return cls._instance
    
    def add_person(self, person: Person) -> None:
        """Add a person to the registry."""
        self._people.append(person)
    
    def find_by_name(self, name: str) -> List[Person]:
        """Find people by name (first or last)."""
        name = name.lower()
        return [
            p for p in self._people
            if name in p.first_name.lower() or name in p.last_name.lower()
        ]
    
    def find_by_age_range(self, min_age: int, max_age: int) -> List[Person]:
        """Find people within an age range."""
        return [
            p for p in self._people
            if min_age <= p.age <= max_age
        ]
    
    def iter_by_age(self) -> Iterator[Person]:
        """Iterator that yields people sorted by age."""
        for person in sorted(self._people, key=lambda p: p.age):
            yield person
    
    def age_distribution(self) -> Dict[int, int]:
        """Count people by age."""
        result = defaultdict(int)
        for person in self._people:
            result[person.age] += 1
        return dict(result)
    
    def complex_algorithm(self) -> Dict[str, Any]:
        """
        A complex algorithm with high cyclomatic complexity.
        
        This method is intentionally complex to test analysis tools.
        """
        result = {
            "total": len(self._people),
            "demographics": {},
            "age_stats": {},
            "name_stats": {}
        }
        
        if not self._people:
            return result
        
        # Age statistics
        ages = [p.age for p in self._people]
        result["age_stats"]["min"] = min(ages)
        result["age_stats"]["max"] = max(ages)
        result["age_stats"]["average"] = sum(ages) / len(ages)
        
        # Name statistics
        result["name_stats"]["first_names"] = Counter(p.first_name for p in self._people)
        result["name_stats"]["last_names"] = Counter(p.last_name for p in self._people)
        
        # Complex demographics calculations with nested conditions
        demographics = {}
        
        for person in self._people:
            age_group = None
            if person.age < 18:
                age_group = "minor"
            elif person.age < 25:
                age_group = "young_adult"
            elif person.age < 40:
                age_group = "adult"
            elif person.age < 65:
                age_group = "middle_aged"
            else:
                age_group = "senior"
            
            demographics.setdefault(age_group, {"count": 0, "avg_age": 0, "people": []})
            demographics[age_group]["count"] += 1
            
            # Running average calculation
            group = demographics[age_group]
            group["avg_age"] = (
                (group["avg_age"] * (group["count"] - 1) + person.age) / 
                group["count"]
            )
            group["people"].append(person.full_name)
            
            # More nested conditions
            if hasattr(person, "department") and isinstance(person, Employee):
                demographics.setdefault("employees", {})
                demographics["employees"].setdefault(person.department, [])
                demographics["employees"][person.department].append(person.employee_id)
                
                if person.salary > 100000:
                    demographics.setdefault("high_earners", [])
                    demographics["high_earners"].append(person.employee_id)
        
        result["demographics"] = demographics
        return result


class DataProcessor(Generic[T]):
    """
    Generic class for processing data.
    
    This demonstrates generics, decorators, and context managers.
    """
    
    def __init__(self, name: str, max_retries: int = MAX_RETRIES):
        """Initialize the processor."""
        self.name = name
        self.max_retries = max_retries
        self._processed_items = 0
        self._processing_times = []
    
    @property
    def avg_processing_time(self) -> Optional[float]:
        """Get the average processing time."""
        if not self._processing_times:
            return None
        return sum(self._processing_times) / len(self._processing_times)
    
    @staticmethod
    def validate_item(item: T) -> bool:
        """Validate an item before processing."""
        return item is not None
    
    @contextmanager
    def processing_context(self) -> Iterator[None]:
        """Context manager for timing operations."""
        start_time = time.time()
        try:
            yield
        finally:
            end_time = time.time()
            processing_time = end_time - start_time
            self._processing_times.append(processing_time)
            logger.debug(f"Operation took {processing_time:.2f} seconds")
    
    def process_item(self, item: T) -> Optional[Any]:
        """Process a single item with retry logic."""
        if not self.validate_item(item):
            logger.warning(f"Invalid item: {item}")
            return None
        
        for attempt in range(1, self.max_retries + 1):
            try:
                with self.processing_context():
                    result = self._do_process(item)
                    self._processed_items += 1
                    return result
            except Exception as e:
                logger.warning(f"Processing attempt {attempt} failed: {e}")
                if attempt == self.max_retries:
                    logger.error(f"Failed to process item after {self.max_retries} attempts")
                    return None
                time.sleep(0.1 * attempt)  # Exponential backoff
    
    def _do_process(self, item: T) -> Any:
        """Internal processing method to be overridden by subclasses."""
        return item
    
    def batch_process(self, items: List[T]) -> List[Any]:
        """Process a batch of items and return results."""
        results = []
        for item in items:
            result = self.process_item(item)
            results.append(result)
        return results


# Decorator for logging function calls
def log_call(func: Callable) -> Callable:
    """Decorator that logs function calls."""
    @functools.wraps(func)
    def wrapper(*args, **kwargs):
        logger.debug(f"Calling {func.__name__} with {len(args)} args and {len(kwargs)} kwargs")
        try:
            result = func(*args, **kwargs)
            return result
        except Exception as e:
            logger.error(f"Error in {func.__name__}: {e}")
            raise
    return wrapper


@dataclass
class DataAnalysisResult:
    """Data class for storing analysis results."""
    data_set: str
    metrics: Dict[str, float]
    timestamp: float = field(default_factory=time.time)
    status: Status = Status.COMPLETED
    
    def is_valid(self) -> bool:
        """Check if the analysis result is valid."""
        return self.status == Status.COMPLETED and bool(self.metrics)


class PersonProcessor(DataProcessor[Person]):
    """
    Specialized data processor for Person objects.
    
    This demonstrates inheritance with generics.
    """
    
    @staticmethod
    def validate_item(person: Person) -> bool:
        """Validate a person before processing."""
        return (
            isinstance(person, Person) and
            person.age >= 18 and
            bool(person.email)
        )
    
    def _do_process(self, person: Person) -> Dict[str, Any]:
        """Process a person and return attributes."""
        # Simulate complex processing
        if person.age < 18:
            raise ValidationError("age", "Must be at least 18 years old")
        
        result = {
            "id": id(person),
            "full_name": person.full_name,
            "age": person.age,
            "email": person.email
        }
        
        # Add address information if available
        if person.primary_address:
            result["address"] = person.primary_address.formatted()
        
        # Additional processing for employees
        if isinstance(person, Employee):
            result["is_employee"] = True
            result["employee_id"] = person.employee_id
            result["department"] = person.department
            result["salary_range"] = self._get_salary_range(person.salary)
        else:
            result["is_employee"] = False
        
        return result
    
    @staticmethod
    def _get_salary_range(salary: float) -> str:
        """Categorize salary into a range."""
        if salary < 30000:
            return "low"
        elif salary < 80000:
            return "medium"
        elif salary < 150000:
            return "high"
        else:
            return "very_high"


# Async functions for demonstrating async/await patterns
async def fetch_person_data(person_id: str) -> Dict[str, Any]:
    """Simulate fetching person data from an API."""
    await asyncio.sleep(0.2)  # Simulate network delay
    
    # Simulate data based on ID to make it deterministic for testing
    return {
        "first_name": f"User{person_id[:2]}",
        "last_name": f"Test{person_id[-2:]}",
        "age": (int(person_id, 16) % 50) + 20,
        "email": f"user{person_id}@example.com"
    }


async def process_multiple_people(ids: List[str]) -> List[Dict[str, Any]]:
    """Process multiple people in parallel using asyncio."""
    # Create tasks for each person ID
    tasks = [fetch_person_data(person_id) for person_id in ids]
    
    # Wait for all tasks to complete
    results = await asyncio.gather(*tasks)
    
    # Process the results
    processed_results = []
    for result in results:
        try:
            # Create a Person object from the data
            person = Person(
                first_name=result["first_name"],
                last_name=result["last_name"],
                age=result["age"],
                email=result["email"]
            )
            
            # Add to the results
            processed_results.append({
                "person": person,
                "valid": True,
                "full_name": person.full_name
            })
        except (KeyError, ValidationError) as e:
            # Handle errors
            processed_results.append({
                "person": None,
                "valid": False,
                "error": str(e)
            })
    
    return processed_results


# Main function to demonstrate usage
def main() -> None:
    """Main function demonstrating usage of the module."""
    # Create some sample data
    address1 = Address(
        street="123 Main St",
        city="Anytown",
        state="CA",
        zip_code="12345"
    )
    
    address2 = Address(
        street="456 Oak Ave",
        city="Othertown",
        state="NY",
        zip_code="67890",
        is_primary=False
    )
    
    person1 = Person(
        first_name="John",
        last_name="Doe",
        age=30,
        email="john.doe@example.com",
        addresses=[address1]
    )
    
    person2 = Person(
        first_name="Jane",
        last_name="Smith",
        age=25,
        email="jane.smith@example.com",
        addresses=[address2, address1]
    )
    
    employee1 = Employee(
        first_name="Bob",
        last_name="Johnson",
        age=40,
        employee_id="EMP001",
        department="Engineering",
        salary=85000,
        addresses=[address1]
    )
    
    # Add to registry
    registry = PersonRegistry()
    registry.add_person(person1)
    registry.add_person(person2)
    registry.add_person(employee1)
    
    # Process the data
    processor = PersonProcessor("PersonProcessor", max_retries=2)
    
    results = processor.batch_process([person1, person2, employee1])
    for result in results:
        logger.info(f"Processed result: {result}")
    
    # Analyze the data
    analysis = registry.complex_algorithm()
    logger.info(f"Analysis result: {json.dumps(analysis, indent=2)}")
    
    # Demonstrate async functions
    async def run_async_demo():
        ids = ["abc123", "def456", "ghi789"]
        results = await process_multiple_people(ids)
        for result in results:
            if result["valid"]:
                logger.info(f"Async processed: {result['full_name']}")
            else:
                logger.warning(f"Async error: {result['error']}")
    
    # Run the async demo in a proper event loop
    asyncio.run(run_async_demo())


def example_function():
    return 42

def another_function():
    return 'hello'


if __name__ == "__main__":
    main()
