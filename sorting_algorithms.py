"""六種排序演算法：原理、實作與效能比較。

期末報告子題一。每一種排序都回傳 (排序後串列, 比較次數, 交換/搬移次數)，
讓 Streamlit 介面可以同時展示結果與量化指標，而不是只印出答案。
"""
from __future__ import annotations

import random
import time
from dataclasses import dataclass


@dataclass
class SortResult:
    name: str
    sorted_data: list[int]
    comparisons: int
    moves: int
    elapsed_ms: float


def bubble_sort(data: list[int]) -> tuple[list[int], int, int]:
    """冒泡排序：相鄰兩兩比較，大的往後冒。最佳 O(n)、平均/最差 O(n^2)，穩定。"""
    a = list(data)
    comparisons = moves = 0
    for end in range(len(a) - 1, 0, -1):
        swapped = False
        for i in range(end):
            comparisons += 1
            if a[i] > a[i + 1]:
                a[i], a[i + 1] = a[i + 1], a[i]
                moves += 1
                swapped = True
        if not swapped:  # 已排序，提早結束
            break
    return a, comparisons, moves


def selection_sort(data: list[int]) -> tuple[list[int], int, int]:
    """選擇排序：每輪挑出最小值放到最前面。永遠 O(n^2)，但交換次數最少，不穩定。"""
    a = list(data)
    comparisons = moves = 0
    for i in range(len(a)):
        smallest = i
        for j in range(i + 1, len(a)):
            comparisons += 1
            if a[j] < a[smallest]:
                smallest = j
        if smallest != i:
            a[i], a[smallest] = a[smallest], a[i]
            moves += 1
    return a, comparisons, moves


def insertion_sort(data: list[int]) -> tuple[list[int], int, int]:
    """插入排序：像整理撲克牌，把每張牌插進左邊已排序區。近乎排序時接近 O(n)，穩定。"""
    a = list(data)
    comparisons = moves = 0
    for i in range(1, len(a)):
        key = a[i]
        j = i - 1
        while j >= 0:
            comparisons += 1
            if a[j] <= key:
                break
            a[j + 1] = a[j]
            moves += 1
            j -= 1
        a[j + 1] = key
    return a, comparisons, moves


def merge_sort(data: list[int]) -> tuple[list[int], int, int]:
    """合併排序：分割再合併（Divide and Conquer）。永遠 O(n log n)，穩定，需額外空間。"""
    comparisons = moves = 0

    def merge(left: list[int], right: list[int]) -> list[int]:
        nonlocal comparisons, moves
        out, i, j = [], 0, 0
        while i < len(left) and j < len(right):
            comparisons += 1
            if left[i] <= right[j]:
                out.append(left[i]); i += 1
            else:
                out.append(right[j]); j += 1
            moves += 1
        out.extend(left[i:]); out.extend(right[j:])
        moves += len(left) - i + len(right) - j
        return out

    def sort(a: list[int]) -> list[int]:
        if len(a) <= 1:
            return a
        mid = len(a) // 2
        return merge(sort(a[:mid]), sort(a[mid:]))

    return sort(list(data)), comparisons, moves


def quick_sort(data: list[int]) -> tuple[list[int], int, int]:
    """快速排序：選基準值分割，左右遞迴。平均 O(n log n)、最差 O(n^2)，不穩定。"""
    a = list(data)
    comparisons = moves = 0

    def partition(lo: int, hi: int) -> int:
        nonlocal comparisons, moves
        # 三數取中選基準，避免已排序資料退化成 O(n^2)
        mid = (lo + hi) // 2
        pivot_idx = sorted([(a[lo], lo), (a[mid], mid), (a[hi], hi)])[1][1]
        a[pivot_idx], a[hi] = a[hi], a[pivot_idx]
        pivot = a[hi]
        i = lo
        for j in range(lo, hi):
            comparisons += 1
            if a[j] <= pivot:
                a[i], a[j] = a[j], a[i]
                moves += 1
                i += 1
        a[i], a[hi] = a[hi], a[i]
        moves += 1
        return i

    def sort(lo: int, hi: int) -> None:
        if lo < hi:
            p = partition(lo, hi)
            sort(lo, p - 1)
            sort(p + 1, hi)

    sort(0, len(a) - 1)
    return a, comparisons, moves


def heap_sort(data: list[int]) -> tuple[list[int], int, int]:
    """堆積排序：先建最大堆積，再逐一取出最大值。永遠 O(n log n)，原地排序，不穩定。"""
    a = list(data)
    comparisons = moves = 0

    def heapify(n: int, root: int) -> None:
        nonlocal comparisons, moves
        largest, left, right = root, 2 * root + 1, 2 * root + 2
        if left < n:
            comparisons += 1
            if a[left] > a[largest]:
                largest = left
        if right < n:
            comparisons += 1
            if a[right] > a[largest]:
                largest = right
        if largest != root:
            a[root], a[largest] = a[largest], a[root]
            moves += 1
            heapify(n, largest)

    for i in range(len(a) // 2 - 1, -1, -1):
        heapify(len(a), i)
    for end in range(len(a) - 1, 0, -1):
        a[0], a[end] = a[end], a[0]
        moves += 1
        heapify(end, 0)
    return a, comparisons, moves


ALGORITHMS = {
    "冒泡排序 Bubble Sort": bubble_sort,
    "選擇排序 Selection Sort": selection_sort,
    "插入排序 Insertion Sort": insertion_sort,
    "合併排序 Merge Sort": merge_sort,
    "快速排序 Quick Sort": quick_sort,
    "堆積排序 Heap Sort": heap_sort,
}

COMPLEXITY = [
    # 名稱, 最佳, 平均, 最差, 空間, 穩定性
    ("冒泡排序", "O(n)", "O(n²)", "O(n²)", "O(1)", "穩定"),
    ("選擇排序", "O(n²)", "O(n²)", "O(n²)", "O(1)", "不穩定"),
    ("插入排序", "O(n)", "O(n²)", "O(n²)", "O(1)", "穩定"),
    ("合併排序", "O(n log n)", "O(n log n)", "O(n log n)", "O(n)", "穩定"),
    ("快速排序", "O(n log n)", "O(n log n)", "O(n²)", "O(log n)", "不穩定"),
    ("堆積排序", "O(n log n)", "O(n log n)", "O(n log n)", "O(1)", "不穩定"),
]

PRINCIPLES = {
    "冒泡排序 Bubble Sort": "相鄰元素兩兩比較，較大者往後交換，一輪結束最大值就「冒泡」到最後；若一整輪都沒交換代表已排序，可提早結束。",
    "選擇排序 Selection Sort": "每一輪從未排序區挑出最小值，與該區第一個元素交換。比較次數固定，但交換次數最少，適合搬移成本高的情境。",
    "插入排序 Insertion Sort": "把左邊視為已排序區，依序把新元素往左插入適當位置。資料近乎排序時非常快，也是小資料常用的混合排序成分。",
    "合併排序 Merge Sort": "遞迴把資料切半、各自排序、再線性合併。效能穩定 O(n log n) 且為穩定排序，代價是需要額外記憶體。",
    "快速排序 Quick Sort": "選一個基準值（pivot），把小於它的放左邊、大於的放右邊，再遞迴處理兩邊。平均最快；本實作以三數取中避免最差情況。",
    "堆積排序 Heap Sort": "先把資料建成最大堆積（父節點 ≥ 子節點），再反覆取出根節點最大值放到尾端。保證 O(n log n) 且不需額外空間。",
}


def run_all(data: list[int]) -> list[SortResult]:
    results = []
    for name, fn in ALGORITHMS.items():
        start = time.perf_counter()
        sorted_data, comparisons, moves = fn(data)
        elapsed = (time.perf_counter() - start) * 1000
        assert sorted_data == sorted(data), f"{name} 結果錯誤"
        results.append(SortResult(name, sorted_data, comparisons, moves, elapsed))
    return results


def make_data(n: int, kind: str = "隨機", seed: int = 42) -> list[int]:
    rng = random.Random(seed)
    if kind == "隨機":
        return [rng.randint(1, 1000) for _ in range(n)]
    if kind == "已排序":
        return list(range(1, n + 1))
    if kind == "逆序":
        return list(range(n, 0, -1))
    if kind == "近乎排序":
        data = list(range(1, n + 1))
        for _ in range(n // 20 if n >= 2 else 0):
            i, j = rng.randrange(n), rng.randrange(n)
            data[i], data[j] = data[j], data[i]
        return data
    if kind == "大量重複":
        return [rng.randint(1, 10) for _ in range(n)]
    raise ValueError(f"未知資料型態: {kind}")


if __name__ == "__main__":
    demo = make_data(20)
    print("原始資料:", demo)
    for r in run_all(demo):
        print(f"{r.name:28s} 比較 {r.comparisons:5d} 次  搬移 {r.moves:5d} 次  {r.elapsed_ms:.3f} ms")
    print("排序結果:", sorted(demo))
