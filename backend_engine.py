import sqlite3
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI()

# --- 1. إعداد قاعدة البيانات ---
def init_db():
    conn = sqlite3.connect('qurem_data.db')
    cursor = conn.cursor()
    cursor.execute('''CREATE TABLE IF NOT EXISTS users (
                        user_id INTEGER PRIMARY KEY AUTOINCREMENT, 
                        username TEXT UNIQUE, 
                        coins_balance INTEGER DEFAULT 0)''')
    conn.commit()
    conn.close()

init_db()

# --- 2. المسارات (Endpoints) ---

# مسار لجلب الرصيد (الخطوة الجديدة)
@app.get("/get_user_coins/{user_id}")
def get_user_coins(user_id: int):
    conn = sqlite3.connect('qurem_data.db')
    cursor = conn.cursor()
    cursor.execute("SELECT coins_balance FROM users WHERE user_id = ?", (user_id,))
    result = cursor.fetchone()
    conn.close()
    if result:
        return {"coins_balance": result[0]}
    else:
        raise HTTPException(status_code=404, detail="المستخدم غير موجود")

# مسار لتسجيل المستخدم (الذي كان عندك سابقاً)
class UserAuth(BaseModel):
    username: str

@app.post("/register/")
def register(user: UserAuth):
    conn = sqlite3.connect('qurem_data.db')
    cursor = conn.cursor()
    try:
        cursor.execute("INSERT INTO users (username, coins_balance) VALUES (?, ?)", (user.username, 0))
        conn.commit()
        return {"message": "تم إنشاء الحساب بنجاح"}
    except:
        return {"error": "اسم المستخدم موجود مسبقاً"}
    finally:
        conn.close()