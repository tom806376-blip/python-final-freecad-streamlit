"""FreeCAD 參數化零件：軸承座（Bearing Holder）— 期末報告子題三。

設計概念（機械設計工程應用）：
    底板 + 中央圓柱凸台 + 中央軸承孔 + 四個螺栓孔（含沉頭）+ 兩側三角肋板。
    所有尺寸皆為參數，修改 PARAMS 或在 GUI 對話框輸入即可重新產生零件，
    示範 Python scripting 建立參數化零件資料庫的作法（標準/非標準零件皆適用）。

在 FreeCAD 中使用：
    巨集 (Macro) → 巨集 (Macro) → 選擇本檔 → 執行 (Run)
    會跳出參數對話框（無 GUI 時直接用預設值），完成後產生 3D 模型。

也可以在 FreeCAD 的 Python 主控台：
    exec(open(r"路徑\\ParametricBearingHolder.py", encoding="utf-8").read())
"""
from __future__ import annotations

import math

# 單位：mm
PARAMS = {
    "base_length": 120.0,   # 底板長 (X)
    "base_width": 90.0,     # 底板寬 (Y)
    "base_thickness": 12.0,  # 底板厚 (Z)
    "boss_diameter": 62.0,  # 中央凸台外徑
    "boss_height": 30.0,    # 凸台總高（自底板底面起算）
    "bore_diameter": 35.0,  # 軸承孔徑（例如 6207 軸承外徑 72，此處為軸孔示範）
    "bolt_hole_diameter": 9.0,   # 螺栓孔徑（M8 通孔）
    "bolt_pitch_x": 96.0,   # 螺栓孔 X 向間距
    "bolt_pitch_y": 66.0,   # 螺栓孔 Y 向間距
    "counterbore_diameter": 15.0,  # 沉頭孔徑
    "counterbore_depth": 5.0,      # 沉頭深度
    "rib_thickness": 8.0,   # 肋板厚度
}


def validate(p: dict) -> None:
    assert p["bore_diameter"] < p["boss_diameter"], "軸承孔必須小於凸台外徑"
    assert p["boss_diameter"] < min(p["base_length"], p["base_width"]), "凸台超出底板"
    assert p["boss_height"] > p["base_thickness"], "凸台必須高於底板"
    assert p["bolt_pitch_x"] < p["base_length"] and p["bolt_pitch_y"] < p["base_width"]
    assert p["counterbore_depth"] < p["base_thickness"]


def estimate_volume(p: dict) -> float:
    """不需 FreeCAD 的體積估算（mm^3），供 Streamlit 頁面即時預覽。"""
    validate(p)
    base = p["base_length"] * p["base_width"] * p["base_thickness"]
    boss = math.pi * (p["boss_diameter"] / 2) ** 2 * (p["boss_height"] - p["base_thickness"])
    bore = math.pi * (p["bore_diameter"] / 2) ** 2 * p["boss_height"]
    holes = 4 * math.pi * (p["bolt_hole_diameter"] / 2) ** 2 * p["base_thickness"]
    counter = 4 * math.pi * (
        (p["counterbore_diameter"] / 2) ** 2 - (p["bolt_hole_diameter"] / 2) ** 2
    ) * p["counterbore_depth"]
    rib_run = p["base_length"] / 2 - p["boss_diameter"] / 2 * 0.6
    rib_rise = p["boss_height"] - p["base_thickness"]
    ribs = 2 * 0.5 * rib_run * rib_rise * p["rib_thickness"]
    return base + boss + ribs - bore - holes - counter


def build_part(p: dict | None = None):
    """在 FreeCAD 中建立零件，回傳 (文件, 物件)。僅能在 FreeCAD 環境執行。"""
    import FreeCAD as App
    import Part

    p = {**PARAMS, **(p or {})}
    validate(p)
    L, W, T = p["base_length"], p["base_width"], p["base_thickness"]

    doc = App.newDocument("ParametricBearingHolder")

    # 1) 底板
    shape = Part.makeBox(L, W, T, App.Vector(-L / 2, -W / 2, 0))

    # 2) 中央凸台（與底板融合）
    boss = Part.makeCylinder(
        p["boss_diameter"] / 2, p["boss_height"], App.Vector(0, 0, 0)
    )
    shape = shape.fuse(boss)

    # 3) 兩側三角肋板（XZ 平面多邊形，沿 Y 擠出）
    rib_t = p["rib_thickness"]
    x0 = p["boss_diameter"] / 2 * 0.6
    x1 = L / 2 - 4
    for sign in (1, -1):
        pts = [
            App.Vector(sign * x0, -rib_t / 2, T),
            App.Vector(sign * x1, -rib_t / 2, T),
            App.Vector(sign * x0, -rib_t / 2, p["boss_height"] - 2),
            App.Vector(sign * x0, -rib_t / 2, T),
        ]
        rib = Part.Face(Part.makePolygon(pts)).extrude(App.Vector(0, rib_t, 0))
        shape = shape.fuse(rib)

    # 4) 中央軸承孔（布林扣除）
    bore = Part.makeCylinder(
        p["bore_diameter"] / 2, p["boss_height"] + 2, App.Vector(0, 0, -1)
    )
    shape = shape.cut(bore)

    # 5) 四個螺栓孔 + 沉頭
    for sx in (1, -1):
        for sy in (1, -1):
            x, y = sx * p["bolt_pitch_x"] / 2, sy * p["bolt_pitch_y"] / 2
            hole = Part.makeCylinder(
                p["bolt_hole_diameter"] / 2, T + 2, App.Vector(x, y, -1)
            )
            counter = Part.makeCylinder(
                p["counterbore_diameter"] / 2,
                p["counterbore_depth"] + 1,
                App.Vector(x, y, T - p["counterbore_depth"]),
            )
            shape = shape.cut(hole).cut(counter)

    shape = shape.removeSplitter()

    obj = doc.addObject("Part::Feature", "BearingHolder")
    obj.Label = "參數化軸承座 Bearing Holder"
    obj.Shape = shape
    doc.recompute()

    volume_cm3 = shape.Volume / 1000
    print(f"零件建立完成：體積 {volume_cm3:.2f} cm^3，"
          f"估算質量（鋼 7.85 g/cm^3）{volume_cm3 * 7.85:.1f} g，"
          f"鋁合金（2.70 g/cm^3）{volume_cm3 * 2.70:.1f} g")
    return doc, obj


def ask_params_gui() -> dict:
    """FreeCAD GUI 參數對話框；無 GUI 或取消時回傳預設值。"""
    try:
        from PySide2 import QtWidgets  # FreeCAD 內建
    except ImportError:
        try:
            from PySide6 import QtWidgets
        except ImportError:
            return dict(PARAMS)

    labels = {
        "base_length": "底板長 (mm)", "base_width": "底板寬 (mm)",
        "base_thickness": "底板厚 (mm)", "boss_diameter": "凸台外徑 (mm)",
        "boss_height": "凸台總高 (mm)", "bore_diameter": "軸承孔徑 (mm)",
        "bolt_hole_diameter": "螺栓孔徑 (mm)", "bolt_pitch_x": "螺栓孔 X 間距 (mm)",
        "bolt_pitch_y": "螺栓孔 Y 間距 (mm)",
    }
    dialog = QtWidgets.QDialog()
    dialog.setWindowTitle("參數化軸承座 — 輸入參數")
    layout = QtWidgets.QFormLayout(dialog)
    spins = {}
    for key, label in labels.items():
        spin = QtWidgets.QDoubleSpinBox()
        spin.setRange(1, 1000)
        spin.setValue(PARAMS[key])
        spins[key] = spin
        layout.addRow(label, spin)
    buttons = QtWidgets.QDialogButtonBox(
        QtWidgets.QDialogButtonBox.Ok | QtWidgets.QDialogButtonBox.Cancel
    )
    buttons.accepted.connect(dialog.accept)
    buttons.rejected.connect(dialog.reject)
    layout.addRow(buttons)
    if dialog.exec_() != QtWidgets.QDialog.Accepted:
        return dict(PARAMS)
    return {**PARAMS, **{k: s.value() for k, s in spins.items()}}


if __name__ == "__main__":
    # FreeCAD 巨集執行與一般 Python 執行都會進入此段；
    # 被其他程式 import 時只提供函式，不自動建模。
    try:
        import FreeCAD  # noqa: F401

        _params = ask_params_gui()
        _doc, _obj = build_part(_params)
        try:
            import FreeCADGui as Gui

            Gui.ActiveDocument.ActiveView.fitAll()
        except Exception:
            pass
    except ImportError:
        print("目前不在 FreeCAD 環境，僅顯示預設參數體積估算："
              f"{estimate_volume(PARAMS) / 1000:.2f} cm^3")
