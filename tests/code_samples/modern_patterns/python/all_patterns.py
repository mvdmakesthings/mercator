"""
Test fixture combining all modern Python patterns.

Comprehensive example demonstrating multiple modern patterns in a realistic codebase.
"""
import asyncio
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
import re


# DATACLASSES: 2 total

@dataclass
class User:
    """User dataclass with modern patterns."""
    user_id: int
    username: str
    email: str
    roles: List[str] = field(default_factory=list)


@dataclass
class QueryResult:
    """Query result container."""
    data: List[Dict[str, Any]]
    total: int
    page: int = 1


# ASYNC FUNCTIONS: 3 total

async def fetch_users(query: str) -> QueryResult:
    """Fetch users asynchronously with modern patterns."""
    # CONTEXT MANAGER: 1
    async with database_connection() as conn:
        # WALRUS OPERATOR: 1
        if (results := await conn.execute(query)):
            # LIST COMPREHENSION: 1
            users = [User(**row) for row in results]
            return QueryResult(data=users, total=len(users))
        return QueryResult(data=[], total=0)


async def process_batch(items: List[str]) -> List[Any]:
    """Process items with async and comprehensions."""
    # GENERATOR EXPRESSION: 1
    tasks = (fetch_item(item) for item in items)
    return await asyncio.gather(*tasks)


async def search_users(pattern: str, users: List[User]) -> List[User]:
    """Search users with pattern matching and async."""
    results = []
    for user in users:
        # PATTERN MATCHING: 1
        match user.roles:
            case ["admin", *rest]:
                results.append(user)
            case roles if "moderator" in roles:
                results.append(user)
            case _:
                pass
    return results


# REGULAR FUNCTIONS WITH MODERN PATTERNS: 4 total

def filter_users(users: List[User], min_id: int) -> List[User]:
    """Filter users with comprehensions and walrus."""
    # LIST COMPREHENSION: 1
    # WALRUS OPERATOR: 1
    return [u for u in users if (uid := u.user_id) >= min_id]


def categorize_users(users: List[User]) -> Dict[str, List[User]]:
    """Categorize users with dict comprehension."""
    categories = ["admin", "moderator", "user"]
    # DICT COMPREHENSION: 1
    return {
        cat: [u for u in users if cat in u.roles]
        for cat in categories
    }


def get_unique_roles(users: List[User]) -> set:
    """Extract unique roles with set comprehension."""
    # SET COMPREHENSION: 1
    return {role for user in users for role in user.roles}


def process_with_resources(filename: str) -> Optional[str]:
    """Process file with context manager and walrus."""
    # CONTEXT MANAGER: 1
    with open(filename) as f:
        # WALRUS OPERATOR: 1
        if (content := f.read()):
            # LIST COMPREHENSION: 1
            lines = [line.strip() for line in content.split("\n") if line]
            return "\n".join(lines)
    return None


def analyze_text(text: str) -> Dict[str, Any]:
    """Analyze text with pattern matching."""
    # PATTERN MATCHING: 1
    match text.strip():
        case "":
            return {"empty": True, "length": 0}
        case s if len(s) < 10:
            return {"short": True, "length": len(s)}
        case s if len(s) > 100:
            return {"long": True, "length": len(s)}
        case _:
            return {"medium": True, "length": len(text)}


def find_patterns(lines: List[str], pattern: str) -> List[str]:
    """Find patterns with walrus and comprehension."""
    # LIST COMPREHENSION with WALRUS OPERATOR: 1 + 1
    return [match.group(0) for line in lines if (match := re.search(pattern, line))]


# LEGACY FUNCTION FOR COMPARISON

def legacy_filter_users(users: List[User], min_id: int) -> List[User]:
    """Legacy filtering without modern patterns."""
    result = []
    for user in users:
        if user.user_id >= min_id:
            result.append(user)
    return result


# PATTERN COUNT SUMMARY:
# - Async functions: 3
# - Dataclasses: 2
# - Pattern matching: 3
# - Walrus operators: 5
# - Context managers: 2
# - List comprehensions: 5
# - Dict comprehensions: 1
# - Set comprehensions: 1
# - Generator expressions: 1
#
# Total modern patterns: 23
# Total functions: 10 (7 modern, 3 async)
# Modernization score: Should be high (>70)
