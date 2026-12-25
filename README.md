# 信用卡挑選器

依用途、年費與願意配合的條件（帳戶扣繳、切換方案、登錄、資產），試算台灣各銀行信用卡每月實際回饋並排序。純靜態網頁，沒有後端。

## 檔案

- `index.html`：網頁與試算邏輯
- `data/cards.json`：卡片資料
- `data/changes.json`：權益異動紀錄
- `manifest.webmanifest`、`sw.js`、`icons/`：加到主畫面與離線開啟
- `scripts/validate.py`：資料格式檢查，更新後先執行 `python3 scripts/validate.py`

## 開啟網站

Settings → Pages → Source 選 Deploy from a branch → `main`、`/ (root)`。

本機預覽：`python3 -m http.server`，再開 http://localhost:8000

## cards.json 欄位

- `src`：`official` 已讀過銀行頁面；`media` 依比較網站整理
- `checked`：該卡最後成功查核日
- `who`：限定身分或車主才能申請；`brand`：聯名通路，使用者選了該用途就會列出
- `rules[].who`：該回饋限特定車主；`rules[].not`：不適用的指定百貨
- `income`：申請所需年收入（萬元），查到才填
- `fee.level`：`easy` 可長期免年費、`first` 首年免但次年條件待查、`pay` 要繳、`unknown` 待查
- `rules[]`：`c` 適用用途、`r` 合計回饋率（%）、`base` 不受上限影響的部分、`cap` 每月加碼上限（元）、`g` 共用上限的群組、`min` 門檻、`needs` 需配合條件、`asset` 資產門檻（萬元）、`from`／`until` 適用期間

權益過了 `until` 就不列入試算，網頁會標示「權益已到期，待更新」。

資料僅供參考，申辦前以銀行公告為準。
