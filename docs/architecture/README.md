# 架構圖交付說明（Archify）

來源：本 repo 的真實程式碼。產生工具：Archify agent skill v2.17（`tt-a1i/archify`）。
**兩張圖合起來逐敘述覆蓋 `main.py` 與 `convertonnx.py`，且圖上沒有任何 code 無法背書的宣稱。**

## 檔案清單

| 檔案 | 說明 |
|---|---|
| `yolo-components.architecture.json` | 元件與產物圖的型別化 IR（含 15 筆 SRC 錨點） |
| `yolo-components.html` | 元件圖產物（自包含互動 HTML） |
| `yolo-control.workflow.json` | 控制流圖 IR（schema v2，11 框 12 邊，主幹單向前進） |
| `yolo-control.html` | 控制流圖產物（含 4 個 guided chapters） |
| `coverage-check.py` | **覆蓋率證明**：用 ast 逐條核對 |

## 覆蓋宣稱（可執行，不是自述）

```bash
cd docs/architecture
python3 coverage-check.py ../.. yolo-components.architecture.json yolo-control.workflow.json
```

```
ground truth : 34 條 ast 敘述（main.py 31、convertonnx.py 3）
SRC 錨點     : 15 筆（architecture IR）
  main.py          覆蓋 31/31  全部覆蓋
  convertonnx.py   覆蓋  3/3   全部覆蓋
結論： 100% 對得上
```

規則：ground truth 由 `ast` 抓出每一條真實敘述；覆蓋 = 該敘述的起點行被任一框引用；
單行引用必須命中敘述行（指向空行/註解即判幽靈引用而失敗），區間引用可跨越空行但必須至少含一個敘述起點。
退出碼非 0 即代表覆蓋不完整。

證明工具本身也被釘住（避免「收據正確但工具被改」）：

```
coverage-check.py  sha256 c852025855be6b7c5f73598d73aae9066976a94b14711a7bdb8332690f51b71c   4,720 B
```

行尾已在 `.gitattributes` 以 `text eol=lf` 釘死（本目錄五個檔案 CRLF 計數為 0），
因此以上 SHA-256 在任何機器 clone 後都成立；否則 Windows 的 `core.autocrlf=true`
會在 checkout 時改寫行尾、使雜湊漂移。

## 兩張圖的分工

- **元件圖 `yolo-components.html`**：資料依賴與產物血緣。每個框的 sublabel 直接寫行號，`SRC n` 標章可點到該 commit 的該行。
- **控制流圖 `yolo-control.html`**：執行順序與**全部終止路徑**。`L<n>` = main.py，`conv L<n>` = convertonnx.py。

## 箭頭慣例（全圖統一）

一律使用**資料流慣例**：箭頭指向「被餵入的一方」。

- 實線 = 主要路徑；虛線 = 一次性／開機時／非同步關係
- 元件圖的橘色虛線框 = `main.py` 進程範圍；框外（`Webcam`、兩個權重檔）為進程外資源
- 控制流圖的紅色例外泳道 = 三條終止路徑；`否 · 下一幀` 是迴圈返回邊
- **任何節點都不允許有進無出**（否則在資料流慣例下等於宣稱資料死在那裡）

## 交付收據

### 元件圖 `yolo-components.html`

```
deliver            ok=true   checksPassed 9/9   composition showcase=pass   errors=0  warnings=0
specification      sha256 84e070edfaa7263142035c40ea1afa8ed3b4cf0e8536b84b12126492f05dd9bc   7,692 B
artifact           sha256 5e603ffa7e0147b02c077a3fcff4aaefd851a50e63e640968e45b275c15dc006   715,064 B
repository evidence  verified=true  simonmkkk/yolo @ 28f1171c55e6fdd6d749f1b3c3041c4cff0dc04c  references=15
visual-check       ok=true   status=pass   diagnostics=[]
                   1440x900 / 1600x1000 / 1920x1080 / 2048x1320 皆 scrollHeight == innerHeight（無溢出）
                   最小投影字體 9.00px（門檻 6px）
```

### 控制流圖 `yolo-control.html`

```
deliver            ok=true   checksPassed 9/9   composition showcase=pass   errors=0  warnings=0
specification      sha256 ab05e334b028552954ee5f62ad4b5771281a875fbfad9f707786cd93ed840c6c   7,685 B
artifact           sha256 9355677bb50cf3bc843d4bd2925ff352ff9b8290f214cb0a08434d35f165b46b   720,889 B
visual-check       ok=true   status=pass   diagnostics=[]   （四視窗同上，最小投影字體 8.00px）
```

## IR ↔ HTML 對應（已用程式查證）

| IR | `diagram_type` | HTML | 內嵌證據 |
|---|---|---|---|
| `yolo-components.architecture.json` | `architecture` v1 | `yolo-components.html` | `archify-guided-views-data`（2 個 views）+ `archify-source-evidence-data`（15 筆 SRC，含 `github.com/simonmkkk/yolo/blob/28f1171c…` 連結） |
| `yolo-control.workflow.json` | `workflow` v2 | `yolo-control.html` | `archify-guided-views-data`（`spine/exits/loop/offline`）；**無 evidence 區塊**，因 workflow schema 無 `sources` 欄位，行號改放 sublabel |

兩份 HTML 均不含對方 IR 的任何資料（交叉污染檢查通過）。

## 三層聲明的差別

1. `deliver` 證明確定性產物檢查（schema、SVG 有限性、正交箭頭、標籤淨空、交叉、走廊、容器邊框、路線節奏、圖例淨空）
2. `visual-check` 證明真實瀏覽器在四個桌面視窗下的包含與可讀性
3. `coverage-check.py` 證明圖與 code 的**敘述級對應完整性**（這是本次新增、可重跑的證明）

知覺性檢視由人類簽；自動收據的 `visualReview` 欄位保持 `pending`。

## 修護紀錄（誠實版）

1. 首輪 18 錯：free placement 未給 `pos` → 補座標與 viewBox
2. `label-route-clearance` 0px（門檻 4px）→ 依收據只改一條邊的進出邊
3. `viewer/viewport-overflow` 1440×900 溢出 26px → 先減冗餘文字與壓縮縱向間距，未縮字級
4. **語意修正**：`ONNX Runtime ⇢ yolo26n.onnx`（存取慣例）與 `yolo26n.pt → convertonnx.py`（資料流慣例）混用 → 全圖統一為資料流
5. **斷頭節點**：`ONNX Runtime` 兩進零出 → 補回程邊；首輪報 3 錯（平行邊共走廊），改由節點下方繞行
6. **SRC 指向空行**：驗證器只保證該行存在，不保證該行是標籤所說的事 → 逐筆人工比對後修正
7. **最終重構**：為達成 100% 覆蓋，寫下 `coverage-check.py` 以 `ast` 作 ground truth，並把「推斷性元件」（ONNX Runtime、execution provider、GPU）全部移出圖面，控制流改由獨立 workflow 圖承載；workflow v2 編譯器要求主幹單向前進，故把 6 欄主幹收斂為 5 欄並改用區間引用以守住 6px 可讀性下限；圖例改用符合本專案的中文詞（渲染器預設為 "Agent Logic" 等通用詞）

全程未使用 `overflow: hidden`、未縮小字級、未裁切內容、未省略任何敘述。

## 重新產生

```bash
# 於 archify skill 目錄（例如 ~/.pi/agent/skills/archify）
node bin/archify.mjs validate architecture <name>.architecture.json --repo-root <本 repo> --quality showcase --json
node bin/archify.mjs deliver  architecture <name>.architecture.json <name>.html --repo-root <本 repo> --quality showcase --json
node bin/archify.mjs validate workflow  <name>.workflow.json --quality showcase --json
node bin/archify.mjs deliver  workflow  <name>.workflow.json <name>.html --quality showcase --json
node bin/archify.mjs visual-check <name>.html --json

# 在本目錄
python3 coverage-check.py ../.. yolo-components.architecture.json yolo-control.workflow.json
```

`deliver` 會驗證 IR 的 SHA-256；改過 JSON 就必須重新 deliver，否則 HTML 與 IR 不一致。
