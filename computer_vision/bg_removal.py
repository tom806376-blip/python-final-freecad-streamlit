"""影像去背：rembg（U2-Net 深度學習）為主，OpenCV GrabCut 為備援。

原理：
- rembg 使用 U2-Net 顯著物體偵測模型預測前景遮罩，再把背景設為透明，
  邊緣品質最好，但需要下載模型（首次執行自動下載約 170MB）。
- GrabCut 是傳統圖論分割：以影像邊界為背景種子、中央區域為可能前景，
  反覆以高斯混合模型估計前景/背景顏色分布並以最小割求最佳分割，
  不需模型，但主體必須大致位於畫面中央。
"""
from __future__ import annotations

import io

from PIL import Image


def remove_background_rembg(image: Image.Image) -> Image.Image:
    """用 rembg 去背，回傳 RGBA 透明背景影像。未安裝時拋出 ImportError。"""
    from rembg import new_session, remove  # 延遲載入，沒裝也不影響其他功能

    # 明確指定 u2net：rembg 新版預設模型 bria-rmbg 接近 1GB，
    # 在一般筆電上容易過慢或記憶體不足，u2net（約 170MB）較適合課堂展示。
    session = new_session("u2net")
    return remove(image.convert("RGB"), session=session)


def remove_background_grabcut(image: Image.Image) -> Image.Image:
    """用 OpenCV GrabCut 去背（備援方案，不需下載模型）。"""
    import cv2
    import numpy as np

    rgb = np.array(image.convert("RGB"))
    bgr = cv2.cvtColor(rgb, cv2.COLOR_RGB2BGR)
    h, w = bgr.shape[:2]
    mask = np.zeros((h, w), np.uint8)
    bgd_model = np.zeros((1, 65), np.float64)
    fgd_model = np.zeros((1, 65), np.float64)
    # 假設主體在中央 80% 區域內，邊界為背景
    rect = (int(w * 0.1), int(h * 0.1), int(w * 0.8), int(h * 0.8))
    cv2.grabCut(bgr, mask, rect, bgd_model, fgd_model, 5, cv2.GC_INIT_WITH_RECT)
    foreground = np.where((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD), 255, 0).astype("uint8")
    rgba = np.dstack([rgb, foreground])
    return Image.fromarray(rgba, "RGBA")


def remove_background(image: Image.Image) -> tuple[Image.Image, str]:
    """自動選擇可用方法，回傳 (去背影像, 使用的方法名稱)。"""
    try:
        return remove_background_rembg(image), "rembg（U2-Net）"
    except ImportError:
        pass
    try:
        return remove_background_grabcut(image), "OpenCV GrabCut（備援）"
    except ImportError as exc:
        raise RuntimeError(
            "尚未安裝去背套件，請執行：pip install rembg opencv-python"
        ) from exc


def to_png_bytes(image: Image.Image) -> bytes:
    buffer = io.BytesIO()
    image.save(buffer, format="PNG")
    return buffer.getvalue()


if __name__ == "__main__":
    import sys

    src, dst = sys.argv[1], sys.argv[2]
    result, method = remove_background(Image.open(src))
    result.save(dst)
    print(f"完成（{method}）: {dst}")
