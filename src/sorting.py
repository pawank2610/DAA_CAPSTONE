"""
Sorting algorithms implemented from first principles:
- Merge Sort: O(n log n) stable divide-and-conquer
- Quick Sort: O(n log n) average partition-based sort
- Heap Sort: O(n log n) in-place selection sort via max-heap

Supports sorting parcels by:
- Deadline (ascending - Earliest Deadline First)
- Priority (descending - highest business urgency first)
- Composite Urgency Score (Priority desc, Deadline asc)
"""
from typing import List, Callable, Any
from src.models import Parcel


def get_sort_key_composite(p: Parcel) -> tuple:
    """
    Sort key: Highest priority first (-p.priority),
    then earliest deadline (p.deadline_hours),
    then lower weight (p.weight).
    """
    return (-p.priority, p.deadline_hours, p.weight)


def get_sort_key_deadline(p: Parcel) -> float:
    return p.deadline_hours


def get_sort_key_priority(p: Parcel) -> int:
    return -p.priority


def merge_sort(arr: List[Any], key: Callable[[Any], Any] = lambda x: x) -> List[Any]:
    """
    Merge Sort algorithm - Divide and Conquer.
    Time Complexity: O(n log n) for all cases.
    Space Complexity: O(n).
    Stable sorting.
    """
    if len(arr) <= 1:
        return list(arr)

    mid = len(arr) // 2
    left = merge_sort(arr[:mid], key=key)
    right = merge_sort(arr[mid:], key=key)

    merged = []
    i = j = 0

    while i < len(left) and j < len(right):
        if key(left[i]) <= key(right[j]):
            merged.append(left[i])
            i += 1
        else:
            merged.append(right[j])
            j += 1

    merged.extend(left[i:])
    merged.extend(right[j:])
    return merged


def quick_sort(arr: List[Any], key: Callable[[Any], Any] = lambda x: x) -> List[Any]:
    """
    Quick Sort algorithm - Partitioning based on Median-of-Three pivot.
    Time Complexity: O(n log n) average, O(n^2) worst case.
    Space Complexity: O(log n) auxiliary stack.
    """
    items = list(arr)

    def _quick_sort(items_list: List[Any], low: int, high: int):
        if low < high:
            p_idx = _partition(items_list, low, high)
            _quick_sort(items_list, low, p_idx - 1)
            _quick_sort(items_list, p_idx + 1, high)

    def _partition(items_list: List[Any], low: int, high: int) -> int:
        # Median of three pivot selection for robustness
        mid = (low + high) // 2
        candidates = [(key(items_list[low]), low), (key(items_list[mid]), mid), (key(items_list[high]), high)]
        candidates.sort(key=lambda c: c[0])
        pivot_idx = candidates[1][1]
        items_list[pivot_idx], items_list[high] = items_list[high], items_list[pivot_idx]

        pivot_val = key(items_list[high])
        i = low - 1
        for j in range(low, high):
            if key(items_list[j]) <= pivot_val:
                i += 1
                items_list[i], items_list[j] = items_list[j], items_list[i]
        items_list[i + 1], items_list[high] = items_list[high], items_list[i + 1]
        return i + 1

    _quick_sort(items, 0, len(items) - 1)
    return items


def heap_sort(arr: List[Any], key: Callable[[Any], Any] = lambda x: x) -> List[Any]:
    """
    Heap Sort algorithm - Binary Max Heap.
    Time Complexity: O(n log n) in all cases.
    Space Complexity: O(1) auxiliary (in-place on copy).
    """
    items = list(arr)
    n = len(items)

    def _heapify(arr_ref: List[Any], size: int, root_idx: int):
        largest = root_idx
        left = 2 * root_idx + 1
        right = 2 * root_idx + 2

        if left < size and key(arr_ref[left]) > key(arr_ref[largest]):
            largest = left

        if right < size and key(arr_ref[right]) > key(arr_ref[largest]):
            largest = right

        if largest != root_idx:
            arr_ref[root_idx], arr_ref[largest] = arr_ref[largest], arr_ref[root_idx]
            _heapify(arr_ref, size, largest)

    # Build max heap
    for i in range(n // 2 - 1, -1, -1):
        _heapify(items, n, i)

    # Extract elements one by one
    for i in range(n - 1, 0, -1):
        items[i], items[0] = items[0], items[i]
        _heapify(items, i, 0)

    return items
