import os
from datetime import datetime

LOG_DIR = "logs"
LOG_FILE = os.path.join(LOG_DIR, "system.log")

def write_log(username_or_id, action, detail=""):
    """
    Basit loglama fonksiyonu.
    Her işlem şu formatta kaydedilir:
    [2025-09-23 20:10:12] [murat] [Giriş] → Başarılı giriş
    """
    os.makedirs(LOG_DIR, exist_ok=True)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    line = f"[{timestamp}] [{username_or_id}] [{action}] → {detail}\n"
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(line)

def read_logs(limit=100):
    try:
        with open("logs/system.log", "r", encoding="utf-8") as f:
            lines = f.readlines()
        return lines[-limit:]  # son N satırı al
    except FileNotFoundError:
        return []
