"""排序演算法正確性測試：python -m pytest tests/ 或直接執行本檔。"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sorting_algorithms import ALGORITHMS, make_data  # noqa: E402


def test_all_algorithms():
    for kind in ["隨機", "已排序", "逆序", "近乎排序", "大量重複"]:
        for n in [0, 1, 2, 10, 100]:
            data = make_data(n, kind)
            for name, fn in ALGORITHMS.items():
                result, _, _ = fn(data)
                assert result == sorted(data), f"{name} / {kind} / n={n}"


if __name__ == "__main__":
    test_all_algorithms()
    print("全部測試通過：6 種排序 × 5 種資料型態 × 5 種長度")
