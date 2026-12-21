# 電腦視覺實測結果（YOLO 物件偵測與影像去背）

本資料夾的圖片皆為實際執行專案程式產生的結果：物件偵測使用 `computer_vision/object_detection.py` 的 `detect_image`（Ultralytics YOLO11，模型 `yolo11n.pt`，信心門檻 conf=0.25，CPU 推論）；影像去背使用 `computer_vision/bg_removal.py` 的 `remove_background`。

## YOLO 物件偵測（5 種情境）

### 01 街道車輛

- 原圖：`yolo_01_street_original.jpg`（810×1080）
- 偵測結果圖：`yolo_01_street_detected.jpg`
- 圖片來源：https://ultralytics.com/images/bus.jpg
- 偵測統計：person × 4、bus × 1（共 5 個物件）
- 逐項結果（類別：信心度）：
  - bus：0.940
  - person：0.888
  - person：0.878
  - person：0.856
  - person：0.622

### 02 人群（澀谷路口）

- 原圖：`yolo_02_crowd_original.jpg`（1280×853）
- 偵測結果圖：`yolo_02_crowd_detected.jpg`
- 圖片來源：https://commons.wikimedia.org/wiki/File:Tokyo_Shibuya_Scramble_Crossing_2018-10-09.jpg
- 偵測統計：person × 8、traffic light × 2、car × 1（共 11 個物件）
- 逐項結果（類別：信心度）：
  - person：0.825
  - person：0.765
  - person：0.752
  - person：0.696
  - person：0.636
  - person：0.465
  - traffic light：0.423
  - person：0.385
  - person：0.372
  - traffic light：0.358
  - car：0.319

### 03 貓狗

- 原圖：`yolo_03_pets_original.jpg`（1280×960）
- 偵測結果圖：`yolo_03_pets_detected.jpg`
- 圖片來源：https://commons.wikimedia.org/wiki/File:December_2008_sleeping_cat_and_dog.jpg
- 偵測統計：cat × 1、bed × 1、dog × 1（共 3 個物件）
- 逐項結果（類別：信心度）：
  - cat：0.737
  - bed：0.733
  - dog：0.515

### 04 桌面物品

- 原圖：`yolo_04_desktop_original.jpg`（640×480）
- 偵測結果圖：`yolo_04_desktop_detected.jpg`
- 圖片來源：http://images.cocodataset.org/val2014/COCO_val2014_000000083036.jpg
- 偵測統計：person × 4、laptop × 2、chair × 2、cup × 1、tv × 1（共 10 個物件）
- 逐項結果（類別：信心度）：
  - laptop：0.868
  - person：0.845
  - laptop：0.842
  - cup：0.830
  - tv：0.799
  - person：0.738
  - chair：0.646
  - person：0.584
  - person：0.574
  - chair：0.526

### 05 機車

- 原圖：`yolo_05_motorcycle_original.jpg`（1280×720）
- 偵測結果圖：`yolo_05_motorcycle_detected.jpg`
- 圖片來源：https://commons.wikimedia.org/wiki/File:Yellow_BMW_motorcycle_(Unsplash).jpg
- 偵測統計：motorcycle × 1（共 1 個物件）
- 逐項結果（類別：信心度）：
  - motorcycle：0.865

## 影像去背（2 種主體）

### 01 人物

- 原圖：`bg_01_original.jpg`（1280×720）
- 去背結果（透明背景 PNG）：`bg_01_removed.png`
- 圖片來源：https://ultralytics.com/images/zidane.jpg
- 實際使用方法：rembg（U2-Net）（rembg 2.0.94 預設模型已改為 bria-rmbg（977 MB），在本機 6 GB 記憶體上限下推論會 OOM，故執行時指定 rembg 的 u2net session，與專案文件所述 U2-Net 一致；模型首次執行自動下載約 168 MB）
- 透明像素比例：56.0%（alpha < 16 的像素佔比，驗證背景確實被移除）

### 02 貓狗

- 原圖：`bg_02_original.jpg`（1280×960）
- 去背結果（透明背景 PNG）：`bg_02_removed.png`
- 圖片來源：https://commons.wikimedia.org/wiki/File:December_2008_sleeping_cat_and_dog.jpg
- 實際使用方法：rembg（U2-Net）（rembg 2.0.94 預設模型已改為 bria-rmbg（977 MB），在本機 6 GB 記憶體上限下推論會 OOM，故執行時指定 rembg 的 u2net session，與專案文件所述 U2-Net 一致；模型首次執行自動下載約 168 MB）
- 透明像素比例：56.1%（alpha < 16 的像素佔比，驗證背景確實被移除）

## 備註

- 安裝注意：新版 rembg 需以 `pip install "rembg[cpu]"` 安裝才會包含 onnxruntime 後端，只裝 `rembg` 會出現 "No onnxruntime backend found" 錯誤。
- 圖片版權：Wikimedia Commons 圖片依其原始授權（CC BY-SA / CC0）使用，報告引用時請保留來源連結；COCO 圖片來自 COCO val2014 資料集；Ultralytics 範例圖來自 ultralytics.com。