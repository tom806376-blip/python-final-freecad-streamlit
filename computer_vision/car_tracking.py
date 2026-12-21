"""YOLO 多物件追蹤範例（依期末報告說明 car_tracking.py）。

用法（Windows）：
    cd D:\\vscode_ws\\ultralytics_ws   （依實際路徑修改）
    python -m venv venv
    venv\\Scripts\\activate
    pip install ultralytics
    python car_tracking.py [影片路徑或攝影機編號，預設 0]

執行中按 q 可中斷。追蹤使用 ByteTrack：先以 YOLO 偵測每幀物件，
再以卡爾曼濾波預測位置 + IoU 配對，把同一物件在不同幀串成同一 ID，
因此可以計數、測速或分析移動軌跡。
"""
from __future__ import annotations

import sys


def main(source: str = "0", model_name: str = "yolo11n.pt") -> None:
    import cv2
    from ultralytics import YOLO

    model = YOLO(model_name)
    cap = cv2.VideoCapture(int(source) if source.isdigit() else source)
    if not cap.isOpened():
        raise SystemExit(f"無法開啟影像來源: {source}")

    seen_ids: set[int] = set()
    while True:
        ok, frame = cap.read()
        if not ok:
            break
        results = model.track(frame, persist=True, verbose=False)
        result = results[0]
        if result.boxes.id is not None:
            seen_ids.update(int(i) for i in result.boxes.id)
        annotated = result.plot()
        cv2.putText(
            annotated, f"tracked objects: {len(seen_ids)}", (10, 30),
            cv2.FONT_HERSHEY_SIMPLEX, 0.9, (0, 255, 0), 2,
        )
        cv2.imshow("YOLO Tracking (press q to quit)", annotated)
        if cv2.waitKey(1) & 0xFF == ord("q"):
            break

    cap.release()
    cv2.destroyAllWindows()
    print(f"共追蹤到 {len(seen_ids)} 個不同物件 ID")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "0")
