
import sqlite3
from aiogram import Bot, Dispatcher, executor, types
import os

# 从环境变量读取机器人 Token
API_TOKEN = os.getenv("API_TOKEN")

bot = Bot(token=API_TOKEN)
dp = Dispatcher(bot)

# 初始化数据库
conn = sqlite3.connect("accounting.db")
cursor = conn.cursor()
cursor.execute('''CREATE TABLE IF NOT EXISTS records
                  (id INTEGER PRIMARY KEY AUTOINCREMENT,
                   amount REAL,
                   note TEXT,
                   user_id INTEGER,
                   created TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
conn.commit()

# /start 指令
@dp.message_handler(commands=["start"])
async def send_welcome(message: types.Message):
    await message.reply("📒 欢迎使用记账机器人！\n输入示例：\n/add 50 早餐\n/list 查看记录\n/total 总金额")

# /add 指令
@dp.message_handler(commands=["add"])
async def add_record(message: types.Message):
    try:
        parts = message.text.split(maxsplit=2)
        amount = float(parts[1])   # 金额
        note = parts[2] if len(parts) > 2 else ""   # 备注
        cursor.execute("INSERT INTO records (amount, note, user_id) VALUES (?, ?, ?)",
                       (amount, note, message.from_user.id))
        conn.commit()
        await message.reply(f"✅ 已添加：{amount} 元 - {note}")
    except Exception:
        await message.reply("❌ 格式错误，请输入：/add 金额 备注")

# /list 指令
@dp.message_handler(commands=["list"])
async def list_records(message: types.Message):
    cursor.execute("SELECT amount, note, created FROM records WHERE user_id=? ORDER BY id DESC LIMIT 10",
                   (message.from_user.id,))
    rows = cursor.fetchall()
    if not rows:
        await message.reply("📭 暂无记录")
    else:
        msg = "\n".join([f"{r[2]} | {r[0]} 元 | {r[1]}" for r in rows])
        await message.reply(f"📋 最近记录：\n{msg}")

# /total 指令
@dp.message_handler(commands=["total"])
async def total_amount(message: types.Message):
    cursor.execute("SELECT SUM(amount) FROM records WHERE user_id=?", (message.from_user.id,))
    total = cursor.fetchone()[0]
    total = total if total else 0
    await message.reply(f"💰 总金额：{total} 元")

# 启动机器人
if __name__ == "__main__":
    executor.start_polling(dp, skip_updates=True)
