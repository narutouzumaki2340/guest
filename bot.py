# -*- coding: utf-8 -*-
"""
🥷 NARUTO GUEST GENERATOR v1.0 (Complete)
• Max limit 9999
• Cancel button during process
• All logs → Log Channel only
• Reply Keyboard UI
• Full token delivery
"""

import hmac
import hashlib
import re
import httpx
import requests
import string
import random
import json
import time
import os
import sys
import uuid
import threading
import asyncio
import sqlite3
import traceback
from datetime import datetime, timezone
from typing import Dict, Optional, List, Any, Tuple

from Crypto.Cipher import AES
from Crypto.Util.Padding import pad
import urllib3
import socket

from telegram import (
    Update, InlineKeyboardButton, InlineKeyboardMarkup,
    ReplyKeyboardMarkup, KeyboardButton, BotCommand
)
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    MessageHandler, filters, ContextTypes, ConversationHandler
)
from telegram.constants import ParseMode

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
try:
    import urllib3.util.connection as _u3_conn
    _u3_conn.allowed_gai_family = lambda: socket.AF_INET
except Exception:
    pass

# ==================== CONFIG ====================
CURRENT_DIR = os.path.dirname(os.path.abspath(__file__))
ACCOUNTS_DIR = os.path.join(CURRENT_DIR, "ACCOUNT")
ACCOUNTS_JSON = os.path.join(ACCOUNTS_DIR, "NARUTO GUEST Account.json")
ACCOUNTS_TXT = os.path.join(ACCOUNTS_DIR, "NARUTO GUEST Account.txt")
DB_FILE = os.path.join(CURRENT_DIR, "naruto_bot.db")
LOG_FILE = os.path.join(CURRENT_DIR, "bot.log")

BOT_TOKEN = "9167640889:AAFcXB3XYkMpLj1czJYysoOInd8lAIKA0Mc"
ADMIN_IDS = [7258915451]
LOG_CHANNEL_ID = -1005600320124

BOT_NAME = "NARUTO GUEST GENERATOR"
BOT_VERSION = "1.0.0"
DEV_NAME = "NARUTO UZUMAKI"
DEV_TELEGRAM = "https://t.me/Naruto_Uzumaki2675"
SUPPORT_CHANNEL = "https://t.me/Naruto_Uzumaki2675"

NAME_PREFIX = "NARUTO_"
MAX_ACCOUNTS = 9999


class Config:
    ACCOUNTS_FILE = ACCOUNTS_JSON
    ACCOUNTS_TXT = ACCOUNTS_TXT
    API_HEX_KEY = "2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3"
    API_SECRET_KEY = "2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3"
    AES_KEY = b"4>!?DMF*4U+:T$.4"
    AES_IV = b"tru1*eN!tIC.b}j~"
    CLIENT_SECRET = "2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3"
    APP_ID = 100067
    RELEASE_VER = "OB56"
    GAME_VERSION = "1.135.3"
    GAME_VERSION_CODE = "2019121489"
    GA_SV = "1794926872"
    UNITY_VERSION = "2018.4.12f1"
    URL_GUEST_REGISTER = "https://100067.connect.garena.com/api/v2/oauth/guest:register"
    URL_TOKEN_GRANT = "https://100067.connect.garena.com/api/v2/oauth/guest/token:grant"
    REGION_LANG = {
        "BD": "bn", "IND": "hi", "PK": "ur", "SG": "en", "ID": "id",
        "ME": "ar", "CIS": "ru", "TH": "th", "EU": "en", "US": "en",
        "SAC": "es", "LK": "en", "VN": "vi", "BR": "pt", "NA": "en"
    }
    BRAND = "NARUTO"
    PASSWORD_PREFIX = "NARUTO"
    NICK_PREFIX = NAME_PREFIX


REGION_LIST = ["BD", "IND", "PK", "SG", "ID", "ME", "TH", "EU", "US", "SAC", "LK", "VN", "BR", "NA", "CIS"]

REGIONAL_IPS = {
    "BD": ["103.145.210.140", "103.191.178.178", "103.191.179.228", "103.205.180.12", "103.108.144.50"],
    "IND": ["103.212.144.10", "49.36.128.45", "106.51.72.18", "117.211.89.20"],
    "ME": ["178.130.120.15", "82.167.12.33", "212.100.220.14"],
    "SG": ["103.252.112.5", "118.189.15.22", "165.225.112.44"],
    "ID": ["103.10.66.12", "180.252.88.19", "114.124.200.55"],
    "PK": ["110.37.224.15", "182.185.120.25"],
}

DEVICES = [
    ("samsung SM-E135F", "Android OS 14 / API-34 (UP1A.231005.007/E135FXXSEEZE2)", "Mali-G52",
     "OpenGL ES 3.2 v1.r38p1-01bet0-mbs2v41_0.6d20ec041e51b2f2d25dfc265586ebe8"),
]

USER_AGENTS = [
    "GarenaMSDK/4.0.44(samsung SM-E135F;Android 14;bn;BD;app 1.135.3 2019121489;)",
    "GarenaMSDK/4.0.44(Samsung SM-E135F;Android 14;en;BD;app 1.135.3 2019121489;)",
]

FIELD_22 = bytes.fromhex(
    "474752450101010074020000a1c032da9739fca9d42675b36ae2d8bb1eb62363db9e9aacf5e31b69bba429f196af2a8d"
    "07fc613241718f7b614109fa3ad737f74ed07d8102719606abe4a08b9535b4edebc820f32a71b5ec6c13691b95ff26dc"
    "3fc04c7b56961743ba398580cc82fe653005f417a05814f4d9a724a4b0c88954c141c765de7ee4833cf72db56cb65b04"
    "1440fbc85cb901eb6a8c391989645e18233d40eb488411d71cda9af027b9746d05a8d4eafa737db9dd4a876eee8ccb5a"
    "7d76ae9ac3c786a2e601bc0ebd50696a34b3b0e0e6ba74b4608cd73b3a513acda9eddc05d23dad74b4840d99e1c7abb7"
    "d880c1519806124ba63aeda42a5658e45b7311d5a7d0e1d1e17c95bb83c9f23c6d5ffa32ef2aa1314084727fff95704f"
    "5194e2f79cd02c5dd5407a31fade65f53246d7f1f2672ebad8ecbd5cef2f55358f20307b80642f2b694bb34bb51a3eeb"
    "f615f9e0dc8157f15adea4fb1187daeaf11141c5f4299bdfebf5da802ffcaa2d2c1dcda0ecba2af2fb95a03a93a60189"
    "508f1d55a3e8759fc12f1589a40be776f941250127a3a4c50cfb3c5272201181c615a479ff73b269f4d0ad427ec9579fe"
    "c714ce46821db1285f3aa6c4ac08c18d209dd1db665c497f24926fb63ffc299236bc12b8b0a8eec7b02fa1bd2a0d163b"
    "52520706a96aeda5b715144ad6f43760ac1b8e64d5513c4eb0a7beb8f1fc45acc92a8f7cee77fee3e3411a94fb81921a"
    "b347a61284d2031899677a0efe11a4fa40a46e53ff3d9e1e333de215eeaab16d8f16885c45f1a11cf28d4fe3d08f58d3"
    "4a0a326bb9bc4374fc5ebf3f8df781630b04d106791397c26a37f891aeb1722b72c3c21789f0753d63d508b2705d62a4b"
    "5671aefae8e902c041dea04bdbf71523a85bbbb3798e162133017d4751665cd1f6f3959dd5d48d7873541b8c0ade5731"
    "e94b8177f6b089"
)

KEYSTREAM = bytes([0x30,0x30,0x30,0x32,0x30,0x31,0x37,0x30,0x30,0x30,0x30,0x30,0x32,0x30,0x31,0x37,
                   0x30,0x30,0x30,0x30,0x30,0x32,0x30,0x31,0x37,0x30,0x30,0x30,0x30,0x30,0x32,0x30])

_VERSION_CONFIG_CACHE: Dict[str, Tuple[str, str, str, str, str]] = {}
_VERCFG_SIGN_CACHE: Dict[str, str] = {"IND": "1.763c4ba554933976", "BD": "1.d730388340c30660", "SG": "1.f03abb0051baf3c6"}
DEFAULT_VERCFG_SIGN = "1.d730388340c30660"
_HTTP_REL_OVERRIDE: Dict[str, str] = {}
_FIELD_102_BYTES = bytes.fromhex("4a521717585a5f0848530e170e58110d173a5d0508545c730914076a1507525b436b5a0162")
_FILE_LOCK = threading.Lock()

# Cancel flags — per user
cancel_flags: Dict[int, bool] = {}


# ==================== LOGGING ====================
def log(msg: str):
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(f"[{now_str()}] {msg}\n")
    except Exception:
        pass


def log_err(msg: str, exc: Exception = None):
    try:
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(f"[{now_str()}] ERROR: {msg}\n")
            if exc:
                f.write(traceback.format_exc() + "\n")
    except Exception:
        pass


def now_str() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")


def _ensure_account_dir():
    try:
        os.makedirs(ACCOUNTS_DIR, exist_ok=True)
    except Exception:
        pass


# ==================== DATABASE ====================
def init_db():
    conn = sqlite3.connect(DB_FILE, check_same_thread=False)
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS users (
        user_id INTEGER PRIMARY KEY,
        username TEXT, first_name TEXT,
        first_seen TEXT, last_seen TEXT,
        total_generated INTEGER DEFAULT 0,
        banned INTEGER DEFAULT 0,
        ban_reason TEXT DEFAULT '',
        is_admin INTEGER DEFAULT 0
    )""")
    c.execute("""CREATE TABLE IF NOT EXISTS accounts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER, uid TEXT, password TEXT,
        account_name TEXT, region TEXT, status TEXT,
        jwt_token TEXT, access_token TEXT, account_id TEXT,
        created_at TEXT
    )""")
    c.execute("""CREATE TABLE IF NOT EXISTS logs (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER, action TEXT, detail TEXT, created_at TEXT
    )""")
    conn.commit()
    conn.close()


def _db_connect():
    return sqlite3.connect(DB_FILE, timeout=30, check_same_thread=False)


def db_log(user_id: int, action: str, detail: str = ""):
    try:
        conn = _db_connect(); c = conn.cursor()
        c.execute("INSERT INTO logs (user_id, action, detail, created_at) VALUES (?,?,?,?)",
                  (user_id, action, detail, now_str()))
        conn.commit(); conn.close()
    except Exception as e:
        log_err("db_log", e)


def db_track_user(user):
    try:
        conn = _db_connect(); c = conn.cursor()
        now = now_str()
        c.execute("SELECT user_id FROM users WHERE user_id = ?", (user.id,))
        is_new = c.fetchone() is None
        c.execute(
            "INSERT INTO users (user_id, username, first_name, first_seen, last_seen, is_admin) "
            "VALUES (?,?,?,?,?,?) "
            "ON CONFLICT(user_id) DO UPDATE SET username=?, first_name=?, last_seen=?",
            (user.id, user.username or "", user.first_name or "", now, now,
             1 if user.id in ADMIN_IDS else 0,
             user.username or "", user.first_name or "", now)
        )
        conn.commit(); conn.close()
        return is_new
    except Exception as e:
        log_err("db_track_user", e)
        return False


def db_record_account(user_id: int, acc: Dict[str, Any]):
    try:
        conn = _db_connect(); c = conn.cursor()
        c.execute(
            "INSERT INTO accounts (user_id, uid, password, account_name, region, status, "
            "jwt_token, access_token, account_id, created_at) VALUES (?,?,?,?,?,?,?,?,?,?)",
            (user_id, acc.get("uid"), acc.get("password"),
             acc.get("Account_name", acc.get("name")), acc.get("region"),
             acc.get("status"), acc.get("jwt_token"),
             acc.get("access_token"), acc.get("account_id"), now_str())
        )
        c.execute("UPDATE users SET total_generated = total_generated + 1 WHERE user_id = ?", (user_id,))
        conn.commit(); conn.close()
    except Exception as e:
        log_err("db_record_account", e)


def db_is_banned(user_id: int) -> bool:
    try:
        conn = _db_connect(); c = conn.cursor()
        c.execute("SELECT banned FROM users WHERE user_id = ?", (user_id,))
        r = c.fetchone(); conn.close()
        return bool(r and r[0])
    except Exception:
        return False


def db_ban_user(user_id: int, reason: str = "") -> bool:
    try:
        conn = _db_connect(); c = conn.cursor()
        c.execute("UPDATE users SET banned = 1, ban_reason = ? WHERE user_id = ?", (reason, user_id))
        affected = c.rowcount; conn.commit(); conn.close()
        return affected > 0
    except Exception:
        return False


def db_unban_user(user_id: int) -> bool:
    try:
        conn = _db_connect(); c = conn.cursor()
        c.execute("UPDATE users SET banned = 0, ban_reason = '' WHERE user_id = ?", (user_id,))
        affected = c.rowcount; conn.commit(); conn.close()
        return affected > 0
    except Exception:
        return False


def db_get_all_users() -> List[Tuple]:
    try:
        conn = _db_connect(); c = conn.cursor()
        c.execute("SELECT user_id, username, first_name, total_generated, banned FROM users ORDER BY last_seen DESC")
        rows = c.fetchall(); conn.close()
        return rows
    except Exception:
        return []


def db_get_user(user_id: int):
    try:
        conn = _db_connect(); c = conn.cursor()
        c.execute("SELECT * FROM users WHERE user_id = ?", (user_id,))
        r = c.fetchone(); conn.close()
        return r
    except Exception:
        return None


def db_get_user_accounts(user_id: int, limit: int = 20) -> List[Tuple]:
    try:
        conn = _db_connect(); c = conn.cursor()
        c.execute("SELECT uid, password, account_name, region, status, created_at FROM accounts "
                  "WHERE user_id = ? ORDER BY id DESC LIMIT ?", (user_id, limit))
        rows = c.fetchall(); conn.close()
        return rows
    except Exception:
        return []


def db_get_account(uid: str):
    try:
        conn = _db_connect(); c = conn.cursor()
        c.execute("SELECT * FROM accounts WHERE uid = ? ORDER BY id DESC LIMIT 1", (uid,))
        r = c.fetchone(); conn.close()
        return r
    except Exception:
        return None


def db_get_global_stats() -> Dict[str, Any]:
    try:
        conn = _db_connect(); c = conn.cursor()
        c.execute("SELECT COUNT(*) FROM users"); total_users = c.fetchone()[0]
        c.execute("SELECT COUNT(*) FROM users WHERE banned = 1"); banned_users = c.fetchone()[0]
        c.execute("SELECT COUNT(*) FROM accounts"); total_accounts = c.fetchone()[0]
        c.execute("SELECT region, COUNT(*) FROM accounts GROUP BY region ORDER BY COUNT(*) DESC")
        by_region = c.fetchall()
        c.execute("SELECT COUNT(*) FROM accounts WHERE status = 'ACTIVE'"); active = c.fetchone()[0]
        c.execute("SELECT user_id, first_name, total_generated FROM users ORDER BY total_generated DESC LIMIT 10")
        top_users = c.fetchall(); conn.close()
        return {"total_users": total_users, "banned_users": banned_users,
                "total_accounts": total_accounts, "active_accounts": active,
                "by_region": by_region, "top_users": top_users}
    except Exception:
        return {"total_users": 0, "banned_users": 0, "total_accounts": 0,
                "active_accounts": 0, "by_region": [], "top_users": []}


# ==================== PROTOBUF HELPERS ====================
def encode_varint(n: int) -> bytes:
    if n < 0: return b""
    res = bytearray()
    while True:
        towrite = n & 0x7F; n >>= 7
        if n: res.append(towrite | 0x80)
        else: res.append(towrite); break
    return bytes(res)


def decode_varint(data: bytes, offset: int) -> Tuple[Optional[int], int]:
    result = 0; shift = 0
    while offset < len(data):
        b = data[offset]; offset += 1
        result |= (b & 0x7F) << shift
        if not (b & 0x80): return result, offset
        shift += 7
        if shift > 64: return None, offset
    return None, offset


def decode_protobuf_dict(data: bytes) -> dict:
    result: Dict[str, Any] = {}; offset = 0
    while offset < len(data):
        tag, offset = decode_varint(data, offset)
        if tag is None: break
        wt = tag & 0x07; fn = str(tag >> 3)
        if wt == 0:
            val, offset = decode_varint(data, offset)
            result[fn] = {"type": "int", "data": val}
        elif wt == 2:
            length, offset = decode_varint(data, offset)
            if length is None or offset + length > len(data): break
            vb = data[offset:offset + length]; offset += length
            try: result[fn] = {"type": "str", "data": vb.decode("utf-8")}
            except: result[fn] = {"type": "bytes", "data": vb}
        elif wt == 1:
            if offset + 8 > len(data): break
            offset += 8
        elif wt == 5:
            if offset + 4 > len(data): break
            offset += 4
        else: break
    return result


def create_proto(fields: Dict[Any, Any]) -> bytes:
    buf = bytearray()
    for fn in sorted(int(k) for k in fields.keys()):
        value = fields[fn] if fn in fields else fields.get(str(fn))
        if value is None: continue
        if isinstance(value, bool):
            buf.extend(encode_varint((fn << 3) | 0)); buf.extend(encode_varint(int(value)))
        elif isinstance(value, int):
            buf.extend(encode_varint((fn << 3) | 0)); buf.extend(encode_varint(value))
        elif isinstance(value, str):
            enc = value.encode("utf-8")
            buf.extend(encode_varint((fn << 3) | 2)); buf.extend(encode_varint(len(enc))); buf.extend(enc)
        elif isinstance(value, (bytes, bytearray)):
            buf.extend(encode_varint((fn << 3) | 2)); buf.extend(encode_varint(len(value))); buf.extend(value)
        elif isinstance(value, dict):
            sub = create_proto(value)
            buf.extend(encode_varint((fn << 3) | 2)); buf.extend(encode_varint(len(sub))); buf.extend(sub)
    return bytes(buf)


def aes_encrypt(data: bytes) -> bytes:
    cipher = AES.new(Config.AES_KEY, AES.MODE_CBC, Config.AES_IV)
    return cipher.encrypt(pad(data, AES.block_size))


def _rel_candidates(release_v: str) -> List[str]:
    rv = str(release_v or "OB56").strip() or "OB56"
    return ["OB56" if rv == "OB55" else rv]


# ==================== VERSION CONFIG ====================
def fetch_version_config(region: str = "BD", session: Optional[requests.Session] = None):
    reg = region.upper()
    if reg in _VERSION_CONFIG_CACHE: return _VERSION_CONFIG_CACHE[reg]
    app_version = "1.135.1"; s = session or requests.Session()
    _ps_pkg = "com.garena.game.ffi" if reg == "IND" else "com.dts.freefireth"
    try:
        ps = s.get(f"https://play.google.com/store/apps/details?id={_ps_pkg}&hl=en&gl=US",
                   headers={"User-Agent": "Mozilla/5.0"}, timeout=3, verify=False)
        if ps.status_code == 200:
            matches = re.findall(r'\[\[\["(\d+\.\d+\.\d+)"\]\]', ps.text)
            if matches:
                best = max(matches, key=lambda v: tuple(int(x) for x in v.split(".")))
                if tuple(int(x) for x in best.split(".")) >= (1, 135, 1):
                    app_version = best
    except Exception: pass
    lang = Config.REGION_LANG.get(reg, "en")
    url = (f"https://version.ggwhitehawk.com/live/ver.php?version={app_version}"
           f"&lang={lang}&device=android&channel=android&appstore=googleplay"
           f"&region={reg}&whitelist_version=1.3.0&whitelist_sp_version=1.0.0")
    res = ("OB56", "1.135.3", "https://loginbp.ppmainecoonghj.com/",
           "https://ffmconnect.ppmainecoonghj.com", app_version)
    try:
        r = s.get(url, timeout=5, verify=False)
        if r.status_code == 200:
            j = r.json()
            server_url = j.get("server_url") or "https://loginbp.ppmainecoonghj.com/"
            remote_version = j.get("remote_version") or "1.135.3"
            latest_release = j.get("latest_release_version") or "OB56"
            gops = [u.strip() for u in j.get("gop_url", "").split(";") if u.strip()]
            gop_1 = gops[0] if gops else "https://ffmconnect.ppmainecoonghj.com"
            if j.get("vercfg_sign") and reg not in _VERCFG_SIGN_CACHE:
                _VERCFG_SIGN_CACHE[reg] = str(j["vercfg_sign"])
            res = (latest_release, remote_version, server_url, gop_1, app_version)
    except Exception: pass
    _VERSION_CONFIG_CACHE[reg] = res
    return res


# ==================== CLIENT PROFILE ====================
_REAL_CLIENT_PROFILE = {
    8: "Android OS 14 / API-34 (UP1A.231005.007/E135FXXSEEZE2)",
    9: "Handheld", 10: "airtel", 12: 1672, 13: 750, 14: "338",
    15: "ARMv7 VFPv3 NEON | 2002 | 8", 16: 3702, 17: "Mali-G52",
    18: "OpenGL ES 3.2 v1.r38p1-01bet0-mbs2v41_0.6d20ec041e51b2f2d25dfc265586ebe8",
    24: "Handheld", 25: "samsung SM-E135F", 41: "airtel",
    57: "7428b253defc164018c604a1ebbfebdf", 60: 52037, 61: 5355, 62: 3723,
    63: 3, 64: 5483, 65: 52037, 66: 5483, 67: 52037,
    74: "/data/app/com.dts.freefireth-luEmAzOfnaLrcevaINXDzw==/lib/arm64",
    77: "2005116b63d621a3d42d55a46afff998|/data/app/com.dts.freefireth-luEmAzOfnaLrcevaINXDzw==/base.apk",
    94: "KqsHT3Yeqo3RLRl8efNiL3aL/1SHwlSrtK0DwNAqdkNBQz70TeVy+icaIwuR3UK4b65Uf3IG5xBFEv0uu+jQZI+rOYCmNCsXjJT4QcZaYgoaaUGG",
    96: '{"cur_rate":null,"support_etc2":false}', 104: 53792, 105: 1,
    106: "https://dl-bs.ggpolarbear.com/live/ABHotUpdates/|https://core-bs.ggpolarbear.com/live/ABHotUpdates/|6a424c8e961f5b2ca2bb70259b5a2685",
    107: DEFAULT_VERCFG_SIGN, 108: FIELD_22,
}


def build_login_and_data_payloads(access_token, open_id, platform, game_version,
                                  lang_code="en", region="BD", client_ip=None,
                                  device_id=None, device_profile=None,
                                  client_version_code=None):
    device_id = device_id or f"Google|{uuid.uuid4()}"
    plat_str = str(platform)
    plat_int = int(platform) if str(platform).isdigit() else 4
    now_str_val = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M:%S")
    reg_upper = region.upper()
    if not client_ip or client_ip == "direct":
        ip_pool = REGIONAL_IPS.get(reg_upper, REGIONAL_IPS["BD"])
        client_ip = random.choice(ip_pool)
    major_login = dict(_REAL_CLIENT_PROFILE)
    major_login[107] = _VERCFG_SIGN_CACHE.get(reg_upper, DEFAULT_VERCFG_SIGN)
    major_login.update({
        3: now_str_val, 4: "free fire", 5: 1 if plat_str in ("1", "4") else plat_int,
        7: Config.GAME_VERSION, 11: "CarrierDataNetwork", 19: device_id,
        20: client_ip, 21: lang_code, 22: str(open_id), 23: plat_str,
        26: reg_upper, 29: str(access_token), 30: 1, 42: "Cellular",
        73: 1, 76: 1, 78: 3, 79: 2, 81: "64",
        83: str(client_version_code or Config.GAME_VERSION_CODE),
        85: 3, 86: "OpenGLES2", 87: 8191, 88: plat_int,
        92: random.randint(8000, 18000), 93: "android", 95: 111107,
        97: 1, 98: 1, 99: plat_str, 100: plat_str,
        102: _FIELD_102_BYTES, 108: FIELD_22,
    })
    if reg_upper == "IND":
        major_login[57] = "dd9d4c174e0472d34b7fd34bd5924bc9"
        major_login[73] = 3
        major_login[74] = "/data/app/~~OlJmIW-Yzl-44x2WnJP4Nw==/com.garena.game.ffi-_eDk_pQQMiFk1YUeqwJBvQ==/lib/arm64"
        major_login[76] = 3
        major_login[77] = "dd9d4c174e0472d34b7fd34bd5924bc9|/data/app/~~OlJmIW-Yzl-44x2WnJP4Nw==/com.garena.game.ffi-_eDk_pQQMiFk1YUeqwJBvQ==/base.apk"
        major_login[90] = "Mumbai"; major_login[91] = "A"
        major_login[106] = "https://dl-tata.freefireind.in/live/ABHotUpdates/|https://core-tata.freefireind.in/live/ABHotUpdates/|dff941d41e6e3a9e76f05ed71fdc8d87"
    gld = dict(major_login); gld[99] = "0"; gld[103] = 1
    return aes_encrypt(create_proto(major_login)), aes_encrypt(create_proto(gld))


# ==================== NAME GENERATION ====================
SUPER_DIGITS = "РЂ░┬╣┬▓┬│РЂ┤РЂхРЂХРЂиРЂИРЂ╣"
SINGLE_SYMBOLS = [
    'Рўє', 'РўЁ', 'РюД', 'Рюд', 'РюЕ', 'Рюф', 'РюФ', 'Рюг', 'РюГ', 'Рю«', 'Рю»', 'Рю░',
    'РЎА', 'РЎЦ', 'РЮц', 'РЮЦ', 'РЮд', 'РЮД', 'сѓЮ', 'сђЁ', 'сђє', 'РЂѓ', 'Рђ╗', 'РЂЉ',
    'Рђа', 'РђА', 'Рђб', 'РђБ', 'РЮђ', 'РЮЂ', 'РЮЃ', 'РЮё', 'РЮЁ', 'РЮє', 'РЮЄ', 'РЮѕ', 'РЮЅ', 'РЮі', 'РЮІ',
    'Рєњ', 'Рєљ', 'РєЉ', 'РєЊ', 'Рєћ', 'РєЋ', 'Ръћ', 'РъЎ', 'РъЏ', 'Ръю', 'РъЮ', 'Ръъ', 'РъЪ', 'Ръа', 'РъА',
    'сђй', 'сђ░', 'сђю', '№йъ', 'РЅѕ', 'Рѕъ', 'РЎф', 'РЎФ', 'РЎг', 'РЎЕ'
]


def _to_super_digits(s: str) -> str:
    return "".join(SUPER_DIGITS[int(ch)] if ch.isdigit() else ch for ch in s)


def _symbol_chunk(count: int) -> str:
    return "".join(random.choices(SINGLE_SYMBOLS, k=count)) if count > 0 else ""


def generate_naruto_name(prefix: str = None) -> str:
    base = (prefix or NAME_PREFIX).strip()
    if not base.endswith("_"):
        base = base + "_"
    mode = random.randint(1, 4)
    if mode == 1:
        return f"{base}{_symbol_chunk(random.randint(1, 4))}"
    elif mode == 2:
        sym = _symbol_chunk(random.randint(1, 3))
        sup = _to_super_digits("".join(random.choices(string.digits, k=random.randint(2, 4))))
        return f"{base}{sym}{sup}"
    elif mode == 3:
        sup = _to_super_digits("".join(random.choices(string.digits, k=random.randint(2, 4))))
        sym = _symbol_chunk(random.randint(1, 3))
        return f"{base}{sup}{sym}"
    else:
        s1 = _symbol_chunk(random.randint(1, 2))
        sup = _to_super_digits("".join(random.choices(string.digits, k=random.randint(1, 3))))
        s2 = _symbol_chunk(random.randint(1, 2))
        return f"{base}{s1}{sup}{s2}"


def generate_password() -> str:
    return hashlib.sha256((str(uuid.uuid4()) + str(time.time()) + str(random.random())).encode()).hexdigest().upper()


# ==================== GARENA CLIENT ====================
class GarenaClient:
    def __init__(self, session=None):
        self.session = session or requests.Session()
        self.last_error = ""

    @staticmethod
    def _unity_headers(host_hdr, rver, auth_token=""):
        hdrs = {
            "Host": host_hdr, "Accept": "*/*", "Accept-Encoding": "deflate, gzip",
            "Content-Type": "application/x-www-form-urlencoded", "ReleaseVersion": rver,
            "User-Agent": f"UnityPlayer/{Config.UNITY_VERSION} (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
            "X-GA": "v1 1", "X-GA-SV": str(int(time.time())),
            "X-Unity-Version": Config.UNITY_VERSION,
        }
        if auth_token: hdrs["Authorization"] = f"Bearer {auth_token}"
        return hdrs

    def register_account(self, password, gop_url, app_version, retries=3):
        url = Config.URL_GUEST_REGISTER
        body = {"app_id": Config.APP_ID, "client_type": 2, "password": password, "source": 2}
        data_str = json.dumps(body, separators=(",", ":"))
        sig = hmac.new(Config.API_SECRET_KEY.encode(), data_str.encode(), hashlib.sha256).hexdigest()
        for att in range(retries):
            headers = {
                "Host": "100067.connect.garena.com", "Accept": "application/json",
                "Accept-Encoding": "gzip", "Connection": "Keep-Alive",
                "Content-Type": "application/json; charset=utf-8",
                "User-Agent": random.choice(USER_AGENTS),
                "Authorization": f"Signature {sig}",
            }
            try:
                resp = self.session.post(url, headers=headers, data=data_str, verify=False, timeout=10)
                if resp.status_code == 200:
                    rj = resp.json()
                    uid = rj.get("data", {}).get("uid") or rj.get("uid")
                    if uid:
                        self.last_error = ""; return int(uid)
                    self.last_error = "guest:register missing uid"
                elif resp.status_code == 429 or "too_many_requests" in resp.text:
                    time.sleep(random.uniform(0.4, 1.2)); continue
                else:
                    self.last_error = f"guest:register HTTP {resp.status_code}"
            except Exception as e:
                self.last_error = f"err: {e}"
            time.sleep(0.15 * (att + 1))
        return None

    def grant_token(self, uid, password, gop_url, app_version, retries=3):
        url = Config.URL_TOKEN_GRANT
        body = {"uid": uid, "password": password, "client_id": Config.APP_ID,
                "client_secret": Config.CLIENT_SECRET, "client_type": 2, "response_type": "token"}
        for att in range(retries):
            headers = {
                "Host": "100067.connect.garena.com", "Accept": "application/json",
                "Accept-Encoding": "gzip", "Connection": "Keep-Alive",
                "Content-Type": "application/json; charset=utf-8",
                "User-Agent": random.choice(USER_AGENTS),
            }
            try:
                resp = self.session.post(url, headers=headers, json=body, verify=False, timeout=10)
                if resp.status_code == 200:
                    data = resp.json().get("data", {})
                    if "open_id" in data and "access_token" in data: return data
                    self.last_error = "token:grant bad body"
                elif resp.status_code == 429:
                    time.sleep(random.uniform(0.3, 0.8)); continue
                else:
                    self.last_error = f"token:grant HTTP {resp.status_code}"
            except Exception as e:
                self.last_error = f"err: {e}"
            time.sleep(0.15 * (att + 1))
        return None

    def major_register(self, release_v, access_token, open_id, name, game_version,
                       login_url, lang="en", prefix=None):
        base = login_url.rstrip("/"); url = f"{base}/MajorRegister"
        host_hdr = base.replace("https://", "").replace("http://", "").split("/")[0]
        field14 = bytes(ord(c) ^ KEYSTREAM[i % 32] for i, c in enumerate(open_id))
        tag = (prefix or NAME_PREFIX).strip()
        candidates = [name, f"{tag}{''.join(random.choices(string.ascii_uppercase + string.digits, k=5))}"]
        for cand in candidates:
            fields = {1: cand, 2: access_token, 3: open_id, 5: 102000007, 6: 4, 7: 1, 13: 1,
                      14: field14, 15: lang, 16: 2, 20: game_version, 21: 1, 22: FIELD_22}
            payload = aes_encrypt(create_proto(fields))
            dirty = False
            for rver in _rel_candidates(release_v):
                hdrs = self._unity_headers(host_hdr, rver)
                for _ in range(2):
                    try:
                        with httpx.Client(verify=False, follow_redirects=True) as hx:
                            resp = hx.post(url, headers=hdrs, content=payload, timeout=10.0)
                        if resp.status_code == 200:
                            _HTTP_REL_OVERRIDE[host_hdr] = rver
                            return cand
                        low = resp.text.lower()
                        if "dirty" in low or "exist" in low or "invalid" in low:
                            dirty = True; break
                        if resp.status_code in (401, 500): break
                    except Exception: pass
                    time.sleep(0.1)
                if dirty: break
        return None

    def major_login(self, payload, login_url, release_version, retries=3):
        base = login_url.rstrip("/"); url = f"{base}/MajorLogin"
        host_hdr = base.replace("https://", "").replace("http://", "").split("/")[0]
        for _ in range(retries):
            for rver in _rel_candidates(release_version):
                hdrs = self._unity_headers(host_hdr, rver)
                try:
                    with httpx.Client(verify=False, follow_redirects=True) as hx:
                        resp = hx.post(url, headers=hdrs, content=payload, timeout=8.0)
                    if resp.status_code in (401, 500): continue
                    if resp.status_code != 200 or len(resp.content) < 40: break
                    if b"Protection Bypass" in resp.content or b"account banned" in resp.content.lower():
                        return None
                    best, best_score, best_off = None, -1, 0
                    for off in [0, 64, 48, 32, 80, 16, 128, 8, 96, 60, 56, 40, 24, 20, 12, 4]:
                        if off >= len(resp.content): continue
                        cand = decode_protobuf_dict(resp.content[off:])
                        if not cand: continue
                        keys = set(cand.keys())
                        has_jwt = ("8" in keys) or (8 in keys)
                        has_url = ("10" in keys) or (10 in keys)
                        score = len(cand) + (100 if has_jwt else 0) + (50 if has_url else 0)
                        if score > best_score: best, best_score, best_off = cand, score, off
                        if has_jwt and has_url: break
                    if best and (("8" in best) or (8 in best)):
                        _HTTP_REL_OVERRIDE[host_hdr] = rver
                        best["__RAW_HEX__"] = resp.content.hex()
                        best["__OFFSET__"] = best_off
                        return best
                except Exception: time.sleep(0.05)
        return None

    def choose_region(self, region, jwt_token, login_url, release_version):
        base = login_url.rstrip("/"); url = f"{base}/ChooseRegion"
        host_hdr = base.replace("https://", "").replace("http://", "").split("/")[0]
        payload = aes_encrypt(create_proto({1: region.upper()}))
        for rver in _rel_candidates(release_version):
            hdrs = self._unity_headers(host_hdr, rver, jwt_token)
            try:
                with httpx.Client(verify=False, follow_redirects=True) as hx:
                    r = hx.post(url, headers=hdrs, content=payload, timeout=6.0)
                if r.status_code == 200: _HTTP_REL_OVERRIDE[host_hdr] = rver; return True
                if r.status_code not in (401, 500): return False
            except Exception: return False
        return False

    def get_login_data(self, payload, jwt_token, server_url, release_version):
        base = server_url.rstrip("/"); url = f"{base}/GetLoginData"
        host_hdr = base.replace("https://", "").replace("http://", "").split("/")[0]
        for rver in _rel_candidates(release_version):
            hdrs = self._unity_headers(host_hdr, rver, jwt_token)
            try:
                with httpx.Client(verify=False, follow_redirects=True) as hx:
                    resp = hx.post(url, headers=hdrs, content=payload, timeout=10.0)
                if resp.status_code in (401, 500): continue
                if resp.status_code != 200 or len(resp.content) < 20: return None
                for off in [0, 64, 48, 32, 16, 8, 4]:
                    if off >= len(resp.content): continue
                    cand = decode_protobuf_dict(resp.content[off:])
                    if cand and any((k in cand or int(k) in cand) for k in ("6", "7", "14", "4", "1")):
                        _HTTP_REL_OVERRIDE[host_hdr] = rver; return cand
                return None
            except Exception: return None
        return None

    def choose_newbie_choice(self, access_token, jwt_token, login_url, release_version):
        auth_token = jwt_token or access_token
        payload = aes_encrypt(create_proto({1: 1, 2: 1, 3: 1}))
        base = login_url.rstrip("/"); url = f"{base}/ChooseNewbieChoice"
        host_hdr = base.replace("https://", "").replace("http://", "").split("/")[0]
        for rver in _rel_candidates(release_version):
            hdrs = self._unity_headers(host_hdr, rver, auth_token)
            try:
                with httpx.Client(verify=False, follow_redirects=True) as hx:
                    r = hx.post(url, headers=hdrs, content=payload, timeout=6.0)
                if r.status_code == 200: _HTTP_REL_OVERRIDE[host_hdr] = rver; return True
                if r.status_code not in (401, 500): return False
            except Exception: return False
        return False


# ==================== SAVE RECORDS ====================
def _save_account_record(data: Dict[str, Any]):
    _ensure_account_dir()
    filename = Config.ACCOUNTS_FILE
    with _FILE_LOCK:
        existing = []
        if os.path.exists(filename):
            try:
                with open(filename, "r", encoding="utf-8") as f:
                    content = json.load(f)
                    if isinstance(content, list): existing = content
            except Exception: existing = []
        for acc in existing:
            if str(acc.get("uid")) == str(data.get("uid")): return
        existing.append(data)
        try:
            tmp = filename + ".tmp"
            with open(tmp, "w", encoding="utf-8") as f:
                json.dump(existing, f, indent=2, ensure_ascii=False)
            os.replace(tmp, filename)
        except Exception as e:
            log_err("save json", e)


def _save_account_txt(uid: str, password: str, name: str, region: str):
    _ensure_account_dir()
    with _FILE_LOCK:
        try:
            exists = False
            if os.path.exists(Config.ACCOUNTS_TXT):
                with open(Config.ACCOUNTS_TXT, "r", encoding="utf-8") as f:
                    for l in f:
                        if l.strip().split(":")[0] == str(uid):
                            exists = True; break
            if not exists:
                with open(Config.ACCOUNTS_TXT, "a", encoding="utf-8") as f:
                    f.write(f"{uid}:{password}:{name}:{region}\n")
        except Exception as e:
            log_err("save txt", e)


def _write_batch_txt_file(accounts: List[Dict[str, Any]], filepath: str, user_info: dict = None) -> bool:
    """FULL TOKEN writer — no truncation"""
    try:
        with open(filepath, "w", encoding="utf-8") as f:
            f.write("╔══════════════════════════════════════════════════════════════╗\n")
            f.write("║         🥷 NARUTO GUEST GENERATOR — ACCOUNTS 🥷             ║\n")
            f.write("╚══════════════════════════════════════════════════════════════╝\n\n")
            f.write(f"📅 Generated : {now_str()}\n")
            f.write(f"🎯 Total     : {len(accounts)}\n")
            f.write(f"🔤 Prefix    : {NAME_PREFIX}\n")
            if user_info:
                f.write(f"👤 Requested by : {user_info.get('name', 'N/A')}\n")
                f.write(f"🆔 User ID   : {user_info.get('id', 'N/A')}\n")
            f.write("\n" + "=" * 62 + "\n\n")

            for i, acc in enumerate(accounts, 1):
                f.write(f"┌─ ACCOUNT #{i} {'─' * 46}\n")
                f.write(f"│ 🆔 UID         : {acc.get('uid', 'N/A')}\n")
                f.write(f"│ 🔑 Password    : {acc.get('password', 'N/A')}\n")
                f.write(f"│ 👤 Name        : {acc.get('Account_name', 'N/A')}\n")
                f.write(f"│ 🌍 Region      : {acc.get('region', 'N/A')}\n")
                f.write(f"│ 📊 Status      : {acc.get('status', 'N/A')}\n")
                f.write(f"│ 🕐 Created     : {acc.get('created', 'N/A')}\n")
                f.write(f"│ 🆔 Account ID  : {acc.get('account_id', 'N/A')}\n")
                f.write(f"│ 🎫 AccessToken : {acc.get('access_token', 'N/A')}\n")
                f.write(f"│ 🔐 JWT         : {acc.get('jwt_token', 'N/A')}\n")
                f.write(f"└{'─' * 58}\n\n")

            f.write("=" * 62 + "\n")
            f.write("🥷 Generated by NARUTO GUEST GENERATOR 🥷\n")
            f.write(f"📱 Support: {DEV_TELEGRAM}\n")
        return True
    except Exception as e:
        log_err("batch txt write", e)
        return False


# ==================== ACCOUNT GENERATOR ====================
class AccountGenerator:
    @classmethod
    def create_one(cls, region="BD", prefix=None, session=None,
                   custom_password=None, active_mode=True, status_cb=None,
                   user_id=None):
        api = GarenaClient(session)

        def _gd(rj, k):
            if not rj: return None
            v = rj.get(str(k))
            if isinstance(v, dict) and "data" in v: return v["data"]
            if k in rj and not isinstance(rj[k], dict): return rj[k]
            if isinstance(v, dict): return v.get("data")
            return None

        def is_cancelled():
            if user_id is not None:
                return cancel_flags.get(user_id, False)
            return False

        release_v, game_version, login_url, gop_url, app_version = fetch_version_config(region, api.session)
        lang = Config.REGION_LANG.get(region.upper(), "en")

        for _attempt in range(2):
            if is_cancelled(): return None
            try:
                password = custom_password or generate_password()
                if status_cb: status_cb(f"🔐 Registering guest account...")
                uid = api.register_account(password, gop_url, app_version)
                if not uid: continue
                if is_cancelled(): return None

                if status_cb: status_cb(f"🎫 Granting token...")
                tok = api.grant_token(uid, password, gop_url, app_version)
                if not tok: continue
                if is_cancelled(): return None

                open_id = tok["open_id"]; access_token = tok["access_token"]
                platform = tok.get("platform", 4)
                client_ip = random.choice(REGIONAL_IPS.get(region.upper(), REGIONAL_IPS["BD"]))
                device_id = f"Google|{uuid.uuid4()}"
                dev_tuple = random.choice(DEVICES)
                dev_prof = {"model": dev_tuple[0], "system_software": dev_tuple[1],
                            "gpu_renderer": dev_tuple[2], "gpu_version": dev_tuple[3]}

                if status_cb: status_cb(f"👤 Creating character name...")
                nick = generate_naruto_name(prefix)
                mreg_nick = api.major_register(release_v, access_token, open_id, nick,
                                                Config.GAME_VERSION, login_url, lang, prefix=prefix)
                if not mreg_nick: continue
                nick = mreg_nick
                if is_cancelled(): return None

                eff_rel = release_v or "OB56"
                eff_gv = Config.GAME_VERSION
                eff_cvc = Config.GAME_VERSION_CODE

                if status_cb: status_cb(f"🚪 Logging in...")
                res_json = None
                for _la in range(3):
                    if is_cancelled(): return None
                    mp, lp = build_login_and_data_payloads(
                        access_token, open_id, platform, eff_gv, lang, region, client_ip,
                        device_id=device_id, device_profile=dev_prof, client_version_code=eff_cvc)
                    res_json = api.major_login(mp, login_url, eff_rel)
                    if res_json and (("8" in res_json) or (8 in res_json)): break
                    time.sleep(0.01)
                if not res_json: continue

                jwt_token = _gd(res_json, 8)
                server_url_raw = _gd(res_json, 10)
                account_id = _gd(res_json, 1)
                if not jwt_token: continue

                if not server_url_raw:
                    if status_cb: status_cb(f"🌍 Setting region...")
                    api.choose_region(region, jwt_token, login_url, eff_rel)
                    for _la2 in range(3):
                        if is_cancelled(): return None
                        mp2, lp2 = build_login_and_data_payloads(
                            access_token, open_id, platform, eff_gv, lang, region, client_ip,
                            device_id=device_id, device_profile=dev_prof, client_version_code=eff_cvc)
                        res_json2 = api.major_login(mp2, login_url, eff_rel)
                        if res_json2 and (("10" in res_json2) or (10 in res_json2)):
                            res_json = res_json2; break
                        time.sleep(0.01)
                    jwt_token = _gd(res_json, 8) or jwt_token
                    server_url_raw = _gd(res_json, 10)
                    account_id = _gd(res_json, 1) or account_id

                if not server_url_raw: continue
                if region.upper() == "IND" and ("client.ind.freefiremobile.com" in str(server_url_raw)
                                                 or "ppmainecoonghj.com" in str(server_url_raw)):
                    server_url_raw = "https://clientbp.freefireind.in"

                if active_mode:
                    if status_cb: status_cb(f"⚡ Activating account...")
                    try: api.get_login_data(lp, jwt_token, server_url_raw, eff_rel)
                    except: pass
                    try: api.choose_newbie_choice(access_token, jwt_token, login_url, eff_rel)
                    except: pass
                    status_val = "ACTIVE"
                else:
                    status_val = "NON-ACTIVE"

                record = {
                    "uid": str(uid), "password": password,
                    "account_id": str(account_id or ""), "Account_name": nick,
                    "created": now_str(), "region": region.upper(),
                    "access_token": access_token, "status": status_val,
                    "jwt_token": jwt_token,
                }
                _save_account_record(record)
                _save_account_txt(str(uid), password, nick, region.upper())
                return record
            except Exception as e:
                log_err("create_one", e)
                time.sleep(0.05)
        return None


# ==================== UI / KEYBOARDS ====================
def main_reply_keyboard(is_admin=False):
    """Main reply keyboard — 1 name buttons"""
    rows = [
        [KeyboardButton("🚀 Generate Accounts")],
        [KeyboardButton("👤 Profile"), KeyboardButton("📁 My Accounts")],
        [KeyboardButton("ℹ️ About")],
    ]
    if is_admin:
        rows.append([KeyboardButton("🛡️ Admin Panel")])
    return ReplyKeyboardMarkup(rows, resize_keyboard=True, one_time_keyboard=False)


def cancel_reply_keyboard():
    """Keyboard shown DURING any process — only Cancel button"""
    return ReplyKeyboardMarkup(
        [[KeyboardButton("❌ Cancel Process")]],
        resize_keyboard=True, one_time_keyboard=False
    )


def kb_regions(count):
    rows = []; row = []
    for reg in REGION_LIST:
        row.append(InlineKeyboardButton(reg, callback_data=f"reg_{reg}_{count}"))
        if len(row) == 3: rows.append(row); row = []
    if row: rows.append(row)
    rows.append([InlineKeyboardButton("❌ Cancel", callback_data="cancel_process")])
    return InlineKeyboardMarkup(rows)


def kb_support():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("💬 Developer", url=DEV_TELEGRAM)],
        [InlineKeyboardButton("📢 Channel", url=SUPPORT_CHANNEL)],
    ])


def kb_admin():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton("📊 Global Stats", callback_data="adm_stats")],
        [InlineKeyboardButton("👥 Users List", callback_data="adm_users"),
         InlineKeyboardButton("🔍 User Check", callback_data="adm_check")],
        [InlineKeyboardButton("🚫 Ban User", callback_data="adm_ban"),
         InlineKeyboardButton("✅ Unban User", callback_data="adm_unban")],
        [InlineKeyboardButton("📢 Broadcast", callback_data="adm_broadcast")],
        [InlineKeyboardButton("📄 Logs", callback_data="adm_logs"),
         InlineKeyboardButton("🗑️ Clear Logs", callback_data="adm_clearlogs")],
        [InlineKeyboardButton("🔍 Account Details", callback_data="adm_acc"),
         InlineKeyboardButton("📁 All Accounts", callback_data="adm_allacc")],
        [InlineKeyboardButton("◀️ Back", callback_data="back_main")],
    ])


def kb_back():
    return InlineKeyboardMarkup([[InlineKeyboardButton("◀️ Back", callback_data="back_main")]])


def kb_admin_back():
    return InlineKeyboardMarkup([[InlineKeyboardButton("◀️ Admin Panel", callback_data="admin")]])


# ==================== BOT HANDLERS ====================
ASK_COUNT, ASK_BAN_ID, ASK_BAN_REASON, ASK_UNBAN_ID, ASK_CHECK_ID, ASK_BROADCAST, ASK_ACC_UID = range(7)
active_jobs: Dict[int, bool] = {}


def is_admin(uid: int) -> bool:
    return uid in ADMIN_IDS


def check_access(uid: int) -> Tuple[bool, str]:
    if is_admin(uid): return True, ""
    if db_is_banned(uid):
        return False, "🚫 <b>You are banned from using this bot.</b>\n\nContact the developer to appeal."
    return True, ""


async def _log_to_channel(bot, text: str):
    """Send log to channel (safe)"""
    try:
        await bot.send_message(chat_id=LOG_CHANNEL_ID, text=text, parse_mode=ParseMode.HTML)
    except Exception as e:
        log_err("log_channel", e)


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    is_new = db_track_user(user)
    ok, msg = check_access(user.id)
    if not ok:
        await update.message.reply_text(msg, parse_mode=ParseMode.HTML); return

    # New user → log channel
    if is_new:
        await _log_to_channel(context.bot,
            f"🆕 <b>NEW USER JOINED</b>\n\n"
            f"👤 Name : {user.first_name or 'N/A'}\n"
            f"📛 Username : @{user.username or 'N/A'}\n"
            f"🆔 ID : <code>{user.id}</code>\n"
            f"🕐 Time : {now_str()}"
        )

    text = (
        f"🥷 <b>{BOT_NAME}</b>\n"
        f"<code>v{BOT_VERSION}</code> — <i>Complete Guest Account Generator</i>\n\n"
        f"👋 Welcome, <b>{user.first_name}</b>!\n\n"
        f"🔥 Generate Free Fire guest accounts across <b>15+ regions</b>\n"
        f"🔤 Prefix: <code>{NAME_PREFIX}</code>\n"
        f"📁 File: <code>NARUTO GUEST Account.txt</code>\n"
        f"🎯 Max: <code>{MAX_ACCOUNTS}</code> accounts per batch\n\n"
        f"<b>✨ Features:</b>\n"
        f"  • ⚡ Fast batch generation (up to 9999)\n"
        f"  • 🎨 Stylized names\n"
        f"  • 📊 Profile &amp; stats\n"
        f"  • 📁 Auto file delivery\n"
        f"  • ❌ Cancel anytime\n"
        f"  • 🌍 Multi-region support\n\n"
        f"<i>Use the buttons below to begin:</i>"
    )
    await update.message.reply_text(
        text, parse_mode=ParseMode.HTML,
        reply_markup=main_reply_keyboard(is_admin(user.id))
    )


async def admin_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user; db_track_user(user)
    if not is_admin(user.id):
        await update.message.reply_text("⛔ <b>Unauthorized</b>\n\nThis command is for administrators only.",
                                         parse_mode=ParseMode.HTML); return
    await update.message.reply_text(
        "🛡️ <b>Admin Panel</b>\n\n<i>Only administrators can see this panel.</i>\n\nSelect an action:",
        parse_mode=ParseMode.HTML, reply_markup=kb_admin())


async def menu_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user; db_track_user(user)
    ok, msg = check_access(user.id)
    if not ok:
        await update.message.reply_text(msg, parse_mode=ParseMode.HTML); return
    await update.message.reply_text(
        "🏠 <b>Main Menu</b>", parse_mode=ParseMode.HTML,
        reply_markup=main_reply_keyboard(is_admin(user.id)))


async def help_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    text = (
        "📖 <b>Help &amp; Commands</b>\n\n"
        "<b>Commands:</b>\n"
        "• /start — Open main menu\n"
        "• /menu — Show menu\n"
        "• /profile — Profile\n"
        "• /stats — Statistics\n"
        "• /myaccounts — Your accounts\n"
        "• /support — Support &amp; About\n"
        "• /id — Your Telegram ID\n"
        "• /admin — Admin panel (admins only)\n"
        "• /cancel — Cancel current operation\n\n"
        "<b>🎯 How to use:</b>\n"
        "1. Press <b>🚀 Generate Accounts</b>\n"
        "2. Enter number (1–9999)\n"
        "3. Choose region\n"
        "4. Bot creates accounts &amp; sends you the file\n"
        "5. Press <b>❌ Cancel Process</b> anytime to stop\n"
    )
    await update.message.reply_text(text, parse_mode=ParseMode.HTML)


async def id_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    u = update.effective_user
    await update.message.reply_text(
        f"🆔 <b>Your Info</b>\n\n"
        f"• ID: <code>{u.id}</code>\n"
        f"• Username: @{u.username or 'N/A'}\n"
        f"• First name: {u.first_name}\n"
        f"• Admin: {'✅' if is_admin(u.id) else '❌'}",
        parse_mode=ParseMode.HTML)


async def profile_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Profile view"""
    user = update.effective_user; db_track_user(user)
    u = db_get_user(user.id)
    if not u:
        await update.message.reply_text("❌ Profile not found."); return
    accs = db_get_user_accounts(user.id, 5)
    conn = _db_connect(); c = conn.cursor()
    c.execute("SELECT region, COUNT(*) FROM accounts WHERE user_id=? GROUP BY region", (user.id,))
    by_reg = c.fetchall()
    c.execute("SELECT COUNT(*) FROM accounts WHERE user_id=?", (user.id,))
    total_accs = c.fetchone()[0]
    conn.close()

    text = (
        f"👤 <b>MY PROFILE</b>\n"
        f"<code>{'═' * 40}</code>\n\n"
        f"🆔 <b>User ID</b>   : <code>{u[0]}</code>\n"
        f"👤 <b>Name</b>      : {u[2] or 'N/A'}\n"
        f"📛 <b>Username</b>  : @{u[1] or 'N/A'}\n"
        f"🎭 <b>Role</b>      : {'🛡️ Admin' if is_admin(user.id) else '👤 User'}\n"
        f"📊 <b>Status</b>    : {'❌ Banned' if u[6] else '✅ Active'}\n\n"
        f"<code>{'═' * 40}</code>\n"
        f"📊 <b>STATISTICS</b>\n"
        f"<code>{'─' * 40}</code>\n\n"
        f"🎯 <b>Total Generated</b> : <code>{u[5]}</code>\n"
        f"✅ <b>Accounts in DB</b>  : <code>{total_accs}</code>\n"
        f"📅 <b>Joined</b>          : {u[3]}\n"
        f"🕐 <b>Last Active</b>     : {u[4]}\n"
    )
    if by_reg:
        text += f"\n<code>{'─' * 40}</code>\n🌍 <b>By Region:</b>\n"
        for reg, cnt in by_reg:
            text += f"  • <b>{reg}</b> : <code>{cnt}</code>\n"
    if accs:
        text += f"\n<code>{'─' * 40}</code>\n📁 <b>Recent Accounts:</b>\n"
        for a in accs[:3]:
            text += f"  • <code>{a[0]}</code> — {a[2][:20]}...\n"
    await update.message.reply_text(text, parse_mode=ParseMode.HTML, reply_markup=kb_back())


async def stats_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user; db_track_user(user)
    conn = _db_connect(); c = conn.cursor()
    c.execute("SELECT total_generated, banned FROM users WHERE user_id=?", (user.id,))
    r = c.fetchone()
    total = r[0] if r else 0; banned = r[1] if r else 0
    c.execute("SELECT COUNT(*) FROM accounts WHERE user_id=?", (user.id,))
    acc_count = c.fetchone()[0]
    c.execute("SELECT region, COUNT(*) FROM accounts WHERE user_id=? GROUP BY region", (user.id,))
    by_reg = c.fetchall(); conn.close()
    text = (
        f"📊 <b>Your Statistics</b>\n\n"
        f"👤 User: <b>{user.first_name}</b>\n"
        f"🆔 ID: <code>{user.id}</code>\n"
        f"🚫 Banned: {'✅ Yes' if banned else '❌ No'}\n\n"
        f"🎯 <b>Total Generated:</b> <code>{total}</code>\n"
        f"✅ <b>Accounts in DB:</b> <code>{acc_count}</code>\n"
    )
    if by_reg:
        text += "\n🌍 <b>By Region:</b>\n"
        for reg, cnt in by_reg: text += f"  • {reg}: <code>{cnt}</code>\n"
    await update.message.reply_text(text, parse_mode=ParseMode.HTML, reply_markup=kb_back())


async def myaccounts_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user; db_track_user(user)
    accs = db_get_user_accounts(user.id, 10)
    if not accs:
        await update.message.reply_text("📭 You haven't generated any accounts yet."); return
    text = f"📁 <b>Your Recent Accounts</b> ({len(accs)})\n\n"
    for a in accs:
        uid, pw, name, reg, status, created = a
        text += (
            f"🆔 <code>{uid}</code>\n"
            f"👤 <code>{name}</code>\n"
            f"🌍 <code>{reg}</code> | {status}\n"
            f"🔑 <code>{pw[:16]}...</code>\n"
            f"🕐 {created}\n\n"
        )
    await update.message.reply_text(text, parse_mode=ParseMode.HTML, reply_markup=kb_back())


async def about_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """About + Support merged (1 button)"""
    text = (
        f"ℹ️ <b>ABOUT &amp; SUPPORT</b>\n"
        f"<code>{'═' * 40}</code>\n\n"
        f"🥷 <b>{BOT_NAME}</b>\n"
        f"<code>v{BOT_VERSION}</code>\n\n"
        f"📦 <b>Version</b>      : <code>{BOT_VERSION}</code>\n"
        f"🔤 <b>Prefix</b>       : <code>{NAME_PREFIX}</code>\n"
        f"📁 <b>File</b>         : <code>NARUTO GUEST Account.txt</code>\n"
        f"🎯 <b>Max Batch</b>    : <code>{MAX_ACCOUNTS}</code>\n"
        f"🎮 <b>Game</b>         : Free Fire\n"
        f"🌍 <b>Regions</b>      : 15+\n"
        f"⚙️ <b>Engine</b>       : Garena MSDK v4.0.44\n\n"
        f"<code>{'═' * 40}</code>\n"
        f"🆘 <b>SUPPORT</b>\n"
        f"<code>{'─' * 40}</code>\n\n"
        f"👨‍💻 <b>Developer</b> : {DEV_NAME}\n"
        f"💬 <b>Telegram</b>  : <a href='{DEV_TELEGRAM}'>Click here</a>\n"
        f"📢 <b>Channel</b>   : <a href='{SUPPORT_CHANNEL}'>Join</a>\n\n"
        f"<b>Common issues:</b>\n"
        f"• Account not generating → try again\n"
        f"• File not received → check <b>My Accounts</b>\n"
        f"• Process stuck → press <b>❌ Cancel Process</b>\n\n"
        f"<i>Press the buttons below for quick access:</i>"
    )
    await update.message.reply_text(text, parse_mode=ParseMode.HTML,
                                     reply_markup=kb_support(),
                                     disable_web_page_preview=True)


async def cancel_cmd(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user
    cancel_flags[user.id] = True
    active_jobs[user.id] = False
    await update.message.reply_text("❌ <b>Process cancelled.</b>",
                                     parse_mode=ParseMode.HTML,
                                     reply_markup=main_reply_keyboard(is_admin(user.id)))
    return ConversationHandler.END


async def error_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    log_err(f"Update {update} caused error", context.error)
    try:
        if update and update.effective_message:
            await update.effective_message.reply_text("❌ An error occurred. Please try again.")
    except Exception: pass


# ==================== FILE DELIVERY ====================
async def _deliver_accounts_file(bot, chat_id: int, accounts: List[Dict], user_info: dict, region: str):
    """Send file to user + log channel (NOT admin DM)"""
    ts = int(time.time())
    safe_uid = user_info.get("id", "unknown")
    user_file = os.path.join(ACCOUNTS_DIR, f"NARUTO_GUEST_{safe_uid}_{ts}.txt")

    ok = _write_batch_txt_file(accounts, user_file, user_info)
    if not ok or not os.path.exists(user_file):
        log_err(f"file write failed for {user_file}")
        try:
            await bot.send_message(chat_id=chat_id,
                text="⚠️ <b>File write failed</b>\n\nAccounts saved in DB. Use /myaccounts.",
                parse_mode=ParseMode.HTML)
        except Exception: pass
        return False

    # Send to user
    try:
        with open(user_file, "rb") as f:
            await bot.send_document(
                chat_id=chat_id, document=f,
                filename=f"NARUTO GUEST Account ({len(accounts)} accounts).txt",
                caption=(
                    f"📁 <b>NARUTO GUEST ACCOUNTS</b>\n\n"
                    f"🎯 Total: <code>{len(accounts)}</code> accounts\n"
                    f"🌍 Region: <code>{region}</code>\n"
                    f"🔤 Prefix: <code>{NAME_PREFIX}</code>\n\n"
                    f"<i>Full tokens included — save safely!</i>"
                ),
                parse_mode=ParseMode.HTML
            )
    except Exception as e:
        log_err(f"send file to user {chat_id}", e)

    # Send to log channel (NOT admin DM)
    try:
        with open(user_file, "rb") as f:
            await bot.send_document(
                chat_id=LOG_CHANNEL_ID, document=f,
                filename=f"NARUTO_GUEST_{safe_uid}_{len(accounts)}.txt",
                caption=(
                    f"🎯 <b>ACCOUNT GENERATED</b>\n\n"
                    f"👤 User: {user_info.get('name', 'N/A')}\n"
                    f"🆔 ID: <code>{safe_uid}</code>\n"
                    f"🎯 Count: <code>{len(accounts)}</code>\n"
                    f"🌍 Region: <code>{region}</code>\n"
                    f"🕐 {now_str()}"
                ),
                parse_mode=ParseMode.HTML
            )
    except Exception as e:
        log_err(f"channel send", e)

    try: os.remove(user_file)
    except Exception: pass
    return True


# ==================== GENERATION WORKER ====================
async def _run_generation_async(bot, chat_id: int, user_id: int,
                                user_info: dict, region: str, count: int):
    active_jobs[user_id] = True
    cancel_flags[user_id] = False
    results: List[Dict] = []
    # 🔥 For large counts, only send progress every N accounts
    progress_step = 1 if count <= 20 else (5 if count <= 100 else 25)
    last_progress_msg_id = None

    async def status(msg_text: str):
        try:
            await bot.send_message(chat_id=chat_id, text=msg_text, parse_mode=ParseMode.HTML)
        except Exception: pass

    async def progress(msg_text: str):
        """Edit the same progress message (less spam for big counts)"""
        nonlocal last_progress_msg_id
        try:
            if last_progress_msg_id is None:
                m = await bot.send_message(chat_id=chat_id, text=msg_text,
                                           parse_mode=ParseMode.HTML)
                last_progress_msg_id = m.message_id
            else:
                await bot.edit_message_text(chat_id=chat_id, message_id=last_progress_msg_id,
                                            text=msg_text, parse_mode=ParseMode.HTML)
        except Exception:
            pass

    try:
        # Initial progress
        await progress(f"🚀 <b>Generation started</b>\n\n"
                       f"├ Total: <code>{count}</code>\n"
                       f"├ Region: <code>{region}</code>\n"
                       f"├ Prefix: <code>{NAME_PREFIX}</code>\n"
                       f"└ Progress: <code>0</code> / <code>{count}</code>")

        for i in range(1, count + 1):
            if cancel_flags.get(user_id):
                await status("❌ <b>Process cancelled by user.</b>")
                break
            if active_jobs.get(user_id) is False:
                break

            acc = None
            attempt = 0
            while acc is None:
                if cancel_flags.get(user_id):
                    break
                attempt += 1
                try:
                    acc = await asyncio.to_thread(
                        AccountGenerator.create_one,
                        region=region, prefix=NAME_PREFIX,
                        active_mode=True, status_cb=None, user_id=user_id
                    )
                except Exception as e:
                    log_err("create_one worker", e)
                    acc = None
                if acc is None and not cancel_flags.get(user_id):
                    await asyncio.sleep(1.5)

            if acc is None:
                continue

            results.append(acc)
            db_record_account(user_id, acc)
            db_log(user_id, "generate", f"uid={acc['uid']} region={region}")

            # 🔥 Send detailed msg only at intervals; else update progress
            if i % progress_step == 0 or i == count or i == 1:
                await progress(
                    f"⏳ <b>Generating accounts...</b>\n\n"
                    f"├ Progress: <code>{len(results)}</code> / <code>{count}</code>\n"
                    f"├ Last UID: <code>{acc['uid']}</code>\n"
                    f"├ Region: <code>{region}</code>\n"
                    f"└ Status: <code>running</code>\n\n"
                    f"<i>Press ❌ Cancel to abort anytime.</i>"
                )

        # Summary
        was_cancelled = cancel_flags.get(user_id, False)
        if was_cancelled:
            summary = (
                f"❌ <b>Process Cancelled</b>\n\n"
                f"├ Created: <code>{len(results)}</code> / <code>{count}</code>\n"
                f"├ Region: <code>{region}</code>\n"
                f"└ Prefix: <code>{NAME_PREFIX}</code>\n\n"
                f"<i>Partial results saved.</i>"
            )
        else:
            summary = (
                f"✅ <b>Generation Complete!</b>\n\n"
                f"├ Created: <code>{len(results)}</code> / <code>{count}</code>\n"
                f"├ Region: <code>{region}</code>\n"
                f"├ Prefix: <code>{NAME_PREFIX}</code>\n"
                f"└ File: <code>NARUTO GUEST Account.txt</code>\n\n"
                f"<i>Sending your account file...</i>"
            )
        try:
            await bot.send_message(chat_id=chat_id, text=summary,
                                   parse_mode=ParseMode.HTML,
                                   reply_markup=main_reply_keyboard(is_admin(user_id)))
        except Exception: pass

        # Send file if at least 1 account created
        if results:
            await _deliver_accounts_file(bot, chat_id, results, user_info, region)

        # Log to channel
        try:
            await _log_to_channel(bot,
                f"🎯 <b>GENERATION {'CANCELLED' if was_cancelled else 'COMPLETE'}</b>\n\n"
                f"👤 User : {user_info.get('name', 'N/A')}\n"
                f"🆔 ID : <code>{user_id}</code>\n"
                f"🌍 Region : <code>{region}</code>\n"
                f"🔢 Created : <code>{len(results)}</code> / <code>{count}</code>\n"
                f"🔤 Prefix : <code>{NAME_PREFIX}</code>\n"
                f"🕐 Time : {now_str()}"
            )
        except Exception: pass

    except Exception as e:
        log_err("_run_generation_async", e)
    finally:
        active_jobs[user_id] = False
        cancel_flags[user_id] = False


# ==================== BUTTON HANDLER ====================
async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    q = update.callback_query; await q.answer()
    user = update.effective_user; db_track_user(user)
    data = q.data
    ok, msg = check_access(user.id)
    if not ok:
        await q.edit_message_text(msg, parse_mode=ParseMode.HTML); return

    # Cancel button
    if data == "cancel_process":
        cancel_flags[user.id] = True
        active_jobs[user.id] = False
        await q.edit_message_text("❌ <b>Cancelling process...</b>",
                                   parse_mode=ParseMode.HTML)
        try:
            await context.bot.send_message(
                chat_id=user.id,
                text="❌ <b>Process cancelled.</b>",
                parse_mode=ParseMode.HTML,
                reply_markup=main_reply_keyboard(is_admin(user.id))
            )
        except: pass
        return

    if data == "back_main":
        try:
            await q.edit_message_text("🏠 <b>Main Menu</b>\n\n<i>Select an option:</i>",
                                      reply_markup=kb_back(), parse_mode=ParseMode.HTML)
        except:
            await q.message.reply_text("🏠 Main Menu", reply_markup=kb_back())
        return

    if data == "gen":
        await q.edit_message_text(
            "🔢 <b>How many accounts do you want to create?</b>\n\n"
            "Send a number between <b>1</b> and <b>9999</b>:\n\n💡 <i>Example: 50</i>\n\n"
            "❌ _Press Cancel to abort_",
            parse_mode=ParseMode.HTML)
        return ASK_COUNT

    if data == "mystats":
        await stats_cmd(update, context); return

    if data == "myacc":
        await myaccounts_cmd(update, context); return

    if data == "about":
        await about_cmd(update, context); return

    if data == "support":
        await about_cmd(update, context); return

    # ===== REGION SELECTION =====
    if data.startswith("reg_"):
        parts = data.split("_")
        region = parts[1]; count = int(parts[2])
        await q.edit_message_text(
            f"🚀 <b>Starting generation...</b>\n\n"
            f"├ Count: <code>{count}</code>\n"
            f"├ Region: <code>{region}</code>\n"
            f"├ Prefix: <code>{NAME_PREFIX}</code>\n"
            f"└ Status: <code>running</code> ⏳\n\n"
            f"<i>You'll receive the file when done. Press ❌ Cancel anytime to abort.</i>",
            parse_mode=ParseMode.HTML)
        chat_id = q.message.chat_id; user_id = user.id

        if active_jobs.get(user_id):
            await context.bot.send_message(chat_id=chat_id,
                text="⚠️ You already have a generation running!")
            return

        # Switch keyboard to Cancel-only
        try:
            await context.bot.send_message(
                chat_id=chat_id,
                text="⏳ <b>Process started.</b>\n\n<i>Press ❌ Cancel below to abort anytime.</i>",
                parse_mode=ParseMode.HTML,
                reply_markup=cancel_reply_keyboard()
            )
        except: pass

        user_info = {"name": user.first_name or "N/A", "id": user.id}
        asyncio.create_task(_run_generation_async(
            context.bot, chat_id, user_id, user_info, region, count
        ))
        return

    # ===== ADMIN PANEL =====
    if data == "admin" or data.startswith("adm_"):
        if not is_admin(user.id):
            await q.edit_message_text("⛔ Unauthorized.", reply_markup=kb_back()); return

    if data == "admin":
        await q.edit_message_text(
            "🛡️ <b>Admin Panel</b>\n\n<i>Only administrators can see this panel.</i>\n\nSelect an action:",
            parse_mode=ParseMode.HTML, reply_markup=kb_admin())
        return

    if data == "adm_stats":
        s = db_get_global_stats()
        text = (
            f"📊 <b>Global Statistics</b>\n\n"
            f"👥 Total Users: <code>{s['total_users']}</code>\n"
            f"🚫 Banned: <code>{s['banned_users']}</code>\n"
            f"🎯 Total Accounts: <code>{s['total_accounts']}</code>\n"
            f"✅ Active: <code>{s['active_accounts']}</code>\n\n🌍 <b>By Region:</b>\n"
        )
        for reg, cnt in s['by_region']: text += f"  • {reg}: <code>{cnt}</code>\n"
        if s['top_users']:
            text += "\n🏆 <b>Top Users:</b>\n"
            for uid, name, cnt in s['top_users'][:5]:
                text += f"  • {name or uid} (<code>{uid}</code>) — <code>{cnt}</code>\n"
        await q.edit_message_text(text, parse_mode=ParseMode.HTML, reply_markup=kb_admin_back())
        return

    if data == "adm_users":
        users = db_get_all_users()
        text = f"👥 <b>Users List</b> ({len(users)} total)\n\n"
        for u in users[:30]:
            uid, uname, fname, gen, banned = u
            status = "🚫" if banned else "✅"
            text += f"{status} <code>{uid}</code> — {fname or uname or 'Unknown'} — <code>{gen}</code> accs\n"
        if len(users) > 30: text += f"\n<i>...and {len(users) - 30} more</i>"
        await q.edit_message_text(text, parse_mode=ParseMode.HTML, reply_markup=kb_admin_back())
        return

    if data == "adm_check":
        await q.edit_message_text("🔍 <b>User Check</b>\n\nSend user ID:", parse_mode=ParseMode.HTML)
        return ASK_CHECK_ID

    if data == "adm_ban":
        await q.edit_message_text("🚫 <b>Ban User</b>\n\nSend user ID to ban:", parse_mode=ParseMode.HTML)
        return ASK_BAN_ID

    if data == "adm_unban":
        await q.edit_message_text("✅ <b>Unban User</b>\n\nSend user ID to unban:", parse_mode=ParseMode.HTML)
        return ASK_UNBAN_ID

    if data == "adm_broadcast":
        await q.edit_message_text("📢 <b>Broadcast</b>\n\nSend message to broadcast:",
                                  parse_mode=ParseMode.HTML)
        return ASK_BROADCAST

    if data == "adm_logs":
        try:
            if os.path.exists(LOG_FILE):
                with open(LOG_FILE, "r", encoding="utf-8") as f: content = f.read()
                if len(content) > 3800: content = content[-3800:]
                await q.edit_message_text(f"📄 <b>Logs</b>\n\n<code>{content}</code>",
                                          parse_mode=ParseMode.HTML, reply_markup=kb_admin_back())
            else:
                await q.edit_message_text("📭 No logs yet.", reply_markup=kb_admin_back())
        except Exception as e:
            await q.edit_message_text(f"❌ Error: {e}", reply_markup=kb_admin_back())
        return

    if data == "adm_clearlogs":
        try:
            open(LOG_FILE, "w").close()
            await q.edit_message_text("🗑️ Logs cleared.", reply_markup=kb_admin_back())
        except Exception as e:
            await q.edit_message_text(f"❌ Error: {e}", reply_markup=kb_admin_back())
        return

    if data == "adm_acc":
        await q.edit_message_text("🔍 <b>Account Details</b>\n\nSend UID:", parse_mode=ParseMode.HTML)
        return ASK_ACC_UID

    if data == "adm_allacc":
        conn = _db_connect(); c = conn.cursor()
        c.execute("SELECT uid, account_name, region, status, user_id, created_at FROM accounts ORDER BY id DESC LIMIT 30")
        rows = c.fetchall(); conn.close()
        if not rows:
            await q.edit_message_text("📭 No accounts in DB yet.", reply_markup=kb_admin_back()); return
        text = f"📁 <b>Recent Accounts</b> ({len(rows)} shown)\n\n"
        for r in rows:
            uid, name, reg, status, uidd, created = r
            text += f"• <code>{uid}</code> — <code>{name}</code> — {reg} — {status} — user <code>{uidd}</code>\n"
        await q.edit_message_text(text, parse_mode=ParseMode.HTML, reply_markup=kb_admin_back())
        return


# ==================== REPLY KEYBOARD HANDLER ====================
async def reply_keyboard_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user; db_track_user(user)
    text = update.message.text or ""

    # Cancel button
    if text in ("❌ Cancel Process", "❌ Cancel"):
        cancel_flags[user.id] = True
        active_jobs[user.id] = False
        await update.message.reply_text(
            "❌ <b>Process cancelled.</b>",
            parse_mode=ParseMode.HTML,
            reply_markup=main_reply_keyboard(is_admin(user.id))
        )
        return

    ok, msg = check_access(user.id)
    if not ok:
        await update.message.reply_text(msg, parse_mode=ParseMode.HTML); return

    if text == "🚀 Generate Accounts":
        await update.message.reply_text(
            "🔢 <b>How many accounts do you want to create?</b>\n\n"
            "Send a number between <b>1</b> and <b>9999</b>:\n\n"
            "💡 <i>Example: 50</i>\n\n"
            "❌ _Press Cancel to abort_",
            parse_mode=ParseMode.HTML,
            reply_markup=cancel_reply_keyboard())
        return ASK_COUNT

    if text == "👤 Profile":
        await profile_cmd(update, context); return

    if text == "📁 My Accounts":
        await myaccounts_cmd(update, context); return

    if text == "ℹ️ About":
        await about_cmd(update, context); return

    if text == "🛡️ Admin Panel":
        if not is_admin(user.id):
            await update.message.reply_text("⛔ Unauthorized.", parse_mode=ParseMode.HTML); return
        await update.message.reply_text(
            "🛡️ <b>Admin Panel</b>\n\n<i>Only administrators can see this panel.</i>\n\nSelect an action:",
            parse_mode=ParseMode.HTML, reply_markup=kb_admin())
        return


# ==================== CONVERSATION HANDLERS ====================
async def receive_count(update: Update, context: ContextTypes.DEFAULT_TYPE):
    user = update.effective_user; db_track_user(user)
    text = (update.message.text or "").strip()

    # Cancel button pressed during input
    if text in ("❌ Cancel Process", "❌ Cancel"):
        cancel_flags[user.id] = True
        active_jobs[user.id] = False
        await update.message.reply_text(
            "❌ <b>Cancelled.</b>",
            parse_mode=ParseMode.HTML,
            reply_markup=main_reply_keyboard(is_admin(user.id))
        )
        return ConversationHandler.END

    try:
        count = int(text)
        if not (1 <= count <= MAX_ACCOUNTS): raise ValueError
    except ValueError:
        await update.message.reply_text(
            f"❌ <b>Invalid input.</b>\n\nSend a number between 1 and {MAX_ACCOUNTS}.",
            parse_mode=ParseMode.HTML,
            reply_markup=cancel_reply_keyboard())
        return ASK_COUNT

    await update.message.reply_text(
        f"✅ Count: <b>{count}</b>\n\n🌍 <b>Select region:</b>",
        reply_markup=kb_regions(count), parse_mode=ParseMode.HTML)
    return ConversationHandler.END


async def receive_check_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id): return ConversationHandler.END
    try: uid = int(update.message.text.strip())
    except ValueError:
        await update.message.reply_text("❌ Invalid user ID."); return ConversationHandler.END
    u = db_get_user(uid)
    if not u:
        await update.message.reply_text("📭 User not found."); return ConversationHandler.END
    accs = db_get_user_accounts(uid, 5)
    text = (
        f"🔍 <b>User Details</b>\n\n"
        f"🆔 ID: <code>{u[0]}</code>\n👤 Name: {u[2] or 'N/A'}\n"
        f"📛 Username: @{u[1] or 'N/A'}\n"
        f"📅 First seen: {u[3]}\n🕐 Last seen: {u[4]}\n"
        f"🎯 Total generated: <code>{u[5]}</code>\n"
        f"🚫 Banned: {'✅ Yes' if u[6] else '❌ No'}\n"
        f"📝 Ban reason: {u[7] or 'N/A'}\n\n📁 <b>Recent Accounts:</b>\n"
    )
    for a in accs: text += f"• <code>{a[0]}</code> — {a[2]} — {a[3]}\n"
    await update.message.reply_text(text, parse_mode=ParseMode.HTML, reply_markup=kb_admin_back())
    return ConversationHandler.END


async def receive_ban_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id): return ConversationHandler.END
    try: uid = int(update.message.text.strip())
    except ValueError:
        await update.message.reply_text("❌ Invalid user ID."); return ConversationHandler.END
    if uid in ADMIN_IDS:
        await update.message.reply_text("❌ Cannot ban an admin."); return ConversationHandler.END
    context.user_data["ban_uid"] = uid
    await update.message.reply_text(f"🚫 Banning <code>{uid}</code>.\n\nSend reason:",
                                     parse_mode=ParseMode.HTML)
    return ASK_BAN_REASON


async def receive_ban_reason(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id): return ConversationHandler.END
    uid = context.user_data.get("ban_uid")
    reason = update.message.text.strip() or "No reason provided"
    ok = db_ban_user(uid, reason)
    db_log(update.effective_user.id, "ban", f"uid={uid} reason={reason}")
    if ok:
        await update.message.reply_text(f"✅ User <code>{uid}</code> banned.\n\n📝 Reason: {reason}",
                                        parse_mode=ParseMode.HTML, reply_markup=kb_admin_back())
        try:
            await context.bot.send_message(chat_id=uid,
                text=f"🚫 <b>You have been banned from using this bot.</b>\n\n📝 Reason: {reason}",
                parse_mode=ParseMode.HTML)
        except: pass
        await _log_to_channel(context.bot,
            f"🚫 <b>USER BANNED</b>\n\n🆔 ID: <code>{uid}</code>\n📝 Reason: {reason}\n🕐 {now_str()}")
    else:
        await update.message.reply_text(f"❌ User <code>{uid}</code> not found.", parse_mode=ParseMode.HTML)
    return ConversationHandler.END


async def receive_unban_id(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id): return ConversationHandler.END
    try: uid = int(update.message.text.strip())
    except ValueError:
        await update.message.reply_text("❌ Invalid user ID."); return ConversationHandler.END
    ok = db_unban_user(uid)
    db_log(update.effective_user.id, "unban", f"uid={uid}")
    if ok:
        await update.message.reply_text(f"✅ User <code>{uid}</code> unbanned.",
                                        parse_mode=ParseMode.HTML, reply_markup=kb_admin_back())
        try:
            await context.bot.send_message(chat_id=uid,
                text="✅ <b>You have been unbanned!</b>\n\nYou can now use the bot again.",
                parse_mode=ParseMode.HTML)
        except: pass
        await _log_to_channel(context.bot,
            f"✅ <b>USER UNBANNED</b>\n\n🆔 ID: <code>{uid}</code>\n🕐 {now_str()}")
    else:
        await update.message.reply_text(f"❌ User <code>{uid}</code> not found.", parse_mode=ParseMode.HTML)
    return ConversationHandler.END


async def receive_broadcast(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id): return ConversationHandler.END
    msg = update.message.text
    users = db_get_all_users()
    sent = 0; failed = 0
    status_msg = await update.message.reply_text(f"📢 Broadcasting to {len(users)} users...")
    for u in users:
        uid = u[0]
        try:
            await context.bot.send_message(chat_id=uid,
                text=f"📢 <b>Announcement</b>\n\n{msg}", parse_mode=ParseMode.HTML)
            sent += 1; await asyncio.sleep(0.05)
        except: failed += 1
    db_log(update.effective_user.id, "broadcast", f"sent={sent} failed={failed}")
    await status_msg.edit_text(
        f"✅ <b>Broadcast complete!</b>\n\n• Sent: <code>{sent}</code>\n• Failed: <code>{failed}</code>",
        parse_mode=ParseMode.HTML)
    await _log_to_channel(context.bot,
        f"📢 <b>BROADCAST SENT</b>\n\n👤 By: <code>{update.effective_user.id}</code>\n"
        f"✅ Sent: <code>{sent}</code>\n❌ Failed: <code>{failed}</code>\n🕐 {now_str()}")
    return ConversationHandler.END


async def receive_acc_uid(update: Update, context: ContextTypes.DEFAULT_TYPE):
    if not is_admin(update.effective_user.id): return ConversationHandler.END
    uid = update.message.text.strip()
    acc = db_get_account(uid)
    if not acc:
        await update.message.reply_text("📭 Account not found."); return ConversationHandler.END
    text = (
        f"🔍 <b>Account Details</b>\n\n"
        f"🆔 UID: <code>{acc[2]}</code>\n🔑 Password: <code>{acc[3]}</code>\n"
        f"👤 Name: <code>{acc[4]}</code>\n🌍 Region: <code>{acc[5]}</code>\n"
        f"📊 Status: <code>{acc[6]}</code>\n👤 Owner: <code>{acc[1]}</code>\n"
        f"🕐 Created: {acc[10]}\n\n"
        f"🎫 JWT: <code>{acc[7]}</code>\n"
        f"🔐 Access: <code>{acc[8]}</code>\n"
        f"🆔 Account ID: <code>{acc[9] or 'N/A'}</code>"
    )
    await update.message.reply_text(text, parse_mode=ParseMode.HTML, reply_markup=kb_admin_back())
    return ConversationHandler.END


# ==================== MAIN ====================
async def post_init(app: Application):
    await app.bot.set_my_commands([
        BotCommand("start", "🏠 Main menu"),
        BotCommand("menu", "📋 Show menu"),
        BotCommand("profile", "👤 Profile"),
        BotCommand("stats", "📊 Statistics"),
        BotCommand("myaccounts", "📁 My accounts"),
        BotCommand("support", "ℹ️ About & Support"),
        BotCommand("id", "🆔 My ID"),
        BotCommand("help", "📖 Help"),
        BotCommand("admin", "🛡️ Admin panel"),
        BotCommand("cancel", "❌ Cancel"),
    ])


def main():
    init_db()
    _ensure_account_dir()
    app = Application.builder().token(BOT_TOKEN).post_init(post_init).build()

    conv_gen = ConversationHandler(
        entry_points=[
            CallbackQueryHandler(button_handler, pattern="^gen$"),
            MessageHandler(filters.Regex("^🚀 Generate Accounts$"), reply_keyboard_handler),
        ],
        states={ASK_COUNT: [MessageHandler(filters.TEXT & ~filters.COMMAND, receive_count)]},
        fallbacks=[CommandHandler("cancel", cancel_cmd)],
    )
    conv_ban = ConversationHandler(
        entry_points=[CallbackQueryHandler(button_handler, pattern="^adm_ban$")],
        states={
            ASK_BAN_ID: [MessageHandler(filters.TEXT & ~filters.COMMAND, receive_ban_id)],
            ASK_BAN_REASON: [MessageHandler(filters.TEXT & ~filters.COMMAND, receive_ban_reason)],
        },
        fallbacks=[CommandHandler("cancel", cancel_cmd)],
    )
    conv_unban = ConversationHandler(
        entry_points=[CallbackQueryHandler(button_handler, pattern="^adm_unban$")],
        states={ASK_UNBAN_ID: [MessageHandler(filters.TEXT & ~filters.COMMAND, receive_unban_id)]},
        fallbacks=[CommandHandler("cancel", cancel_cmd)],
    )
    conv_check = ConversationHandler(
        entry_points=[CallbackQueryHandler(button_handler, pattern="^adm_check$")],
        states={ASK_CHECK_ID: [MessageHandler(filters.TEXT & ~filters.COMMAND, receive_check_id)]},
        fallbacks=[CommandHandler("cancel", cancel_cmd)],
    )
    conv_bc = ConversationHandler(
        entry_points=[CallbackQueryHandler(button_handler, pattern="^adm_broadcast$")],
        states={ASK_BROADCAST: [MessageHandler(filters.TEXT & ~filters.COMMAND, receive_broadcast)]},
        fallbacks=[CommandHandler("cancel", cancel_cmd)],
    )
    conv_acc = ConversationHandler(
        entry_points=[CallbackQueryHandler(button_handler, pattern="^adm_acc$")],
        states={ASK_ACC_UID: [MessageHandler(filters.TEXT & ~filters.COMMAND, receive_acc_uid)]},
        fallbacks=[CommandHandler("cancel", cancel_cmd)],
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("menu", menu_cmd))
    app.add_handler(CommandHandler("profile", profile_cmd))
    app.add_handler(CommandHandler("stats", stats_cmd))
    app.add_handler(CommandHandler("myaccounts", myaccounts_cmd))
    app.add_handler(CommandHandler("support", about_cmd))
    app.add_handler(CommandHandler("id", id_cmd))
    app.add_handler(CommandHandler("help", help_cmd))
    app.add_handler(CommandHandler("admin", admin_cmd))
    app.add_handler(CommandHandler("cancel", cancel_cmd))
    app.add_handler(conv_gen)
    app.add_handler(conv_ban)
    app.add_handler(conv_unban)
    app.add_handler(conv_check)
    app.add_handler(conv_bc)
    app.add_handler(conv_acc)
    app.add_handler(CallbackQueryHandler(button_handler))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, reply_keyboard_handler))
    app.add_error_handler(error_handler)

    print(f"🥷 {BOT_NAME} v{BOT_VERSION} is running...")
    print(f"🔤 Prefix: {NAME_PREFIX}")
    print(f"🎯 Max Accounts: {MAX_ACCOUNTS}")
    print(f"📢 Log Channel: {LOG_CHANNEL_ID}")
    log(f"Bot started v{BOT_VERSION}")
    app.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()