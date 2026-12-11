# Walkthrough - how QR Roll Call works (for Min)

## Big picture

1. Teacher opens `http://<laptop IP>:5000` and types a class name, e.g. "Python Basics".
2. The browser goes to `/class/Python Basics`. This page shows a QR code.
3. The QR code contains the link `http://<laptop IP>:5000/checkin/Python Basics`.
4. A student scans it, types name + student ID, and presses **Check in**.
5. The app saves one row in the SQLite table `attendance` and shows "Thank you ...".
6. The teacher's page reloads every 10 seconds, so new students appear in the list. **Download CSV** saves the list as a file.

## app.py, top to bottom

| Part | What it does |
|---|---|
| `import ...` | Loads the tools: `csv` (write CSV), `io` (file in memory), `socket` (find the IP), `sqlite3` (database), `datetime` (current time), `qrcode` (QR pictures), Flask (web pages). |
| `DATABASE = "attendance.db"` | The name of the database file. |
| `get_lan_ip()` | Finds the laptop's Wi-Fi address. It "connects" a UDP socket to 8.8.8.8 (no data is sent) and asks which local address would be used. If there is no network, it returns `127.0.0.1`. |
| `LAN_IP = get_lan_ip()` | Finds the address once when the app starts. |
| `get_db()` | Opens `attendance.db` and creates the `classes` table (saved class names) and the `attendance` table if they don't exist. `row_factory = sqlite3.Row` lets us write `row["name"]`. The table has `UNIQUE (class_name, student_id)`. |
| `checkin_link(class_name)` | Builds the link that goes inside the QR code: `http://<LAN_IP>:5000/checkin/<class name>`. `url_for` makes the `/checkin/...` part. |
| `index()` at `/` | Shows `index.html`. When the form is sent (POST), it reads the class name, saves it in the `classes` table and redirects to the class page. An empty or too long name shows a warning. If the class already exists, it just opens it. On GET it also lists all classes with how many students are present (a LEFT JOIN + COUNT). |
| `class_page()` at `/class/<class_name>` | If the class is not in the `classes` table, shows the 404 page. Otherwise reads all students of this class from the database (oldest first) and shows `class.html` with the QR code, the link and the list. |
| `qr_image()` at `/class/<class_name>/qr.png` | Makes the QR picture with `qrcode.make(...)`, saves it into memory (`io.BytesIO`) and sends it as a PNG. `class.html` shows it with `<img>`. |
| `checkin()` at `/checkin/<class_name>` | First checks the class exists (otherwise 404). GET shows the form (`checkin.html`). POST reads student ID and name. If one is empty or too long, it shows the form again with a warning. Otherwise it tries to INSERT the row with the current time. If the UNIQUE rule is broken, SQLite raises `IntegrityError`, and we show "already checked in". |
| `download_csv()` at `/class/<class_name>/csv` | Reads the students, writes them with Python's `csv` module, and sends the file as a download. `utf-8-sig` makes Excel show Japanese names correctly. |
| `not_found()`, `page_not_found()` | Show the friendly `404.html` page with status 404, for unknown classes and unknown addresses.
| `if __name__ == "__main__":` | Runs only when you start `python app.py`. Prints the big "Open this on your laptop" line and starts the server on port 5000 for all network devices (`host="0.0.0.0"`). |

## The HTML pages (templates/)

- `base.html` - the shared top bar and the `<main>` area. Other pages "extend" it.
- `index.html` - one form with the class name.
- `class.html` - has `<meta http-equiv="refresh" content="10">` so the browser reloads it every 10 seconds. Shows the QR image, the link, the student table and the Download CSV link. `s.time[11:19]` shows only the clock part (HH:MM:SS) of the time.
- `checkin.html` - the student's form (name, student ID).
- `done.html` - shows a green ✓ for success or an orange ! for a problem, plus the message.

The design uses **Bootstrap 5** (CSS loaded from a CDN in `base.html`; no Bootstrap JavaScript). It uses the navbar, grid, cards, floating form inputs, buttons, table, badges, alerts and list group. `static/style.css` is a small file for brand touches only: the gradient navbar and button, the glowing QR frame, avatar circles and the animated checkmark.

The pages are: `index.html` (start a class + list of classes with present counts), `class.html`, `checkin.html`, `done.html` and `404.html` (friendly not-found page). The footer says "© 2026 Min Thway".

## tests/test_app.py

Four short tests: create a class, check in, duplicate check-in is blocked, CSV contains the student.
Each test uses an empty temporary database, so tests don't change your real `attendance.db`.
Run: `venv\Scripts\python -m pytest`

## Simple words for technical terms

- **Route**: a URL and the function that answers it (`@app.route(...)`).
- **GET / POST**: GET = open a page. POST = send a form.
- **SQLite**: a small database saved in one file.
- **UNIQUE**: a database rule that does not allow the same combination twice.

## Interview questions

**1. What does this project do?**
EN: It is a QR attendance system. The teacher shows a QR code, students scan it and check in with their name and student ID, and the teacher sees the list and can download it as CSV.
JP: QRコードを使った出席管理システムです。先生がQRコードを表示し、学生が読み取って名前と学籍番号を入力して出席します。先生は一覧を見て、CSVでダウンロードできます。

**2. Why did you make it?**
EN: Taking attendance by hand takes time. I wanted a simple system I could build and understand fully with Python, Flask and SQLite.
JP: 手作業の出席確認は時間がかかるからです。Python、Flask、SQLiteで、自分で全部理解できるシンプルなシステムを作りたかったです。

**3. How does the QR code work with a phone?**
EN: When the app starts, it finds the laptop's Wi-Fi IP address. The QR code contains a link like `http://192.168.1.20:5000/checkin/Python`. Because the server listens on 0.0.0.0, a phone on the same Wi-Fi can open it.
JP: アプリが起動するとき、パソコンのWi-FiのIPアドレスを調べます。QRコードには `http://192.168.1.20:5000/checkin/Python` のようなリンクが入っています。サーバーは0.0.0.0で待ち受けるので、同じWi-Fiのスマホから開けます。

**4. How do you stop the same student checking in twice?**
EN: The table has `UNIQUE (class_name, student_id)`. If the same student ID is inserted again for the same class, SQLite raises an error, and I catch it and show "already checked in".
JP: テーブルに `UNIQUE (class_name, student_id)` を付けています。同じクラスで同じ学籍番号をもう一度入れるとSQLiteがエラーを出すので、それを捕まえて「すでに出席済み」と表示します。

**5. Why SQLite?**
EN: It is small, it is part of Python, and the data is saved in one file. I don't need to install a database server.
JP: 小さく、Pythonに標準で入っていて、データは1つのファイルに保存されます。データベースサーバーをインストールする必要がありません。

**6. Why is there no JavaScript?**
EN: I wanted to keep it simple and focus on Python. The class page uses `<meta http-equiv="refresh" content="10">`, so the browser reloads it every 10 seconds and new students appear.
JP: シンプルにして、Pythonに集中したかったからです。クラスのページは `<meta http-equiv="refresh" content="10">` で10秒ごとに再読み込みされ、新しい学生が表示されます。

**7. What are the weak points?**
EN: There is no teacher login, and the QR code doesn't change, so someone could send a photo of it to a friend who is absent. Also, students type their own name and ID, so it is not checked.
JP: 先生のログインがなく、QRコードも変わらないので、欠席している友達に写真を送ると出席できてしまいます。また、学生が自分で名前と学籍番号を入力するので、正しいかどうかは確認していません。

**8. What would you add next?**
EN: A QR code that changes every 30 seconds, a teacher login, a "late" status, and publishing it online.
JP: 30秒ごとに変わるQRコード、先生のログイン、「遅刻」の表示、ネットへの公開です。
