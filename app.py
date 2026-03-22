from flask import Flask, render_template, request, redirect, session
import sqlite3
import random
import cv2
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
app.secret_key = "secret123"

# -------- DATABASE --------
def init_db():
    conn = sqlite3.connect("database.db")
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT,
        password TEXT
    )
    """)

    conn.commit()
    conn.close()

init_db()

def get_db():
    return sqlite3.connect("database.db")

# -------- REGISTER --------
@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = generate_password_hash(request.form['password'])

        db = get_db()
        cursor = db.cursor()
        cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", (username, password))
        db.commit()

        return redirect('/')

    return render_template("register.html")

# -------- LOGIN --------
@app.route('/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        db = get_db()
        cursor = db.cursor()
        cursor.execute("SELECT * FROM users WHERE username=?", (username,))
        user = cursor.fetchone()

        if user and check_password_hash(user[2], password):
            session['user'] = username

            otp = str(random.randint(100000, 999999))
            session['otp'] = otp
            print("OTP:", otp)

            return redirect('/otp')
        else:
            return "Invalid Login ❌"

    return render_template("login.html")

# -------- OTP --------
@app.route('/otp', methods=['GET', 'POST'])
def otp():
    if request.method == 'POST':
        if request.form['otp'] == session.get('otp'):
            return redirect('/face')
        else:
            return "Wrong OTP ❌"

    return render_template("otp.html")

# -------- FACE --------
@app.route('/face')
def face():
    return face_auth()

def face_auth():
    face_cascade = cv2.CascadeClassifier(
        cv2.data.haarcascades + 'haarcascade_frontalface_default.xml'
    )

    cap = cv2.VideoCapture(0)

    while True:
        ret, frame = cap.read()
        gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)

        faces = face_cascade.detectMultiScale(gray, 1.3, 5)

        cv2.imshow("Face Scan", frame)

        if len(faces) > 0:
            cap.release()
            cv2.destroyAllWindows()
            return redirect('/dashboard')

        if cv2.waitKey(1) & 0xFF == 27:
            break

    cap.release()
    cv2.destroyAllWindows()
    return "Access Denied ❌"

# -------- DASHBOARD --------
@app.route('/dashboard')
def dashboard():
    if 'user' in session:
        return render_template("dashboard.html", user=session.get('user'))
    return redirect('/')

# -------- LOGOUT --------
@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')

# -------- RUN --------
if __name__ == "__main__":
    print("Server Running...")
    app.run(debug=True)