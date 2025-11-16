"""
Test fixture for loop variable handling.

This module tests that loop variables (i, j, k) are NOT penalized
when used in appropriate contexts (for loops, while loops, comprehensions).

These single-letter names should be ALLOWED in loops as they are conventional.
"""


class MatrixProcessor:
    """Process 2D matrices with nested loops."""

    def sum_matrix(self, matrix):
        """Sum all elements in a 2D matrix using i, j."""
        total = 0
        for i in range(len(matrix)):
            for j in range(len(matrix[i])):
                total += matrix[i][j]
        return total

    def transpose_matrix(self, matrix):
        """Transpose matrix using i, j indices."""
        rows = len(matrix)
        cols = len(matrix[0])
        transposed = [[0 for i in range(rows)] for j in range(cols)]

        for i in range(rows):
            for j in range(cols):
                transposed[j][i] = matrix[i][j]

        return transposed

    def multiply_matrices(self, matrix_a, matrix_b):
        """Multiply two matrices using i, j, k."""
        rows_a = len(matrix_a)
        cols_a = len(matrix_a[0])
        cols_b = len(matrix_b[0])

        result = [[0 for j in range(cols_b)] for i in range(rows_a)]

        for i in range(rows_a):
            for j in range(cols_b):
                for k in range(cols_a):
                    result[i][j] += matrix_a[i][k] * matrix_b[k][j]

        return result


def process_nested_lists(data_lists):
    """Process nested lists with conventional loop variables."""
    processed = []
    for i in range(len(data_lists)):
        row = []
        for j in range(len(data_lists[i])):
            value = data_lists[i][j] * 2
            row.append(value)
        processed.append(row)
    return processed


def calculate_sum_while_loop(numbers):
    """Calculate sum using while loop with i."""
    total = 0
    i = 0
    while i < len(numbers):
        total += numbers[i]
        i += 1
    return total


def find_pairs(numbers):
    """Find all pairs of numbers using i, j."""
    pairs = []
    for i in range(len(numbers)):
        for j in range(i + 1, len(numbers)):
            pairs.append((numbers[i], numbers[j]))
    return pairs


def enumerate_with_index(items):
    """Use enumerate but also manual index."""
    results = []
    for i, item in enumerate(items):
        results.append(f"Item {i}: {item}")
    return results


def bubble_sort(numbers):
    """Bubble sort using i, j for indices."""
    n = len(numbers)
    arr = numbers.copy()

    for i in range(n):
        for j in range(0, n - i - 1):
            if arr[j] > arr[j + 1]:
                arr[j], arr[j + 1] = arr[j + 1], arr[j]

    return arr


def list_comprehension_with_indices(matrix):
    """List comprehensions with i, j."""
    # Flatten matrix
    flattened = [matrix[i][j] for i in range(len(matrix)) for j in range(len(matrix[i]))]

    # Double nested comprehension
    doubled = [[matrix[i][j] * 2 for j in range(len(matrix[i]))] for i in range(len(matrix))]

    return flattened, doubled


def count_up_to(limit):
    """Simple counting loop with i."""
    count = 0
    for i in range(limit):
        count += i
    return count


def triple_nested_loop(cube_data):
    """3D data structure with i, j, k."""
    total = 0
    for i in range(len(cube_data)):
        for j in range(len(cube_data[i])):
            for k in range(len(cube_data[i][j])):
                total += cube_data[i][j][k]
    return total
