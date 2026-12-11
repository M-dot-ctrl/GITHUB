# QR Roll Call

A simple attendance (roll call) system made with Python and Flask.

- The teacher types a class name and shows a **QR code** on the screen.
- Students **scan the QR code** with their phones and type their name and student ID.
- The teacher's page shows the list of students who checked in (it refreshes every 10 seconds) and can **download the list as CSV**.
- The home page lists the existing classes with how many students are present.
- Empty input shows a warning message, and a class that does not exist shows a friendly 404 page.
- The same student ID cannot check in twice for the same class.

Made by Min Thway as a learning project. It runs on your own laptop (not published online).

## Screenshots

| Home: start a class + list of classes | Class page: QR code + attendance list |
|---|---|
| ![Home](docs/screenshots/01-index.png) | ![Class page](docs/screenshots/02-class-qr-page.png) |

| Student check-in (phone) | Done (phone) | Already checked in (phone) |
|---|---|---|
| ![Check in](docs/screenshots/03-checkin-mobile.png) | ![Done](docs/screenshots/04-done-mobile.png) | ![Already checked in](docs/screenshots/05-already-checked-in-mobile.png) |

A friendly "404 not found" page is shown for a class that does not exist: ![404](docs/screenshots/06-404.png)

The screenshots use example classes and students. The address and times in them come from the computer that took them.

## Tech stack

- Python 3 + [Flask](https://flask.palletsprojects.com/) - the web app (one file: `app.py`)
- SQLite (Python's built-in `sqlite3`) - the database
- [qrcode](https://pypi.org/project/qrcode/) - makes the QR code image
- [Bootstrap 5](https://getbootstrap.com/) (CSS from a CDN) - layout and components: navbar, cards, forms, table, badges, alerts, list group
- A small `static/style.css` - brand touches: gradient header, QR glow, avatar initials, checkmark animation
- No JavaScript

## How to run (Windows)

Open a terminal (PowerShell or Command Prompt) in this folder, then:

1. Make a virtual environment:
   ```
   python -m venv venv
   ```
2. Install the packages:
   ```
   venv\Scripts\python -m pip install -r requirements.txt
   ```
3. Start the app:
   ```
   venv\Scripts\python app.py
   ```

The terminal prints: **Open this on your laptop: http://192.168.x.x:5000**
Open that address in your browser. (Mac/Linux: use `venv/bin/python` instead of `venv\Scripts\python`.)

To stop the app, press **Ctrl + C** in the terminal.

### Tips

- The **phone and the laptop must be on the same Wi-Fi**.
- If the phone cannot open the page, Windows Firewall may be blocking Python.
  When Windows asks "Allow Python to communicate on networks?", tick **Private networks** and click **Allow access**.
  Or: Windows Security → Firewall & network protection → Allow an app through firewall → allow Python.

## Files

```
app.py              all the Python code
templates/          HTML pages (index, class, checkin, done, 404)
static/style.css    small stylesheet for brand touches (Bootstrap 5 does the rest)
tests/test_app.py   short tests (run with: venv\Scripts\python -m pytest)
docs/               screenshots and WALKTHROUGH.md
attendance.db       the database file (created automatically)
```

## Future ideas

- A QR code that changes every 30 seconds, so a photo of it can't be shared
- A teacher login
- Show "late" for students who check in after a set time
- Publish it online (for example on Render)

## License

MIT - see [LICENSE](LICENSE).

---

# 日本語

## これは何？

Python と Flask で作った、シンプルな出席管理システムです。

- 先生がクラス名を入力すると、画面に **QRコード** が表示されます。
- 学生はスマホで **QRコードを読み取り**、名前と学籍番号を入力して出席します。
- 先生の画面には出席した学生の一覧が表示され（10秒ごとに自動更新）、**CSVでダウンロード**できます。
- 同じ学籍番号は、同じクラスで2回出席できません。

Min Thway が学習用に作りました。自分のパソコンで動かします（ネットには公開していません）。

## 動かし方（Windows）

このフォルダでターミナル（PowerShell など）を開いて、次の順に実行します。

1. 仮想環境を作る： `python -m venv venv`
2. 必要なものをインストールする： `venv\Scripts\python -m pip install -r requirements.txt`
3. アプリを起動する： `venv\Scripts\python app.py`

ターミナルに **Open this on your laptop: http://192.168.x.x:5000** と表示されるので、そのアドレスをブラウザで開きます。
止めるときは **Ctrl + C** を押します。

### ヒント

- **スマホとパソコンを同じWi-Fi** につないでください。
- スマホでページが開けない場合は、WindowsファイアウォールがPythonをブロックしているかもしれません。
  「Python の通信を許可しますか？」と聞かれたら、**プライベート ネットワーク** にチェックを入れて **アクセスを許可する** を押してください。

## 今後のアイデア

- 30秒ごとに変わるQRコード（写真を送っても使えないようにする）
- 先生のログイン
- 決めた時間より後に出席した学生を「遅刻」にする
- ネットへの公開（例：Render）

## ライセンス

MIT（[LICENSE](LICENSE) を見てください）
