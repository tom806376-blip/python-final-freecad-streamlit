"""YOLO 物件偵測（Ultralytics YOLO11）。

原理：YOLO（You Only Look Once）把偵測視為單次迴歸問題，一次前向傳播
同時預測所有物件的邊界框與類別機率，再以 NMS（非極大值抑制）去除重複框，
因此速度遠快於兩階段偵測器，適合即時應用。模型在 COCO 資料集上預訓練，
可辨識 80 類常見物件（人、車、貓、狗、椅子……）。
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass

from PIL import Image


@dataclass
class Detection:
    label: str
    confidence: float
    box: tuple[float, float, float, float]  # x1, y1, x2, y2


_model_cache: dict[str, object] = {}


def load_model(model_name: str = "yolo11n.pt"):
    """載入（並快取）YOLO 模型。首次執行會自動下載權重檔。"""
    if model_name not in _model_cache:
        from ultralytics import YOLO  # 延遲載入

        _model_cache[model_name] = YOLO(model_name)
    return _model_cache[model_name]


def detect_image(
    image: Image.Image,
    model_name: str = "yolo11n.pt",
    confidence: float = 0.25,
) -> tuple[Image.Image, list[Detection]]:
    """偵測單張影像，回傳 (畫好邊界框的影像, 偵測結果清單)。"""
    model = load_model(model_name)
    results = model.predict(image.convert("RGB"), conf=confidence, verbose=False)
    result = results[0]
    annotated = Image.fromarray(result.plot()[:, :, ::-1])  # BGR -> RGB
    detections = [
        Detection(
            label=result.names[int(box.cls)],
            confidence=float(box.conf),
            box=tuple(float(v) for v in box.xyxy[0]),
        )
        for box in result.boxes
    ]
    return annotated, detections


def summarize(detections: list[Detection]) -> list[tuple[str, int]]:
    """依類別統計數量，例如 [('car', 5), ('person', 2)]。"""
    return Counter(d.label for d in detections).most_common()
