"""計算機程式期末報告 — FreeCAD and Streamlit 之整合與應用

啟動方式（在 python_final 資料夾內）：
    python -m venv venv
    venv\\Scripts\\activate          （Windows；macOS/Linux 用 source venv/bin/activate）
    pip install -r requirements.txt
    streamlit run template.py

整合四個子題：排序演算法、電腦視覺（去背 + YOLO 偵測）、
FreeCAD 參數化零件、Streamlit UI 本身。
"""
from __future__ import annotations

import inspect
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
sys.path.insert(0, str(Path(__file__).parent / "freecad"))

import pandas as pd
import streamlit as st
from PIL import Image

from sorting_algorithms import ALGORITHMS, COMPLEXITY, PRINCIPLES, make_data, run_all

st.set_page_config(page_title="Python 期末報告｜FreeCAD × Streamlit", page_icon="🐍", layout="wide")


# ---------------------------------------------------------------- 首頁
def page_home() -> None:
    st.title("🐍 PYTHON 程式設計與工程應用")
    st.subheader("FreeCAD and Streamlit 之整合與應用 — 計算機程式期末報告")
    st.markdown(
        """
        本專題把四個子題整合在同一個 Streamlit 網頁介面中，透過瀏覽器即可操作與測試：

        | 子題 | 內容 | 技術 |
        |---|---|---|
        | 一、演算法程式設計 | 6 種排序演算法原理、程式碼與效能比較 | Python、時間複雜度分析 |
        | 二、電腦視覺程式設計 | 影像去背、YOLO 物件偵測與追蹤 | rembg (U2-Net)、Ultralytics YOLO11、OpenCV |
        | 三、FreeCAD 程式設計 | 參數化軸承座零件，macro 模式產生 3D 模型 | FreeCAD Python scripting、布林運算 |
        | 四、Streamlit UI 程式設計 | 本頁面：各子題整合、操作與結果展示 | Streamlit、Plotly |

        **使用方式**：由左側選單切換子題。每個子題都包含「原理說明 → 程式碼 → 操作介面 → 結果展示」，
        對應期末報告的撰寫綱要（緒論、演算法、電腦視覺、FreeCAD、Streamlit UI、結論、參考文獻）。
        """
    )
    st.info("組員姓名／學號：＿＿＿＿＿＿（繳交前填寫）　指導教授：周榮源博士　國立虎尾科技大學 機械設計工程系")


# ---------------------------------------------------------------- 子題一：排序
def bubble_steps(data: list[int]) -> list[list[int]]:
    """記錄冒泡排序每一步的快照，供逐步展示。"""
    a = list(data)
    steps = [list(a)]
    for end in range(len(a) - 1, 0, -1):
        swapped = False
        for i in range(end):
            if a[i] > a[i + 1]:
                a[i], a[i + 1] = a[i + 1], a[i]
                swapped = True
                steps.append(list(a))
        if not swapped:
            break
    return steps


def page_sorting() -> None:
    st.title("一、演算法程式設計：排序演算法")
    st.markdown(
        "排序是演算法分析的經典題材：同樣把資料由小排到大，不同策略在**比較次數、搬移次數、"
        "記憶體與穩定性**上差異極大。本子題實作 6 種排序（規定至少 5 種），並以實際量測驗證理論複雜度。"
    )

    st.header("1. 時間複雜度總覽")
    st.dataframe(
        pd.DataFrame(COMPLEXITY, columns=["演算法", "最佳", "平均", "最差", "空間", "穩定性"]),
        use_container_width=True, hide_index=True,
    )

    st.header("2. 原理與程式碼")
    name = st.selectbox("選擇演算法", list(ALGORITHMS))
    st.markdown(f"**原理**：{PRINCIPLES[name]}")
    with st.expander("查看程式碼"):
        st.code(inspect.getsource(ALGORITHMS[name]), language="python")

    st.header("3. 操作與結果展示：效能實測")
    col1, col2, col3 = st.columns(3)
    n = col1.slider("資料筆數 n", 10, 3000, 500, step=10)
    kind = col2.selectbox("資料型態", ["隨機", "已排序", "逆序", "近乎排序", "大量重複"])
    seed = col3.number_input("隨機種子", value=42, step=1)
    custom = st.text_input("或自行輸入資料（逗號分隔，留空則用上方設定）", placeholder="例如：5,2,9,1,7")
    if st.button("▶ 執行全部 6 種排序並比較", type="primary"):
        if custom.strip():
            try:
                data = [int(x) for x in custom.split(",") if x.strip()]
            except ValueError:
                st.error("輸入格式錯誤，請用逗號分隔整數。")
                return
        else:
            data = make_data(n, kind, int(seed))
        results = run_all(data)
        df = pd.DataFrame(
            {
                "演算法": [r.name for r in results],
                "比較次數": [r.comparisons for r in results],
                "搬移次數": [r.moves for r in results],
                "耗時 (ms)": [round(r.elapsed_ms, 3) for r in results],
            }
        ).sort_values("耗時 (ms)")
        st.dataframe(df, use_container_width=True, hide_index=True)
        st.bar_chart(df.set_index("演算法")["比較次數"])
        st.success(f"排序結果（前 50 筆）：{results[0].sorted_data[:50]}")
        st.markdown(
            "**觀察重點**：n 大時 O(n²) 的冒泡/選擇/插入明顯落後 O(n log n) 的合併/快速/堆積；"
            "但資料「已排序」時冒泡與插入接近 O(n)，「近乎排序」時插入排序也大幅改善——"
            "這說明選演算法要看資料特性，不是只看平均複雜度。"
        )

    st.header("4. 逐步視覺化（冒泡排序）")
    demo = make_data(12, "隨機", 7)
    steps = bubble_steps(demo)
    step = st.slider("步驟", 0, len(steps) - 1, 0)
    st.bar_chart(pd.DataFrame({"值": steps[step]}))
    st.caption(f"原始資料 {demo}　→　第 {step} 步 / 共 {len(steps) - 1} 次交換")


# ---------------------------------------------------------------- 子題二：電腦視覺
def page_vision() -> None:
    st.title("二、電腦視覺程式設計")
    tab_bg, tab_yolo = st.tabs(["影像去背", "AI 物件偵測 (YOLO)"])

    with tab_bg:
        st.markdown(
            """
            **原理**：去背本質是前景/背景分割。本專題以 **rembg（U2-Net 顯著物體偵測模型）** 為主，
            模型預測每個像素屬於前景的機率圖，再轉為透明遮罩；未安裝 rembg 時自動改用
            **OpenCV GrabCut**（高斯混合模型 + 圖論最小割的傳統分割法）作為備援。
            """
        )
        uploaded = st.file_uploader("上傳圖片（jpg / png）", type=["jpg", "jpeg", "png"], key="bg")
        if uploaded:
            image = Image.open(uploaded)
            col1, col2 = st.columns(2)
            col1.image(image, caption="原始圖片", use_container_width=True)
            if st.button("執行去背", type="primary"):
                from computer_vision.bg_removal import remove_background, to_png_bytes

                try:
                    with st.spinner("去背中（首次執行需下載 U2-Net 模型）…"):
                        result, method = remove_background(image)
                    col2.image(result, caption=f"去背結果（{method}）", use_container_width=True)
                    st.download_button(
                        "⬇ 下載透明背景 PNG", to_png_bytes(result),
                        file_name="background_removed.png", mime="image/png",
                    )
                except RuntimeError as exc:
                    st.error(str(exc))

    with tab_yolo:
        st.markdown(
            """
            **原理**：**YOLO（You Only Look Once）** 把物件偵測視為單次迴歸，一次前向傳播同時輸出
            所有邊界框與類別機率，再以 NMS 去除重複框，因此速度快、可即時處理影片。
            本專題使用 Ultralytics **YOLO11**（COCO 80 類預訓練），並提供 `car_tracking.py`
            以 ByteTrack 做多物件追蹤（同一物件跨幀保持同一 ID）。
            """
        )
        col1, col2 = st.columns(2)
        model_name = col1.selectbox("模型", ["yolo11n.pt（最快）", "yolo11s.pt", "yolo11m.pt（較準）"])
        confidence = col2.slider("信心門檻", 0.05, 0.95, 0.25, step=0.05)
        uploaded = st.file_uploader("上傳圖片（jpg / png）", type=["jpg", "jpeg", "png"], key="yolo")
        if uploaded:
            image = Image.open(uploaded)
            col1, col2 = st.columns(2)
            col1.image(image, caption="原始圖片", use_container_width=True)
            if st.button("執行物件偵測", type="primary"):
                from computer_vision.object_detection import detect_image, summarize

                try:
                    with st.spinner("偵測中（首次執行需下載模型權重）…"):
                        annotated, detections = detect_image(
                            image, model_name.split("（")[0], confidence
                        )
                    col2.image(annotated, caption="偵測結果", use_container_width=True)
                    if detections:
                        st.dataframe(
                            pd.DataFrame(
                                {
                                    "類別": [d.label for d in detections],
                                    "信心度": [round(d.confidence, 3) for d in detections],
                                    "邊界框 (x1,y1,x2,y2)": [
                                        tuple(round(v) for v in d.box) for d in detections
                                    ],
                                }
                            ),
                            use_container_width=True, hide_index=True,
                        )
                        st.success("統計：" + "、".join(f"{k} × {v}" for k, v in summarize(detections)))
                    else:
                        st.warning("未偵測到物件，可降低信心門檻再試。")
                except ImportError:
                    st.error("尚未安裝 ultralytics，請執行：pip install ultralytics")
        st.markdown(
            "**測試建議（至少 5 種情境）**：① 街道車輛 ② 人群 ③ 貓狗寵物 ④ 桌面物品（杯子、筆電）"
            "⑤ 機車/自行車。分別截圖放入報告，比較不同信心門檻下的漏檢與誤檢。"
        )


# ---------------------------------------------------------------- 子題三：FreeCAD
def page_freecad() -> None:
    st.title("三、FreeCAD 程式設計：參數化軸承座")
    st.markdown(
        """
        **零件設計**：軸承座（Bearing Holder）由底板、中央凸台、軸承孔、四個螺栓孔（含沉頭）
        與兩側三角肋板組成，全部以 Python scripting 以布林運算（fuse / cut）建立。
        修改參數即可產生不同尺寸的零件，示範以程式建立零件資料庫的作法。

        **在 FreeCAD 中執行**：安裝 [FreeCAD](https://www.freecad.org) → 開啟空檔案 →
        巨集 (Macro) → 巨集 (Macro) → 載入 `freecad/ParametricBearingHolder.py` → 執行 →
        在參數對話框輸入尺寸 → 產生 3D 模型 → 儲存檔案並錄影。
        """
    )

    from ParametricBearingHolder import PARAMS, estimate_volume

    st.header("參數即時預覽（俯視圖）")
    col1, col2, col3 = st.columns(3)
    params = dict(PARAMS)
    params["base_length"] = col1.slider("底板長 (mm)", 80, 200, int(PARAMS["base_length"]))
    params["base_width"] = col1.slider("底板寬 (mm)", 60, 160, int(PARAMS["base_width"]))
    params["boss_diameter"] = col2.slider("凸台外徑 (mm)", 40, 90, int(PARAMS["boss_diameter"]))
    params["bore_diameter"] = col2.slider("軸承孔徑 (mm)", 15, 60, int(PARAMS["bore_diameter"]))
    params["boss_height"] = col3.slider("凸台總高 (mm)", 18, 60, int(PARAMS["boss_height"]))
    params["base_thickness"] = col3.slider("底板厚 (mm)", 6, 25, int(PARAMS["base_thickness"]))
    params["bolt_pitch_x"] = params["base_length"] - 24
    params["bolt_pitch_y"] = params["base_width"] - 24

    try:
        import plotly.graph_objects as go

        L, W = params["base_length"], params["base_width"]
        fig = go.Figure()
        fig.add_shape(type="rect", x0=-L / 2, y0=-W / 2, x1=L / 2, y1=W / 2,
                      line=dict(color="#2563eb", width=2), fillcolor="rgba(37,99,235,0.08)")
        for diameter, color in [(params["boss_diameter"], "#2563eb"),
                                (params["bore_diameter"], "#dc2626")]:
            r = diameter / 2
            fig.add_shape(type="circle", x0=-r, y0=-r, x1=r, y1=r,
                          line=dict(color=color, width=2))
        for sx in (1, -1):
            for sy in (1, -1):
                x, y = sx * params["bolt_pitch_x"] / 2, sy * params["bolt_pitch_y"] / 2
                r = params["bolt_hole_diameter"] / 2
                fig.add_shape(type="circle", x0=x - r, y0=y - r, x1=x + r, y1=y + r,
                              line=dict(color="#16a34a", width=2))
        fig.update_layout(
            width=640, height=480, showlegend=False,
            xaxis=dict(title="X (mm)", scaleanchor="y"), yaxis=dict(title="Y (mm)"),
        )
        st.plotly_chart(fig)
    except ImportError:
        st.info("安裝 plotly 後可顯示俯視預覽圖：pip install plotly")

    try:
        volume_cm3 = estimate_volume(params) / 1000
        col1, col2, col3 = st.columns(3)
        col1.metric("估算體積", f"{volume_cm3:.1f} cm³")
        col2.metric("質量（鋼）", f"{volume_cm3 * 7.85:.0f} g")
        col3.metric("質量（鋁合金）", f"{volume_cm3 * 2.70:.0f} g")
    except AssertionError as exc:
        st.error(f"參數不合理：{exc}")

    macro_path = Path(__file__).parent / "freecad" / "ParametricBearingHolder.py"
    st.download_button(
        "⬇ 下載 FreeCAD macro 程式", macro_path.read_bytes(),
        file_name="ParametricBearingHolder.py", mime="text/x-python",
    )
    with st.expander("查看 macro 程式碼"):
        st.code(macro_path.read_text(encoding="utf-8"), language="python")


# ---------------------------------------------------------------- 結論與參考文獻
def page_conclusion() -> None:
    st.title("六、結論與參考文獻")
    st.markdown(
        """
        ### 結論
        1. **演算法**：實測驗證 O(n²) 與 O(n log n) 在大 n 時的巨大差距，同時發現近乎排序資料下
           插入/冒泡排序反而最快，選演算法必須考慮資料特性。
        2. **電腦視覺**：U2-Net 去背邊緣品質明顯優於傳統 GrabCut；YOLO 單次推論即可同時定位與分類，
           配合 ByteTrack 能延伸到計數與軌跡分析等工程應用。
        3. **FreeCAD**：Python scripting 讓零件尺寸參數化，一支程式即可產生一整個零件族，
           是建立標準零件資料庫與自動化設計的基礎。
        4. **Streamlit**：以純 Python 快速建立互動式網頁，把演算法、AI 模型與 CAD 參數整合在同一介面，
           大幅降低展示與測試的門檻。

        ### 參考文獻
        - Sorting Algorithms in Python — https://www.geeksforgeeks.org/python/sorting-algorithms-in-python/
        - 5 Sorting Algorithms Every Python Programmer Must Know — https://pythonclcoding.medium.com/5-sorting-algorithms-every-python-programmer-must-know-with-code-b284a0856956
        - Sorting Algorithms (Real Python) — https://realpython.com/sorting-algorithms-python/
        - Ultralytics YOLO Tracking — https://docs.ultralytics.com/modes/track/
        - FreeCAD Python scripting tutorial — https://wiki.freecad.org/Python_scripting_tutorial
        - FreeCAD Topological data scripting — https://wiki.freecad.org/Topological_data_scripting
        - Machine-Parts (FreeCAD Python 零件範例) — https://github.com/pascal369/Machine-Parts
        - Streamlit 官方文件 — https://docs.streamlit.io/
        - Remove an image background (Streamlit 範例) — https://bgremoval.streamlit.app/
        """
    )


PAGES = {
    "首頁（緒論）": page_home,
    "一、演算法程式設計": page_sorting,
    "二、電腦視覺程式設計": page_vision,
    "三、FreeCAD 程式設計": page_freecad,
    "四、Streamlit UI 與結論": page_conclusion,
}

choice = st.sidebar.radio("期末報告子題", list(PAGES))
st.sidebar.caption("計算機程式期末報告\nFreeCAD and Streamlit 之整合與應用")
PAGES[choice]()
