# 計算機程式期末報告 — FreeCAD and Streamlit 之整合與應用

國立虎尾科技大學 機械設計工程系（碩士班）｜指導教授：周榮源博士
組員：＿＿＿＿＿＿（姓名／學號，繳交前填寫）

## 內容

| 子題 | 檔案 | 說明 |
|---|---|---|
| 一、演算法程式設計 | `sorting_algorithms.py` | 6 種排序（冒泡、選擇、插入、合併、快速、堆積），含比較/搬移次數統計與效能實測 |
| 二、電腦視覺程式設計 | `computer_vision/` | `bg_removal.py` 影像去背（rembg U2-Net，GrabCut 備援）；`object_detection.py` YOLO11 物件偵測；`car_tracking.py` YOLO + ByteTrack 多物件追蹤 |
| 三、FreeCAD 程式設計 | `freecad/ParametricBearingHolder.py` | 參數化軸承座 macro：底板、凸台、軸承孔、螺栓沉頭孔、三角肋板，GUI 對話框輸入參數產生 3D 模型 |
| 四、Streamlit UI | `template.py` | 整合以上子題的網頁介面：原理說明、程式碼、操作、結果展示 |

## 安裝與執行（Windows）

```bat
cd python_final
python -m venv venv
venv\Scripts\activate
pip install --upgrade pip
pip install -r requirements.txt
streamlit run template.py
```

瀏覽器會自動開啟 http://localhost:8501，由左側選單切換子題。

只想單獨測試排序（不需安裝任何套件）：

```bat
python sorting_algorithms.py
python tests\test_sorting.py
```

YOLO 追蹤範例（影片路徑或攝影機編號，按 q 中斷）：

```bat
python computer_vision\car_tracking.py 影片.mp4
```

## FreeCAD 操作

1. 安裝 FreeCAD：https://www.freecad.org
2. 啟動 FreeCAD，開啟一個空檔案
3. 巨集 (Macro) → 巨集 (Macro)，載入 `freecad/ParametricBearingHolder.py`
4. 按「執行」，在參數對話框輸入尺寸（或直接用預設值）
5. 產生軸承座 3D 模型，儲存檔案（.FCStd），並將實作過程錄影繳交

## 繳交時程

- 第 17 週（115/12/29）：完成程式與結果測試，ppt 報告初審
- 第 18 週（116/01/05）：期末報告繳交 — Streamlit 成果 + 至少 10 分鐘操作影片（每個子題約 2 分鐘）+ 完整 Word 報告；上傳 GitHub repository；全部檔案壓縮為 zip 上傳 TronClass

## 參考文獻

- Sorting Algorithms in Python — https://www.geeksforgeeks.org/python/sorting-algorithms-in-python/
- 5 Sorting Algorithms Every Python Programmer Must Know — https://pythonclcoding.medium.com/5-sorting-algorithms-every-python-programmer-must-know-with-code-b284a0856956
- Ultralytics YOLO Tracking — https://docs.ultralytics.com/modes/track/
- FreeCAD Python scripting tutorial — https://wiki.freecad.org/Python_scripting_tutorial
- Machine-Parts — https://github.com/pascal369/Machine-Parts
- Streamlit 文件 — https://docs.streamlit.io/
- Remove an image background — https://bgremoval.streamlit.app/

## 線上展示

- Streamlit 網站：https://tom806376-blip-python-final-freecad-streamlit-template-8vocev.streamlit.app/
- GitHub repository：https://github.com/tom806376-blip/python-final-freecad-streamlit
