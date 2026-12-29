# iPhone 離線版

內容和主程式一樣，做成可以「加入主畫面」的網頁 App。安裝時連一次網路，之後不用網路。
不需要 Mac、Xcode、開發者帳號，也不會過期。Claude 網站上的版本是另外一份，互不影響。

## 放上網路（只做一次）

GitHub repo → Settings → Pages → Source 選「Deploy from a branch」→ 分支選 `main`、資料夾選 `/ (root)` → Save。
網址：https://rayzhang0201.github.io/snow-animal-puzzle/ios-offline/

## 裝到小孩的 iPhone

1. 手機先連 Wi-Fi 或熱點，用 **Safari** 打開上面的網址。
2. 等最上面出現「下載好了」。
3. 分享鈕 →「加入主畫面」。
4. **還連著網路時**，從主畫面的圖示打開一次，等到出現「可以離線玩了」。
5. 開飛航模式，把 App 滑掉重開，確認能玩、有聲音。

超過 20 秒沒有資料會顯示「下載失敗」，按「重試」即可。

沒有聲音：檢查靜音開關和音量；「設定 → 輔助使用 → 朗讀內容（語音內容）→ 聲音」確認有中文（台灣）語音，沒有就趁有網路時下載。

不要刪掉主畫面的圖示，貼紙會一起刪除。

## 更新

改完遊戲後執行 `python3 ios-offline/src/build.py`，推上 GitHub。
手機連網打開 App，出現「有新版本了」按「更新」。貼紙會保留。

- `src/`：打包程式和外殼。`index.html`、`sw.js` 是產生出來的，不要直接改。
- 測試：`python3 tests/offline.py`（會真的關掉伺服器再玩）
- 字型：justfont 粉圓（SIL OFL 1.1，見 `huninn-LICENSE.txt`），只包含遊戲用到的字。
