# YOLO26n 即時偵測

`main.py` 開 USB 相機逐幀跑 YOLO26n 偵測並即時顯示標註；`convertonnx.py` 一次性把 `.pt` 匯出成 `.onnx`。

## 文件圖（兩張，合起來逐敘述覆蓋程式碼）

| 圖 | 內容 |
|---|---|
| [元件與產物圖](docs/architecture/yolo-components.html) | 資料依賴與模型血緣；每個框的 sublabel 寫行號，`SRC n` 標章可點到 pinned commit 的該行 |
| [控制流圖](docs/architecture/yolo-control.html) | 執行順序與**全部終止路徑**（isOpened 假、ret 假、按 q、資源釋放），含 4 個 guided chapters |

- 型別化來源（可編輯重產）：`docs/architecture/*.json`
- 交付收據、IR↔HTML 對應查證、重新產生指令：[docs/architecture/README.md](docs/architecture/README.md)

## 覆蓋率是可執行的證明，不是自述

```bash
cd docs/architecture
python3 coverage-check.py ../.. yolo-components.architecture.json yolo-control.workflow.json
# ground truth : 34 條 ast 敘述（main.py 31、convertonnx.py 3）
#   main.py 覆蓋 31/31   convertonnx.py 覆蓋 3/3   → 100% 對得上（exit 0）
```

ground truth 由 `ast` 抓出每一條真實敘述；任何敘述未被任一框引用、或任何單行引用落到空行/註解，腳本即非零退出。

## 執行

```bash
uv sync                       # 依賴：opencv-python>=4.13.0.92、ultralytics>=8.4.60（Python>=3.14）
uv run python convertonnx.py  # 一次性：yolo26n.pt -> yolo26n.onnx（half=True）
uv run python main.py         # 開相機迴圈，按 q 結束
```

`*.pt` 與 `*.onnx` 被 `.gitignore` 排除，不會進版控，需自行放在 repo 根目錄。

## 查證到的事實

- `convertonnx.py` 註解寫「生成 yolo26n.engine」，但 `format="onnx"`，實際產物是 `yolo26n.onnx`
- 圖中**不宣稱** ONNX Runtime / execution provider / GPU：`main.py` 沒有這些字樣，且本機無法驗證 provider
- `onnxruntime 1.26.0` 存在於 `.venv`，但**不在 `uv.lock`**（`torch` 有）——環境與鎖檔不同步
