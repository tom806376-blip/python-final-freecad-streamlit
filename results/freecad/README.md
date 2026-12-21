# FreeCAD 參數化軸承座 — 實測結果

以 FreeCAD 1.0.2（headless，freecadcmd）實際執行 `freecad/ParametricBearingHolder.py` 的 `build_part()` 產生。

## 預設參數（凸台 Ø62 / 軸承孔 Ø35）

- 實際體積：**151.92 cm³**（程式內 `estimate_volume` 估算 155.73 cm³；差異來自肋板與凸台重疊體積在估算中重複計算，實際布林融合後較小）
- 質量估算：鋼（7.85 g/cm³）約 **1,192.6 g**；鋁合金（2.70 g/cm³）約 **410.2 g**
- 外形尺寸：120 × 90 × 30 mm，單一實體（Solid），形狀檢查 isValid / isClosed 皆為 True

## 參數變更版（凸台 Ø70 / 軸承孔 Ø40）

- 實際體積：**157.48 cm³**（估算 161.47 cm³）
- 質量估算：鋼約 1,236.2 g；鋁合金約 425.2 g
- 證明修改參數即可產生不同規格零件

## 檔案

| 檔案 | 說明 |
|---|---|
| `BearingHolder.FCStd` | FreeCAD 原生檔案（預設參數） |
| `BearingHolder.step` | STEP 交換格式 |
| `BearingHolder.stl` | STL 網格（預設參數） |
| `BearingHolder_variant.stl` | STL 網格（參數變更版） |
| `bearing_holder_iso.png` | 等角視圖渲染 |
| `bearing_holder_top.png` | 俯視圖渲染 |
| `bearing_holder_front.png` | 前視圖渲染 |
| `bearing_holder_variant.png` | 參數變更版等角視圖 |
| `freecad_results.json` | 體積、質量、形狀檢查等數據 |
