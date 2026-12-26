# -*- coding: utf-8 -*-
"""
🥷 NARUTO GUEST GENERATOR — BLUE NEON EDITION v4.0
- CLI + Web dual mode (Railway ready)
- Website login IP detection (1 IP = 1 website account)
- Guest account creation: NO IP block
- Per-user max 100 accounts per batch
- Admin IP unblock/block system
- Persistent TXT + JSON files + Downloads history
- Smooth blue-neon glassmorphism UI (GPU-accelerated)
"""

import os
import sys
import json
import time
import uuid
import random
import string
import hashlib
import hmac
import re
import sqlite3
import threading
import traceback
import argparse
from datetime import datetime, timezone
from typing import Dict, Optional, List, Any, Tuple
from functools import wraps

import requests
import httpx
from flask import (
    Flask, render_template_string, request, redirect, url_for,
    session, flash, send_file, jsonify, abort, Response,
    stream_with_context
)
from werkzeug.security import generate_password_hash, check_password_hash
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad
import urllib3

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
try:
    import urllib3.util.connection as _u3_conn
    import socket
    _u3_conn.allowed_gai_family = lambda: socket.AF_INET
except Exception:
    pass

# ==================== CONFIG ====================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_FILE = os.path.join(BASE_DIR, "naruto_web.db")
ACCOUNTS_DIR = os.path.join(BASE_DIR, "ACCOUNT")
os.makedirs(ACCOUNTS_DIR, exist_ok=True)

SECRET_KEY = os.environ.get("SECRET_KEY", "naruto-uzumaki-blue-neon-secret-change-me")
ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "naruto123")
PORT = int(os.environ.get("PORT", 8080))
HOST = os.environ.get("HOST", "0.0.0.0")

NAME_PREFIX = "NARUTO_"
MAX_ACCOUNTS = 9999
PER_USER_BATCH_LIMIT = 100  # Max accounts per generation batch per user
DEV_TELEGRAM = "https://t.me/Naruto_Uzumaki2675"
DEV_NAME = "NARUTO UZUMAKI"
BOT_NAME = "NARUTO GUEST GENERATOR"
BOT_VERSION = "4.0.0"

# Website registration IP limit (1 IP = 1 website account)
SITE_IP_LIMIT_ENABLED = os.environ.get("SITE_IP_LIMIT_ENABLED", "1") == "1"

# ==================== GARENA CONFIG ====================
class Config:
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

cancel_flags: Dict[int, bool] = {}
active_jobs: Dict[int, bool] = {}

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

# ==================== LIVE LOG BUS ====================
class LogBus:
    def __init__(self):
        self._subs: Dict[int, List[Tuple]] = {}
        self._lock = threading.Lock()

    def emit(self, user_id: int, level: str, msg: str, detail: str = ""):
        with self._lock:
            subs = self._subs.get(user_id, [])
            payload = {
                "ts": datetime.now().strftime("%H:%M:%S"),
                "level": level,
                "msg": msg,
                "detail": detail,
            }
            for q in subs:
                try: q.append(payload)
                except Exception: pass

    def subscribe(self, user_id: int):
        q: List[Dict] = []
        with self._lock:
            self._subs.setdefault(user_id, []).append(q)
        return q

    def unsubscribe(self, user_id: int, q):
        with self._lock:
            subs = self._subs.get(user_id, [])
            if q in subs: subs.remove(q)

log_bus = LogBus()

def _emit(uid: int, level: str, msg: str, detail: str = ""):
    log_bus.emit(uid, level, msg, detail)

# ==================== VERSION CONFIG ====================
def fetch_version_config(region: str = "BD", session: Optional[requests.Session] = None, uid: int = 0):
    reg = region.upper()
    if reg in _VERSION_CONFIG_CACHE: return _VERSION_CONFIG_CACHE[reg]
    app_version = "1.135.1"; s = session or requests.Session()
    _ps_pkg = "com.garena.game.ffi" if reg == "IND" else "com.dts.freefireth"
    try:
        _emit(uid, "http", f"GET play.google.com → {_ps_pkg}", "")
        ps = s.get(f"https://play.google.com/store/apps/details?id={_ps_pkg}&hl=en&gl=US",
                   headers={"User-Agent": "Mozilla/5.0"}, timeout=3, verify=False)
        if ps.status_code == 200:
            matches = re.findall(r'\[\[\["(\d+\.\d+\.\d+)"\]\]', ps.text)
            if matches:
                best = max(matches, key=lambda v: tuple(int(x) for x in v.split(".")))
                if tuple(int(x) for x in best.split(".")) >= (1, 135, 1):
                    app_version = best
            _emit(uid, "success", f"Play Store version → {app_version}", f"HTTP {ps.status_code}")
    except Exception as e:
        _emit(uid, "warn", f"Play Store fetch failed", str(e)[:120])
    lang = Config.REGION_LANG.get(reg, "en")
    url = (f"https://version.ggwhitehawk.com/live/ver.php?version={app_version}"
           f"&lang={lang}&device=android&channel=android&appstore=googleplay"
           f"&region={reg}&whitelist_version=1.3.0&whitelist_sp_version=1.0.0")
    res = ("OB56", "1.135.3", "https://loginbp.ppmainecoonghj.com/",
           "https://ffmconnect.ppmainecoonghj.com", app_version)
    try:
        _emit(uid, "http", f"GET ver.php → region={reg}", "")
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
            _emit(uid, "success", f"Version config loaded", f"rel={latest_release} gv={remote_version}")
    except Exception as e:
        _emit(uid, "warn", "ver.php fetch failed", str(e)[:120])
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
    def __init__(self, session=None, uid: int = 0):
        self.session = session or requests.Session()
        self.last_error = ""
        self.uid = uid

    def _log(self, level: str, msg: str, detail: str = ""):
        _emit(self.uid, level, msg, detail)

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
                self._log("http", "POST guest:register", f"attempt {att+1}")
                resp = self.session.post(url, headers=headers, data=data_str, verify=False, timeout=10)
                if resp.status_code == 200:
                    rj = resp.json()
                    uid = rj.get("data", {}).get("uid") or rj.get("uid")
                    if uid:
                        self.last_error = ""
                        self._log("success", f"Guest registered → uid={uid}", "HTTP 200")
                        return int(uid)
                    self.last_error = "guest:register missing uid"
                    self._log("warn", "guest:register missing uid", resp.text[:120])
                elif resp.status_code == 429 or "too_many_requests" in resp.text:
                    self._log("warn", "429 rate limited — retrying", "")
                    time.sleep(random.uniform(0.4, 1.2)); continue
                else:
                    self.last_error = f"guest:register HTTP {resp.status_code}"
                    self._log("error", f"guest:register HTTP {resp.status_code}", resp.text[:120])
            except Exception as e:
                self.last_error = f"err: {e}"
                self._log("error", "guest:register exception", str(e)[:120])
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
                self._log("http", "POST token:grant", f"uid={uid} attempt {att+1}")
                resp = self.session.post(url, headers=headers, json=body, verify=False, timeout=10)
                if resp.status_code == 200:
                    data = resp.json().get("data", {})
                    if "open_id" in data and "access_token" in data:
                        self._log("success", "Token granted", f"open_id={str(data['open_id'])[:12]}...")
                        return data
                    self.last_error = "token:grant bad body"
                    self._log("warn", "token:grant bad body", resp.text[:120])
                elif resp.status_code == 429:
                    self._log("warn", "429 rate limited — retrying", "")
                    time.sleep(random.uniform(0.3, 0.8)); continue
                else:
                    self.last_error = f"token:grant HTTP {resp.status_code}"
                    self._log("error", f"token:grant HTTP {resp.status_code}", resp.text[:120])
            except Exception as e:
                self.last_error = f"err: {e}"
                self._log("error", "token:grant exception", str(e)[:120])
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
                        self._log("http", f"POST MajorRegister", f"nick={cand[:18]}... rel={rver}")
                        with httpx.Client(verify=False, follow_redirects=True) as hx:
                            resp = hx.post(url, headers=hdrs, content=payload, timeout=10.0)
                        if resp.status_code == 200:
                            _HTTP_REL_OVERRIDE[host_hdr] = rver
                            self._log("success", f"Nick accepted → {cand}", "HTTP 200")
                            return cand
                        low = resp.text.lower()
                        if "dirty" in low or "exist" in low or "invalid" in low:
                            dirty = True
                            self._log("warn", "Nick rejected — trying next", low[:80])
                            break
                        if resp.status_code in (401, 500): break
                    except Exception as e:
                        self._log("error", "MajorRegister exception", str(e)[:120])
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
                    self._log("http", "POST MajorLogin", f"rel={rver}")
                    with httpx.Client(verify=False, follow_redirects=True) as hx:
                        resp = hx.post(url, headers=hdrs, content=payload, timeout=8.0)
                    if resp.status_code in (401, 500):
                        self._log("warn", f"MajorLogin HTTP {resp.status_code}", "")
                        continue
                    if resp.status_code != 200 or len(resp.content) < 40:
                        self._log("warn", f"MajorLogin bad response", f"len={len(resp.content)}")
                        break
                    if b"Protection Bypass" in resp.content or b"account banned" in resp.content.lower():
                        self._log("error", "Account banned / bypass", "")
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
                        self._log("success", "MajorLogin → JWT received", f"offset={best_off} fields={len(best)}")
                        return best
                except Exception as e:
                    self._log("error", "MajorLogin exception", str(e)[:120])
                    time.sleep(0.05)
        return None

    def choose_region(self, region, jwt_token, login_url, release_version):
        base = login_url.rstrip("/"); url = f"{base}/ChooseRegion"
        host_hdr = base.replace("https://", "").replace("http://", "").split("/")[0]
        payload = aes_encrypt(create_proto({1: region.upper()}))
        for rver in _rel_candidates(release_version):
            hdrs = self._unity_headers(host_hdr, rver, jwt_token)
            try:
                self._log("http", "POST ChooseRegion", f"region={region.upper()}")
                with httpx.Client(verify=False, follow_redirects=True) as hx:
                    r = hx.post(url, headers=hdrs, content=payload, timeout=6.0)
                if r.status_code == 200:
                    _HTTP_REL_OVERRIDE[host_hdr] = rver
                    self._log("success", f"Region set → {region.upper()}", "HTTP 200")
                    return True
                if r.status_code not in (401, 500): return False
            except Exception as e:
                self._log("error", "ChooseRegion exception", str(e)[:120]); return False
        return False

    def get_login_data(self, payload, jwt_token, server_url, release_version):
        base = server_url.rstrip("/"); url = f"{base}/GetLoginData"
        host_hdr = base.replace("https://", "").replace("http://", "").split("/")[0]
        for rver in _rel_candidates(release_version):
            hdrs = self._unity_headers(host_hdr, rver, jwt_token)
            try:
                self._log("http", "POST GetLoginData", f"host={host_hdr}")
                with httpx.Client(verify=False, follow_redirects=True) as hx:
                    resp = hx.post(url, headers=hdrs, content=payload, timeout=10.0)
                if resp.status_code in (401, 500): continue
                if resp.status_code != 200 or len(resp.content) < 20:
                    self._log("warn", "GetLoginData empty", f"len={len(resp.content)}")
                    return None
                for off in [0, 64, 48, 32, 16, 8, 4]:
                    if off >= len(resp.content): continue
                    cand = decode_protobuf_dict(resp.content[off:])
                    if cand and any((k in cand or int(k) in cand) for k in ("6", "7", "14", "4", "1")):
                        _HTTP_REL_OVERRIDE[host_hdr] = rver
                        self._log("success", "GetLoginData parsed", f"fields={len(cand)}")
                        return cand
                return None
            except Exception as e:
                self._log("error", "GetLoginData exception", str(e)[:120]); return None
        return None

    def choose_newbie_choice(self, access_token, jwt_token, login_url, release_version):
        auth_token = jwt_token or access_token
        payload = aes_encrypt(create_proto({1: 1, 2: 1, 3: 1}))
        base = login_url.rstrip("/"); url = f"{base}/ChooseNewbieChoice"
        host_hdr = base.replace("https://", "").replace("http://", "").split("/")[0]
        for rver in _rel_candidates(release_version):
            hdrs = self._unity_headers(host_hdr, rver, auth_token)
            try:
                self._log("http", "POST ChooseNewbieChoice", "")
                with httpx.Client(verify=False, follow_redirects=True) as hx:
                    r = hx.post(url, headers=hdrs, content=payload, timeout=6.0)
                if r.status_code == 200:
                    _HTTP_REL_OVERRIDE[host_hdr] = rver
                    self._log("success", "Newbie choice set", "HTTP 200")
                    return True
                if r.status_code not in (401, 500): return False
            except Exception as e:
                self._log("error", "ChooseNewbieChoice exception", str(e)[:120]); return False
        return False

# ==================== ACCOUNT GENERATOR ====================
class AccountGenerator:
    @classmethod
    def create_one(cls, region="BD", prefix=None, session=None,
                   custom_password=None, active_mode=True, user_id=None):
        api = GarenaClient(session, uid=user_id or 0)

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

        release_v, game_version, login_url, gop_url, app_version = fetch_version_config(region, api.session, user_id or 0)
        lang = Config.REGION_LANG.get(region.upper(), "en")

        for _attempt in range(2):
            if is_cancelled(): return None
            try:
                password = custom_password or generate_password()
                uid = api.register_account(password, gop_url, app_version)
                if not uid: continue
                if is_cancelled(): return None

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

                nick = generate_naruto_name(prefix)
                mreg_nick = api.major_register(release_v, access_token, open_id, nick,
                                                Config.GAME_VERSION, login_url, lang, prefix=prefix)
                if not mreg_nick: continue
                nick = mreg_nick
                if is_cancelled(): return None

                eff_rel = release_v or "OB56"
                eff_gv = Config.GAME_VERSION
                eff_cvc = Config.GAME_VERSION_CODE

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
                    "created": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "region": region.upper(),
                    "access_token": access_token, "status": status_val,
                    "jwt_token": jwt_token,
                }
                return record
            except Exception as e:
                _emit(user_id or 0, "error", "create_one exception", str(e)[:120])
                time.sleep(0.05)
        return None

# ==================== DATABASE ====================
def init_db():
    conn = sqlite3.connect(DB_FILE, check_same_thread=False)
    c = conn.cursor()
    c.execute("""CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE,
        password_hash TEXT,
        is_admin INTEGER DEFAULT 0,
        banned INTEGER DEFAULT 0,
        ban_reason TEXT DEFAULT '',
        total_generated INTEGER DEFAULT 0,
        created_at TEXT,
        last_ip TEXT DEFAULT '',
        last_login TEXT DEFAULT '',
        register_ip TEXT DEFAULT ''
    )""")
    c.execute("""CREATE TABLE IF NOT EXISTS accounts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        uid TEXT, password TEXT,
        account_name TEXT, region TEXT, status TEXT,
        jwt_token TEXT, access_token TEXT, account_id TEXT,
        created_at TEXT,
        ip_address TEXT DEFAULT ''
    )""")
    c.execute("""CREATE TABLE IF NOT EXISTS site_ips (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ip_address TEXT UNIQUE,
        user_id INTEGER,
        username TEXT,
        created_at TEXT,
        blocked INTEGER DEFAULT 0,
        unblocked_by INTEGER DEFAULT 0,
        unblocked_at TEXT DEFAULT ''
    )""")
    c.execute("""CREATE TABLE IF NOT EXISTS files (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        filename TEXT,
        file_type TEXT,
        account_count INTEGER,
        region TEXT,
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
                  (user_id, action, detail, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        conn.commit(); conn.close()
    except Exception: pass

def db_create_user(username, password, is_admin=0, register_ip=""):
    try:
        conn = _db_connect(); c = conn.cursor()
        pw_hash = generate_password_hash(password)
        c.execute("INSERT INTO users (username, password_hash, is_admin, created_at, register_ip) VALUES (?,?,?,?,?)",
                  (username, pw_hash, is_admin, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), register_ip))
        conn.commit(); conn.close()
        return True
    except sqlite3.IntegrityError:
        return False
    except Exception:
        return False

def db_get_user_by_username(username):
    try:
        conn = _db_connect(); c = conn.cursor()
        c.execute("SELECT * FROM users WHERE username = ?", (username,))
        r = c.fetchone(); conn.close()
        return r
    except Exception:
        return None

def db_get_user(user_id):
    try:
        conn = _db_connect(); c = conn.cursor()
        c.execute("SELECT * FROM users WHERE id = ?", (user_id,))
        r = c.fetchone(); conn.close()
        return r
    except Exception:
        return None

def db_update_user_ip(user_id, ip):
    try:
        conn = _db_connect(); c = conn.cursor()
        c.execute("UPDATE users SET last_ip=?, last_login=? WHERE id=?",
                  (ip, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), user_id))
        conn.commit(); conn.close()
    except Exception: pass

def db_record_account(user_id: int, acc: Dict[str, Any], ip_address: str = ""):
    try:
        conn = _db_connect(); c = conn.cursor()
        c.execute(
            "INSERT INTO accounts (user_id, uid, password, account_name, region, status, "
            "jwt_token, access_token, account_id, created_at, ip_address) "
            "VALUES (?,?,?,?,?,?,?,?,?,?,?)",
            (user_id, acc.get("uid"), acc.get("password"),
             acc.get("Account_name"), acc.get("region"),
             acc.get("status"), acc.get("jwt_token"),
             acc.get("access_token"), acc.get("account_id"),
             acc.get("created"), ip_address))
        c.execute("UPDATE users SET total_generated = total_generated + 1 WHERE id = ?", (user_id,))
        conn.commit(); conn.close()
    except Exception: pass

def db_is_banned(user_id: int) -> bool:
    try:
        conn = _db_connect(); c = conn.cursor()
        c.execute("SELECT banned FROM users WHERE id = ?", (user_id,))
        r = c.fetchone(); conn.close()
        return bool(r and r[0])
    except Exception:
        return False

def db_ban_user(user_id: int, reason: str = "") -> bool:
    try:
        conn = _db_connect(); c = conn.cursor()
        c.execute("UPDATE users SET banned = 1, ban_reason = ? WHERE id = ?", (reason, user_id))
        affected = c.rowcount; conn.commit(); conn.close()
        return affected > 0
    except Exception:
        return False

def db_unban_user(user_id: int) -> bool:
    try:
        conn = _db_connect(); c = conn.cursor()
        c.execute("UPDATE users SET banned = 0, ban_reason = '' WHERE id = ?", (user_id,))
        affected = c.rowcount; conn.commit(); conn.close()
        return affected > 0
    except Exception:
        return False

def db_get_all_users() -> List[Tuple]:
    try:
        conn = _db_connect(); c = conn.cursor()
        c.execute("SELECT id, username, total_generated, banned, created_at, last_ip, last_login, register_ip FROM users ORDER BY id DESC")
        rows = c.fetchall(); conn.close()
        return rows
    except Exception:
        return []

def db_get_user_accounts(user_id: int, limit: int = 20) -> List[Tuple]:
    try:
        conn = _db_connect(); c = conn.cursor()
        c.execute("SELECT uid, password, account_name, region, status, created_at FROM accounts "
                  "WHERE user_id = ? ORDER BY id DESC LIMIT ?", (user_id, limit))
        rows = c.fetchall(); conn.close()
        return rows
    except Exception:
        return []

def db_get_global_stats() -> Dict[str, Any]:
    try:
        conn = _db_connect(); c = conn.cursor()
        c.execute("SELECT COUNT(*) FROM users"); total_users = c.fetchone()[0]
        c.execute("SELECT COUNT(*) FROM users WHERE banned = 1"); banned_users = c.fetchone()[0]
        c.execute("SELECT COUNT(*) FROM accounts"); total_accounts = c.fetchone()[0]
        c.execute("SELECT region, COUNT(*) FROM accounts GROUP BY region ORDER BY COUNT(*) DESC")
        by_region = c.fetchall()
        c.execute("SELECT COUNT(*) FROM accounts WHERE status = 'ACTIVE'"); active = c.fetchone()[0]
        c.execute("SELECT id, username, total_generated FROM users ORDER BY total_generated DESC LIMIT 10")
        top_users = c.fetchall()
        c.execute("SELECT COUNT(*) FROM site_ips"); total_ips = c.fetchone()[0]
        c.execute("SELECT COUNT(*) FROM site_ips WHERE blocked = 1"); blocked_ips = c.fetchone()[0]
        c.execute("SELECT COUNT(*) FROM files"); total_files = c.fetchone()[0]
        conn.close()
        return {"total_users": total_users, "banned_users": banned_users,
                "total_accounts": total_accounts, "active_accounts": active,
                "by_region": by_region, "top_users": top_users,
                "total_ips": total_ips, "blocked_ips": blocked_ips,
                "total_files": total_files}
    except Exception:
        return {"total_users": 0, "banned_users": 0, "total_accounts": 0,
                "active_accounts": 0, "by_region": [], "top_users": [],
                "total_ips": 0, "blocked_ips": 0, "total_files": 0}

# ==================== SITE IP LIMIT SYSTEM (only for website registration) ====================
def db_check_site_ip_limit(ip_address: str) -> Tuple[bool, str]:
    """Check if this IP can register a website account."""
    if not SITE_IP_LIMIT_ENABLED:
        return True, "IP limit disabled"
    try:
        conn = _db_connect(); c = conn.cursor()
        c.execute("SELECT blocked, unblocked_by, user_id, username FROM site_ips WHERE ip_address = ?", (ip_address,))
        row = c.fetchone()
        if row:
            blocked, unblocked_by, owner_user_id, owner_username = row
            if unblocked_by:
                conn.close()
                return True, "IP was unblocked by admin"
            if blocked:
                conn.close()
                return False, "IP is blocked"
            conn.close()
            return False, f"IP already registered (user: {owner_username or 'N/A'})"
        conn.close()
        return True, "IP allowed"
    except Exception as e:
        return True, f"IP check error: {e}"

def db_register_site_ip(ip_address: str, user_id: int, username: str):
    try:
        conn = _db_connect(); c = conn.cursor()
        c.execute(
            "INSERT INTO site_ips (ip_address, user_id, username, created_at, blocked) "
            "VALUES (?,?,?,?,0) "
            "ON CONFLICT(ip_address) DO UPDATE SET user_id=?, username=?, created_at=?",
            (ip_address, user_id, username,
             datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
             user_id, username, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        )
        conn.commit(); conn.close()
    except Exception: pass

def db_get_all_site_ips() -> List[Tuple]:
    try:
        conn = _db_connect(); c = conn.cursor()
        c.execute("SELECT id, ip_address, user_id, username, created_at, blocked, unblocked_by, unblocked_at FROM site_ips ORDER BY id DESC")
        rows = c.fetchall(); conn.close()
        return rows
    except Exception:
        return []

def db_block_site_ip(ip_address: str) -> bool:
    try:
        conn = _db_connect(); c = conn.cursor()
        c.execute("UPDATE site_ips SET blocked = 1 WHERE ip_address = ?", (ip_address,))
        affected = c.rowcount; conn.commit(); conn.close()
        return affected > 0
    except Exception:
        return False

def db_unblock_site_ip(ip_address: str, admin_id: int) -> bool:
    try:
        conn = _db_connect(); c = conn.cursor()
        c.execute("UPDATE site_ips SET blocked = 0, unblocked_by = ?, unblocked_at = ? WHERE ip_address = ?",
                  (admin_id, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), ip_address))
        affected = c.rowcount; conn.commit(); conn.close()
        return affected > 0
    except Exception:
        return False

def db_allow_site_ip(ip_address: str, admin_id: int):
    try:
        conn = _db_connect(); c = conn.cursor()
        c.execute(
            "INSERT INTO site_ips (ip_address, user_id, username, created_at, blocked, unblocked_by, unblocked_at) "
            "VALUES (?,?,?,?,0,?,?) "
            "ON CONFLICT(ip_address) DO UPDATE SET blocked=0, unblocked_by=?, unblocked_at=?",
            (ip_address, admin_id, '-',
             datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
             admin_id, datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
             admin_id, datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
        )
        conn.commit(); conn.close()
        return True
    except Exception:
        return False

# ==================== FILE HISTORY ====================
def db_record_file(user_id: int, filename: str, file_type: str, count: int, region: str):
    try:
        conn = _db_connect(); c = conn.cursor()
        c.execute("INSERT INTO files (user_id, filename, file_type, account_count, region, created_at) VALUES (?,?,?,?,?,?)",
                  (user_id, filename, file_type, count, region,
                   datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        conn.commit(); conn.close()
    except Exception: pass

def db_get_user_files(user_id: int, limit: int = 50) -> List[Tuple]:
    try:
        conn = _db_connect(); c = conn.cursor()
        c.execute("SELECT filename, file_type, account_count, region, created_at FROM files "
                  "WHERE user_id = ? ORDER BY id DESC LIMIT ?", (user_id, limit))
        rows = c.fetchall(); conn.close()
        return rows
    except Exception:
        return []

def db_get_all_files(limit: int = 100) -> List[Tuple]:
    try:
        conn = _db_connect(); c = conn.cursor()
        c.execute("SELECT f.filename, f.file_type, f.account_count, f.region, f.created_at, u.username "
                  "FROM files f LEFT JOIN users u ON f.user_id = u.id ORDER BY f.id DESC LIMIT ?", (limit,))
        rows = c.fetchall(); conn.close()
        return rows
    except Exception:
        return []

# ==================== FILE WRITERS (TXT + JSON) ====================
def _write_batch_txt_file(accounts: List[Dict[str, Any]], filepath: str, user_info: dict = None) -> bool:
    try:
        with open(filepath, "w", encoding="utf-8") as f:
            f.write("╔══════════════════════════════════════════════════════════════╗\n")
            f.write("║         🥷 NARUTO GUEST GENERATOR — ACCOUNTS 🥷             ║\n")
            f.write("╚══════════════════════════════════════════════════════════════╝\n\n")
            f.write(f"📅 Generated : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
            f.write(f"🎯 Total     : {len(accounts)}\n")
            f.write(f"🔤 Prefix    : {NAME_PREFIX}\n")
            if user_info:
                f.write(f"👤 Requested by : {user_info.get('username', 'N/A')}\n")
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
    except Exception:
        return False

def _write_batch_json_file(accounts: List[Dict[str, Any]], filepath: str, user_info: dict = None) -> bool:
    try:
        payload = {
            "generator": BOT_NAME,
            "version": BOT_VERSION,
            "generated_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "total": len(accounts),
            "prefix": NAME_PREFIX,
            "requested_by": user_info or {},
            "accounts": accounts,
        }
        with open(filepath, "w", encoding="utf-8") as f:
            json.dump(payload, f, indent=2, ensure_ascii=False)
        return True
    except Exception:
        return False

# ==================== FLASK APP ====================
app = Flask(__name__)
app.secret_key = SECRET_KEY

def get_client_ip() -> str:
    if request.headers.get("X-Forwarded-For"):
        return request.headers.get("X-Forwarded-For").split(",")[0].strip()
    if request.headers.get("X-Real-IP"):
        return request.headers.get("X-Real-IP")
    return request.remote_addr or "unknown"

def login_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            flash("Please login first.", "warning")
            return redirect(url_for("login"))
        if db_is_banned(session["user_id"]):
            session.clear()
            flash("Your account is banned.", "danger")
            return redirect(url_for("login"))
        return f(*args, **kwargs)
    return decorated

def admin_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        if "user_id" not in session:
            flash("Please login first.", "warning")
            return redirect(url_for("login"))
        user = db_get_user(session["user_id"])
        if not user or not user[3]:
            flash("Admin access required.", "danger")
            return redirect(url_for("dashboard"))
        return f(*args, **kwargs)
    return decorated

# ==================== HTML TEMPLATES (BLUE NEON) ====================
BASE_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>NARUTO GUEST GENERATOR</title>
<link href="https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700;900&family=Rajdhani:wght@400;500;600;700&display=swap" rel="stylesheet">
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
<link href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.11.0/font/bootstrap-icons.css" rel="stylesheet">
<style>
    :root {
        --bg-1: #020617;
        --bg-2: #0a1628;
        --bg-3: #0f1f3d;
        --neon: #00d9ff;
        --neon-2: #0088ff;
        --neon-3: #4d7cff;
        --green: #00ff88;
        --yellow: #ffcc00;
        --red: #ff4444;
        --card: rgba(10, 22, 40, 0.55);
        --border: rgba(0, 217, 255, 0.25);
        --text: #e8f0ff;
        --muted: #7a8fb5;
    }
    * { box-sizing: border-box; }
    html { scroll-behavior: smooth; }
    body {
        background: #020617;
        color: var(--text);
        font-family: 'Rajdhani', 'Segoe UI', sans-serif;
        min-height: 100vh;
        position: relative;
        overflow-x: hidden;
        will-change: auto;
    }
    /* Static gradient background (no repaint) */
    body::before {
        content: '';
        position: fixed; inset: 0;
        background:
            radial-gradient(circle at 15% 20%, rgba(15, 31, 61, 0.9) 0%, transparent 45%),
            radial-gradient(circle at 85% 80%, rgba(10, 30, 60, 0.9) 0%, transparent 45%),
            linear-gradient(135deg, #020617, #0a1628 50%, #0f1f3d);
        z-index: -2;
    }
    /* Subtle static grid */
    body::after {
        content: '';
        position: fixed; inset: 0;
        background-image:
            linear-gradient(rgba(0, 217, 255, 0.025) 1px, transparent 1px),
            linear-gradient(90deg, rgba(0, 217, 255, 0.025) 1px, transparent 1px);
        background-size: 48px 48px;
        pointer-events: none;
        z-index: -1;
    }
    .container, .navbar, .footer { position: relative; z-index: 2; }

    /* Navbar */
    .navbar {
        background: rgba(2, 6, 23, 0.75) !important;
        backdrop-filter: blur(16px);
        -webkit-backdrop-filter: blur(16px);
        border-bottom: 1px solid var(--border);
        padding: 12px 0;
    }
    .navbar-brand {
        font-family: 'Orbitron', sans-serif;
        font-weight: 900;
        font-size: 1.4rem;
        background: linear-gradient(135deg, var(--neon), var(--neon-2), var(--neon-3));
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        letter-spacing: 1px;
    }
    .nav-link {
        color: var(--text) !important;
        font-weight: 600;
        padding: 8px 14px !important;
        border-radius: 8px;
        transition: color 0.2s ease, background-color 0.2s ease;
    }
    .nav-link:hover {
        color: var(--neon) !important;
        background: rgba(0, 217, 255, 0.08);
    }

    /* Cards */
    .card {
        background: var(--card);
        backdrop-filter: blur(14px);
        -webkit-backdrop-filter: blur(14px);
        border: 1px solid var(--border);
        border-radius: 16px;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.35);
        transition: border-color 0.25s ease, box-shadow 0.25s ease;
    }
    .card:hover {
        border-color: rgba(0, 217, 255, 0.5);
        box-shadow: 0 12px 40px rgba(0, 217, 255, 0.12);
    }

    /* Buttons */
    .btn {
        font-family: 'Rajdhani', sans-serif;
        font-weight: 700;
        letter-spacing: 0.5px;
        border-radius: 10px;
        transition: transform 0.15s ease, box-shadow 0.2s ease, background-color 0.2s ease;
        border: none;
    }
    .btn-primary {
        background: linear-gradient(135deg, var(--neon), var(--neon-2));
        color: #001a2e;
        box-shadow: 0 4px 18px rgba(0, 217, 255, 0.35);
    }
    .btn-primary:hover {
        background: linear-gradient(135deg, var(--neon-2), var(--neon));
        color: #001a2e;
        transform: translateY(-2px);
        box-shadow: 0 8px 28px rgba(0, 217, 255, 0.55);
    }
    .btn-outline-light {
        border: 1px solid rgba(255,255,255,0.22);
        color: var(--text);
    }
    .btn-outline-light:hover {
        background: rgba(0, 217, 255, 0.12);
        border-color: var(--neon);
        color: var(--neon);
    }
    .btn-success {
        background: linear-gradient(135deg, #00b359, #00ff88);
        color: #001a0e;
        box-shadow: 0 4px 18px rgba(0, 255, 136, 0.3);
    }
    .btn-danger {
        background: linear-gradient(135deg, #cc0000, #ff4444);
        color: #fff;
        box-shadow: 0 4px 18px rgba(255, 68, 68, 0.3);
    }
    .btn-danger:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 28px rgba(255, 68, 68, 0.5);
    }
    .btn-warning {
        background: linear-gradient(135deg, #cc9900, #ffcc00);
        color: #1a1300;
        box-shadow: 0 4px 18px rgba(255, 204, 0, 0.3);
    }

    /* Forms */
    .form-control, .form-select {
        background: rgba(2, 6, 23, 0.75);
        border: 1px solid rgba(0, 217, 255, 0.22);
        color: var(--text);
        border-radius: 10px;
        padding: 12px 16px;
        font-family: 'Rajdhani', sans-serif;
        font-weight: 500;
        transition: border-color 0.2s ease, box-shadow 0.2s ease;
    }
    .form-control:focus, .form-select:focus {
        background: rgba(2, 6, 23, 0.95);
        border-color: var(--neon);
        color: var(--text);
        box-shadow: 0 0 0 3px rgba(0, 217, 255, 0.18);
    }
    .form-control::placeholder { color: var(--muted); }
    .form-label {
        color: var(--muted);
        font-weight: 600;
        text-transform: uppercase;
        font-size: 0.85rem;
        letter-spacing: 1px;
    }

    /* Alerts */
    .alert { border-radius: 12px; border: 1px solid; }
    .alert-success { background: rgba(0, 255, 136, 0.08); border-color: rgba(0, 255, 136, 0.35); color: var(--green); }
    .alert-danger { background: rgba(255, 68, 68, 0.08); border-color: rgba(255, 68, 68, 0.35); color: #ff8888; }
    .alert-warning { background: rgba(255, 204, 0, 0.08); border-color: rgba(255, 204, 0, 0.35); color: var(--yellow); }
    .alert-info { background: rgba(0, 217, 255, 0.08); border-color: rgba(0, 217, 255, 0.35); color: var(--neon); }

    /* Tables */
    .table { color: var(--text); }
    .table thead th {
        border-color: rgba(0, 217, 255, 0.28);
        color: var(--neon);
        font-family: 'Orbitron', sans-serif;
        font-size: 0.8rem;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    .table td { border-color: rgba(0, 217, 255, 0.12); }
    .table-striped > tbody > tr:nth-of-type(odd) > td { background: rgba(255, 255, 255, 0.015); }

    /* Badges */
    .badge { font-weight: 700; padding: 6px 12px; border-radius: 8px; }
    .badge-active { background: rgba(0, 255, 136, 0.12); color: var(--green); border: 1px solid rgba(0, 255, 136, 0.35); }
    .badge-banned { background: rgba(255, 68, 68, 0.12); color: #ff8888; border: 1px solid rgba(255, 68, 68, 0.35); }
    .badge-info { background: rgba(0, 217, 255, 0.12); color: var(--neon); border: 1px solid rgba(0, 217, 255, 0.35); }
    .badge-warn { background: rgba(255, 204, 0, 0.12); color: var(--yellow); border: 1px solid rgba(255, 204, 0, 0.35); }

    /* Progress bar - smooth GPU animated */
    .progress {
        background: rgba(255, 255, 255, 0.04);
        border-radius: 10px;
        height: 22px;
        overflow: hidden;
        border: 1px solid rgba(0, 217, 255, 0.18);
    }
    .progress-bar {
        background: linear-gradient(90deg, var(--neon), var(--neon-2), var(--neon-3), var(--neon));
        background-size: 300% 100%;
        animation: gradient-shift 3s linear infinite;
        font-weight: 700;
        color: #001a2e;
        transition: width 0.4s ease;
        will-change: width;
    }
    @keyframes gradient-shift {
        0% { background-position: 0% 50%; }
        100% { background-position: 300% 50%; }
    }

    /* Log console */
    .log-console {
        background: #01040a;
        border: 1px solid rgba(0, 217, 255, 0.28);
        border-radius: 12px;
        padding: 14px;
        font-family: 'JetBrains Mono', 'Courier New', monospace;
        font-size: 0.8rem;
        height: 320px;
        overflow-y: auto;
        box-shadow: inset 0 0 24px rgba(0, 217, 255, 0.04);
    }
    .log-console::-webkit-scrollbar { width: 8px; }
    .log-console::-webkit-scrollbar-track { background: #0a1628; border-radius: 4px; }
    .log-console::-webkit-scrollbar-thumb { background: var(--neon); border-radius: 4px; }
    .log-line { padding: 4px 6px; border-radius: 4px; margin-bottom: 2px; line-height: 1.4; word-break: break-word; }
    .log-line.info { color: #7fb8ff; }
    .log-line.success { color: var(--green); }
    .log-line.warn { color: var(--yellow); }
    .log-line.error { color: #ff6b6b; }
    .log-line.http { color: var(--neon); }
    .log-ts { color: var(--muted); margin-right: 8px; }

    /* Developer FAB - gentle pulse only on shadow (cheap) */
    .dev-fab {
        position: fixed;
        bottom: 24px;
        right: 24px;
        z-index: 999;
        display: flex;
        align-items: center;
        gap: 10px;
        padding: 13px 20px;
        background: linear-gradient(135deg, #0088cc, #00d9ff);
        color: #001a2e;
        border-radius: 50px;
        text-decoration: none;
        font-weight: 700;
        font-family: 'Rajdhani', sans-serif;
        letter-spacing: 0.5px;
        box-shadow: 0 8px 30px rgba(0, 217, 255, 0.45);
        transition: transform 0.2s ease, box-shadow 0.25s ease;
    }
    .dev-fab:hover {
        color: #001a2e;
        transform: translateY(-3px) scale(1.04);
        box-shadow: 0 12px 38px rgba(0, 217, 255, 0.7);
    }
    .dev-fab i { font-size: 1.25rem; }

    /* Hero */
    .hero { text-align: center; padding: 40px 20px; }
    .hero h1 {
        font-family: 'Orbitron', sans-serif;
        font-weight: 900;
        font-size: clamp(2rem, 5vw, 3.4rem);
        background: linear-gradient(135deg, var(--neon), var(--neon-2), var(--neon-3));
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
        letter-spacing: 2px;
        margin-bottom: 10px;
    }
    .hero p { color: var(--muted); font-size: 1.1rem; }
    .glow-divider {
        height: 1px;
        background: linear-gradient(90deg, transparent, var(--neon), var(--neon-3), transparent);
        margin: 30px 0;
        opacity: 0.5;
    }
    .stat-box {
        background: rgba(10, 22, 40, 0.6);
        border: 1px solid var(--border);
        border-radius: 14px;
        padding: 20px;
        text-align: center;
        transition: border-color 0.25s ease, transform 0.2s ease;
    }
    .stat-box:hover {
        border-color: var(--neon);
        transform: translateY(-2px);
    }
    .stat-box h2 {
        font-family: 'Orbitron', sans-serif;
        font-size: 2rem;
        color: var(--neon);
        margin: 0;
    }
    .stat-box h5 {
        color: var(--muted);
        font-size: 0.82rem;
        text-transform: uppercase;
        letter-spacing: 1px;
        margin-bottom: 8px;
    }

    .footer {
        text-align: center;
        padding: 30px 20px;
        color: var(--muted);
        font-size: 0.85rem;
        border-top: 1px solid var(--border);
        margin-top: 60px;
        background: rgba(2, 6, 23, 0.5);
    }
    .footer a { color: var(--neon); text-decoration: none; }
    .footer a:hover { text-decoration: underline; }
    code { color: var(--neon); background: rgba(0, 217, 255, 0.08); padding: 2px 6px; border-radius: 4px; }

    /* Nav tabs */
    .nav-tabs { border-bottom: 1px solid var(--border); }
    .nav-tabs .nav-link {
        border: none;
        color: var(--muted) !important;
        background: transparent;
    }
    .nav-tabs .nav-link.active {
        color: var(--neon) !important;
        background: rgba(0, 217, 255, 0.08);
        border-bottom: 2px solid var(--neon);
    }

    @media (max-width: 768px) {
        .dev-fab { padding: 11px 14px; font-size: 0.85rem; }
        .dev-fab span { display: none; }
    }

    /* Reduce motion for accessibility + low-power devices */
    @media (prefers-reduced-motion: reduce) {
        *, *::before, *::after {
            animation: none !important;
            transition: none !important;
        }
    }
</style>
</head>
<body>
<nav class="navbar navbar-expand-lg navbar-dark">
    <div class="container">
        <a class="navbar-brand" href="/">🥷 NARUTO GUEST</a>
        <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navMenu">
            <span class="navbar-toggler-icon"></span>
        </button>
        <div class="collapse navbar-collapse" id="navMenu">
            <ul class="navbar-nav ms-auto">
                {% if session.get('user_id') %}
                <li class="nav-item"><a class="nav-link" href="/dashboard"><i class="bi bi-house-door"></i> Dashboard</a></li>
                <li class="nav-item"><a class="nav-link" href="/generate"><i class="bi bi-rocket-takeoff"></i> Generate</a></li>
                <li class="nav-item"><a class="nav-link" href="/myaccounts"><i class="bi bi-folder"></i> My Accounts</a></li>
                <li class="nav-item"><a class="nav-link" href="/downloads"><i class="bi bi-download"></i> Downloads</a></li>
                {% if session.get('is_admin') %}
                <li class="nav-item"><a class="nav-link" href="/admin"><i class="bi bi-shield-lock"></i> Admin</a></li>
                {% endif %}
                <li class="nav-item"><a class="nav-link" href="/profile"><i class="bi bi-person"></i> Profile</a></li>
                <li class="nav-item"><a class="nav-link" href="/logout"><i class="bi bi-box-arrow-right"></i> Logout</a></li>
                {% else %}
                <li class="nav-item"><a class="nav-link" href="/login"><i class="bi bi-box-arrow-in-right"></i> Login</a></li>
                <li class="nav-item"><a class="nav-link" href="/register"><i class="bi bi-person-plus"></i> Register</a></li>
                {% endif %}
            </ul>
        </div>
    </div>
</nav>
<div class="container mt-4">
    {% with messages = get_flashed_messages(with_categories=true) %}
        {% for category, message in messages %}
            <div class="alert alert-{{ category }} alert-dismissible fade show">{{ message }}
                <button type="button" class="btn-close btn-close-white" data-bs-dismiss="alert"></button>
            </div>
        {% endfor %}
    {% endwith %}
    {% block content %}{% endblock %}
</div>
<div class="footer">
    🥷 <strong>NARUTO GUEST GENERATOR</strong> &copy; {{ year }} — v{{ version }}<br>
    Developed by <a href="{{ dev_telegram }}" target="_blank">NARUTO UZUMAKI</a>
</div>
<a href="{{ dev_telegram }}" target="_blank" class="dev-fab" title="Contact Developer">
    <i class="bi bi-telegram"></i>
    <span>Developer</span>
</a>
<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
</body>
</html>
"""

LOGIN_HTML = BASE_HTML.replace("{% block content %}{% endblock %}", """
<div class="row justify-content-center">
    <div class="col-md-5">
        <div class="card p-4">
            <div class="hero">
                <h1>🔑 LOGIN</h1>
                <p>Access your account</p>
            </div>
            <form method="POST">
                <div class="mb-3">
                    <label class="form-label"><i class="bi bi-person"></i> Username</label>
                    <input type="text" name="username" class="form-control" required autofocus>
                </div>
                <div class="mb-3">
                    <label class="form-label"><i class="bi bi-key"></i> Password</label>
                    <input type="password" name="password" class="form-control" required>
                </div>
                <button type="submit" class="btn btn-primary w-100 py-2">
                    <i class="bi bi-box-arrow-in-right"></i> Login
                </button>
            </form>
            <p class="text-center mt-3 mb-0" style="color: var(--muted);">
                No account? <a href="/register" style="color: var(--neon);">Register here</a>
            </p>
        </div>
    </div>
</div>
""")

REGISTER_HTML = BASE_HTML.replace("{% block content %}{% endblock %}", """
<div class="row justify-content-center">
    <div class="col-md-5">
        <div class="card p-4">
            <div class="hero">
                <h1>📝 REGISTER</h1>
                <p>Create your website account</p>
            </div>
            <div class="alert alert-info mb-3">
                <i class="bi bi-info-circle"></i> <strong>1 IP = 1 Website Account</strong><br>
                <small>Each IP address can register only 1 website account. Contact developer to lift this limit.</small>
            </div>
            <form method="POST">
                <div class="mb-3">
                    <label class="form-label"><i class="bi bi-person"></i> Username</label>
                    <input type="text" name="username" class="form-control" required minlength="3">
                </div>
                <div class="mb-3">
                    <label class="form-label"><i class="bi bi-key"></i> Password</label>
                    <input type="password" name="password" class="form-control" required minlength="4">
                </div>
                <button type="submit" class="btn btn-primary w-100 py-2">
                    <i class="bi bi-person-plus"></i> Register
                </button>
            </form>
            <p class="text-center mt-3 mb-0" style="color: var(--muted);">
                Already have an account? <a href="/login" style="color: var(--neon);">Login here</a>
            </p>
        </div>
    </div>
</div>
""")

DASHBOARD_HTML = BASE_HTML.replace("{% block content %}{% endblock %}", """
<div class="hero">
    <h1>🏠 DASHBOARD</h1>
    <p>Welcome back, <strong style="color: var(--neon);">{{ user[1] }}</strong>! 🎉</p>
</div>
<div class="row g-3">
    <div class="col-md-3">
        <div class="stat-box">
            <h5><i class="bi bi-trophy"></i> Total Generated</h5>
            <h2>{{ user[5] }}</h2>
        </div>
    </div>
    <div class="col-md-3">
        <div class="stat-box">
            <h5><i class="bi bi-calendar"></i> Joined</h5>
            <p class="mb-0" style="color: var(--text);">{{ user[6] }}</p>
        </div>
    </div>
    <div class="col-md-3">
        <div class="stat-box">
            <h5><i class="bi bi-globe"></i> Your IP</h5>
            <p class="mb-0" style="color: var(--neon);"><code>{{ user[7] or 'Unknown' }}</code></p>
        </div>
    </div>
    <div class="col-md-3">
        <div class="stat-box">
            <h5><i class="bi bi-shield-check"></i> Status</h5>
            <span class="badge {{ 'badge-banned' if user[4] else 'badge-active' }}">
                {{ 'Banned' if user[4] else 'Active' }}
            </span>
        </div>
    </div>
</div>
<div class="glow-divider"></div>
<div class="card p-4">
    <h3 style="font-family: Orbitron;">🚀 Quick Actions</h3>
    <div class="d-flex flex-wrap gap-2 mt-3">
        <a href="/generate" class="btn btn-primary btn-lg"><i class="bi bi-rocket-takeoff"></i> Generate Accounts</a>
        <a href="/myaccounts" class="btn btn-outline-light btn-lg"><i class="bi bi-folder"></i> My Accounts</a>
        <a href="/downloads" class="btn btn-outline-light btn-lg"><i class="bi bi-download"></i> Downloads</a>
        <a href="/profile" class="btn btn-outline-light btn-lg"><i class="bi bi-person"></i> Profile</a>
    </div>
</div>
""")

GENERATE_HTML = BASE_HTML.replace("{% block content %}{% endblock %}", """
<div class="hero">
    <h1>🚀 GENERATE ACCOUNTS</h1>
    <p>Create Free Fire guest accounts with live status</p>
</div>
<div class="alert alert-info mb-3">
    <i class="bi bi-info-circle"></i> <strong>Per Batch Limit: {{ batch_limit }} accounts</strong>
    — Need more? <a href="{{ dev_telegram }}" target="_blank" style="color: var(--neon); font-weight:700;">Contact Developer</a>
</div>
<div class="row g-3">
    <div class="col-lg-7">
        <div class="card p-4">
            <form id="genForm">
                <div class="mb-3">
                    <label class="form-label"><i class="bi bi-hash"></i> Number of Accounts (1–{{ batch_limit }})</label>
                    <input type="number" name="count" id="count" class="form-control" min="1" max="{{ batch_limit }}" value="5" required>
                    <small style="color: var(--muted);">Max {{ batch_limit }} per batch. Need more? Contact Developer.</small>
                </div>
                <div class="mb-3">
                    <label class="form-label"><i class="bi bi-globe"></i> Region</label>
                    <select name="region" id="region" class="form-select">
                        {% for r in regions %}
                        <option value="{{ r }}" {{ 'selected' if r == 'BD' else '' }}>{{ r }}</option>
                        {% endfor %}
                    </select>
                </div>
                <div class="d-flex gap-2 flex-wrap">
                    <button type="submit" class="btn btn-primary flex-fill py-2" id="genBtn">
                        <i class="bi bi-play-fill"></i> Start Generation
                    </button>
                    <button type="button" class="btn btn-danger py-2" id="cancelBtn" style="display:none;">
                        <i class="bi bi-x-circle"></i> Cancel
                    </button>
                </div>
                <div class="mt-3">
                    <a href="{{ dev_telegram }}" target="_blank" class="btn btn-warning w-100">
                        <i class="bi bi-telegram"></i> Need More? Contact Developer
                    </a>
                </div>
            </form>
            <div id="progressWrap" class="mt-4" style="display:none;">
                <div class="d-flex justify-content-between mb-2">
                    <span style="color: var(--muted); font-weight: 600;">PROGRESS</span>
                    <span id="progressPct" style="color: var(--neon); font-weight: 700;">0%</span>
                </div>
                <div class="progress">
                    <div id="progressBar" class="progress-bar" style="width:0%">0%</div>
                </div>
                <div class="row g-2 mt-3">
                    <div class="col-6 col-md-3">
                        <div class="stat-box py-2">
                            <h5 style="font-size:0.7rem;">Created</h5>
                            <h2 id="createdCount" style="font-size:1.4rem;">0</h2>
                        </div>
                    </div>
                    <div class="col-6 col-md-3">
                        <div class="stat-box py-2">
                            <h5 style="font-size:0.7rem;">Failed</h5>
                            <h2 id="failedCount" style="font-size:1.4rem; color: var(--red);">0</h2>
                        </div>
                    </div>
                    <div class="col-6 col-md-3">
                        <div class="stat-box py-2">
                            <h5 style="font-size:0.7rem;">Elapsed</h5>
                            <h2 id="elapsedTime" style="font-size:1.4rem;">0s</h2>
                        </div>
                    </div>
                    <div class="col-6 col-md-3">
                        <div class="stat-box py-2">
                            <h5 style="font-size:0.7rem;">Speed</h5>
                            <h2 id="speedVal" style="font-size:1.4rem;">0/m</h2>
                        </div>
                    </div>
                </div>
            </div>
            <div id="result" class="mt-3"></div>
        </div>
    </div>
    <div class="col-lg-5">
        <div class="card p-4">
            <div class="d-flex justify-content-between align-items-center mb-3">
                <h3 style="font-family: Orbitron; margin: 0;">📡 Live Console</h3>
                <span class="badge badge-active" id="liveDot">● LIVE</span>
            </div>
            <div class="log-console" id="logConsole">
                <div class="log-line info"><span class="log-ts">--:--:--</span> Waiting for generation...</div>
            </div>
        </div>
    </div>
</div>
<script>
const LEVEL_ICONS = {info: 'ℹ️', success: '✅', warn: '⚠️', error: '❌', http: '🌐'};
let eventSource = null;
let startTime = 0;
let timerInterval = null;
let created = 0;
let failed = 0;

function addLog(level, msg, detail, ts) {
    const consoleEl = document.getElementById('logConsole');
    const div = document.createElement('div');
    div.className = 'log-line ' + level;
    div.innerHTML = `<span class="log-ts">${ts || '--:--:--'}</span> ${LEVEL_ICONS[level] || '•'} ${msg}${detail ? ' <span style="color: var(--muted);">→ ' + detail + '</span>' : ''}`;
    consoleEl.appendChild(div);
    consoleEl.scrollTop = consoleEl.scrollHeight;
    while (consoleEl.children.length > 200) consoleEl.removeChild(consoleEl.firstChild);
}

function updateStats(count) {
    const pct = Math.min(100, Math.round((created / count) * 100));
    const bar = document.getElementById('progressBar');
    bar.style.width = pct + '%';
    bar.textContent = pct + '%';
    document.getElementById('progressPct').textContent = pct + '%';
    document.getElementById('createdCount').textContent = created;
    document.getElementById('failedCount').textContent = failed;
    const elapsed = Math.floor((Date.now() - startTime) / 1000);
    document.getElementById('elapsedTime').textContent = elapsed + 's';
    const speed = elapsed > 0 ? Math.round((created / elapsed) * 60) : 0;
    document.getElementById('speedVal').textContent = speed + '/m';
}

function startTimer(count) {
    clearInterval(timerInterval);
    timerInterval = setInterval(() => updateStats(count), 700);
}
function stopTimer() { clearInterval(timerInterval); }

document.getElementById('genForm').addEventListener('submit', function(e) {
    e.preventDefault();
    const count = parseInt(document.getElementById('count').value);
    const region = document.getElementById('region').value;
    const genBtn = document.getElementById('genBtn');
    const cancelBtn = document.getElementById('cancelBtn');
    const progressWrap = document.getElementById('progressWrap');
    const result = document.getElementById('result');
    const consoleEl = document.getElementById('logConsole');

    if (count < 1) { alert('Please enter at least 1'); return; }

    genBtn.disabled = true;
    cancelBtn.style.display = 'inline-block';
    cancelBtn.disabled = false;
    progressWrap.style.display = 'block';
    result.innerHTML = '';
    consoleEl.innerHTML = '';
    created = 0; failed = 0;
    startTime = Date.now();
    const bar = document.getElementById('progressBar');
    bar.style.width = '0%';
    bar.textContent = '0%';
    document.getElementById('progressPct').textContent = '0%';
    document.getElementById('createdCount').textContent = '0';
    document.getElementById('failedCount').textContent = '0';
    document.getElementById('elapsedTime').textContent = '0s';
    document.getElementById('speedVal').textContent = '0/m';

    addLog('info', `Starting generation: ${count} accounts in ${region}`, '');
    startTimer(count);

    eventSource = new EventSource(`/generate/stream?count=${count}&region=${region}`);

    eventSource.onmessage = function(event) {
        const data = JSON.parse(event.data);
        if (data.type === 'log') {
            addLog(data.level, data.msg, data.detail, data.ts);
            if (data.level === 'error') failed++;
        } else if (data.type === 'progress') {
            created = data.done;
            updateStats(count);
        } else if (data.type === 'done') {
            eventSource.close(); stopTimer();
            genBtn.disabled = false; cancelBtn.style.display = 'none';
            created = data.created;
            updateStats(count);
            if (data.cancelled) addLog('warn', 'Process cancelled by user', '');
            else addLog('success', `Generation complete: ${data.created} accounts`, '');
            if (data.file_url) {
                result.innerHTML = `
                    <div class="alert alert-success">
                        <h5 style="font-family: Orbitron;">✅ ${data.cancelled ? 'Cancelled' : 'Complete'} — ${data.created} accounts</h5>
                        <p class="mb-2">Download your files (also saved in Downloads page):</p>
                        <a href="${data.file_url}" class="btn btn-primary btn-sm">
                            <i class="bi bi-file-earmark-text"></i> Download TXT
                        </a>
                        <a href="${data.json_url}" class="btn btn-success btn-sm">
                            <i class="bi bi-file-earmark-code"></i> Download JSON
                        </a>
                    </div>`;
            } else {
                result.innerHTML = '<div class="alert alert-warning">No accounts were generated. Please try again.</div>';
            }
        } else if (data.type === 'error') {
            eventSource.close(); stopTimer();
            genBtn.disabled = false; cancelBtn.style.display = 'none';
            addLog('error', data.message, '');
            result.innerHTML = `<div class="alert alert-danger">❌ ${data.message}</div>`;
        }
    };

    eventSource.onerror = function() {
        if (eventSource) eventSource.close();
        stopTimer();
        genBtn.disabled = false; cancelBtn.style.display = 'none';
        addLog('error', 'Connection lost', '');
    };

    cancelBtn.onclick = function() {
        fetch('/generate/cancel', { method: 'POST' });
        cancelBtn.disabled = true;
        addLog('warn', 'Cancel requested...', '');
    };
});
</script>
""")

MYACCOUNTS_HTML = BASE_HTML.replace("{% block content %}{% endblock %}", """
<div class="hero">
    <h1>📁 MY ACCOUNTS</h1>
    <p>Your generated accounts</p>
</div>
<div class="card p-4">
    {% if accounts %}
    <div class="table-responsive">
        <table class="table table-hover">
            <thead>
                <tr><th>UID</th><th>Name</th><th>Region</th><th>Status</th><th>Created</th></tr>
            </thead>
            <tbody>
                {% for a in accounts %}
                <tr>
                    <td><code>{{ a[0] }}</code></td>
                    <td>{{ a[2] }}</td>
                    <td><span class="badge badge-active">{{ a[3] }}</span></td>
                    <td><span class="badge badge-active">{{ a[4] }}</span></td>
                    <td style="color: var(--muted);">{{ a[5] }}</td>
                </tr>
                {% endfor %}
            </tbody>
        </table>
    </div>
    {% else %}
    <div class="text-center py-5">
        <h3 style="color: var(--muted);">📭 No accounts yet</h3>
        <p style="color: var(--muted);">Start generating accounts now!</p>
        <a href="/generate" class="btn btn-primary"><i class="bi bi-rocket-takeoff"></i> Generate</a>
    </div>
    {% endif %}
</div>
""")

DOWNLOADS_HTML = BASE_HTML.replace("{% block content %}{% endblock %}", """
<div class="hero">
    <h1>📥 DOWNLOADS</h1>
    <p>All your generated files (permanent storage)</p>
</div>
<div class="card p-4">
    {% if files %}
    <div class="table-responsive">
        <table class="table table-hover">
            <thead>
                <tr><th>Filename</th><th>Type</th><th>Accounts</th><th>Region</th><th>Created</th><th>Action</th></tr>
            </thead>
            <tbody>
                {% for f in files %}
                <tr>
                    <td><code>{{ f[0] }}</code></td>
                    <td>
                        {% if f[1] == 'txt' %}
                            <span class="badge badge-info">TXT</span>
                        {% else %}
                            <span class="badge badge-warn">JSON</span>
                        {% endif %}
                    </td>
                    <td>{{ f[2] }}</td>
                    <td><span class="badge badge-active">{{ f[3] }}</span></td>
                    <td style="color: var(--muted);">{{ f[4] }}</td>
                    <td>
                        <a href="/download/{{ f[0] }}" class="btn btn-primary btn-sm">
                            <i class="bi bi-download"></i> Download
                        </a>
                    </td>
                </tr>
                {% endfor %}
            </tbody>
        </table>
    </div>
    {% else %}
    <div class="text-center py-5">
        <h3 style="color: var(--muted);">📭 No files yet</h3>
        <p style="color: var(--muted);">Generate accounts to create files!</p>
        <a href="/generate" class="btn btn-primary"><i class="bi bi-rocket-takeoff"></i> Generate</a>
    </div>
    {% endif %}
</div>
""")

PROFILE_HTML = BASE_HTML.replace("{% block content %}{% endblock %}", """
<div class="hero">
    <h1>👤 PROFILE</h1>
    <p>Your account information</p>
</div>
<div class="row g-3">
    <div class="col-md-4">
        <div class="stat-box">
            <h5><i class="bi bi-person-circle"></i> Username</h5>
            <h2 style="font-size:1.5rem;">{{ user[1] }}</h2>
        </div>
    </div>
    <div class="col-md-4">
        <div class="stat-box">
            <h5><i class="bi bi-shield"></i> Role</h5>
            <span class="badge badge-active" style="font-size:1rem; padding:10px 20px;">
                {{ '🛡️ Admin' if user[3] else '👤 User' }}
            </span>
        </div>
    </div>
    <div class="col-md-4">
        <div class="stat-box">
            <h5><i class="bi bi-check-circle"></i> Status</h5>
            <span class="badge {{ 'badge-banned' if user[4] else 'badge-active' }}" style="font-size:1rem; padding:10px 20px;">
                {{ '❌ Banned' if user[4] else '✅ Active' }}
            </span>
        </div>
    </div>
    <div class="col-md-4">
        <div class="stat-box">
            <h5><i class="bi bi-trophy"></i> Total Generated</h5>
            <h2>{{ user[5] }}</h2>
        </div>
    </div>
    <div class="col-md-4">
        <div class="stat-box">
            <h5><i class="bi bi-calendar"></i> Member Since</h5>
            <p class="mb-0" style="color: var(--text); font-size:1.1rem;">{{ user[6] }}</p>
        </div>
    </div>
    <div class="col-md-4">
        <div class="stat-box">
            <h5><i class="bi bi-globe"></i> Last IP</h5>
            <p class="mb-0" style="color: var(--neon);"><code>{{ user[7] or 'Unknown' }}</code></p>
        </div>
    </div>
</div>
""")

ADMIN_HTML = BASE_HTML.replace("{% block content %}{% endblock %}", """
<div class="hero">
    <h1>🛡️ ADMIN PANEL</h1>
    <p>Complete management dashboard</p>
</div>
<div class="row g-3">
    <div class="col-md-2">
        <div class="stat-box"><h5><i class="bi bi-people"></i> Users</h5><h2>{{ stats.total_users }}</h2></div>
    </div>
    <div class="col-md-2">
        <div class="stat-box"><h5><i class="bi bi-slash-circle"></i> Banned</h5><h2 style="color: var(--red);">{{ stats.banned_users }}</h2></div>
    </div>
    <div class="col-md-2">
        <div class="stat-box"><h5><i class="bi bi-trophy"></i> Accounts</h5><h2 style="color: var(--green);">{{ stats.total_accounts }}</h2></div>
    </div>
    <div class="col-md-2">
        <div class="stat-box"><h5><i class="bi bi-globe"></i> Site IPs</h5><h2>{{ stats.total_ips }}</h2></div>
    </div>
    <div class="col-md-2">
        <div class="stat-box"><h5><i class="bi bi-lock"></i> Blocked IPs</h5><h2 style="color: var(--red);">{{ stats.blocked_ips }}</h2></div>
    </div>
    <div class="col-md-2">
        <div class="stat-box"><h5><i class="bi bi-file-earmark"></i> Files</h5><h2>{{ stats.total_files }}</h2></div>
    </div>
</div>

<div class="glow-divider"></div>

<ul class="nav nav-tabs" id="adminTabs" role="tablist">
    <li class="nav-item"><a class="nav-link active" data-bs-toggle="tab" href="#tab-users">👥 Users</a></li>
    <li class="nav-item"><a class="nav-link" data-bs-toggle="tab" href="#tab-ips">🌐 Site IPs</a></li>
    <li class="nav-item"><a class="nav-link" data-bs-toggle="tab" href="#tab-files">📁 Files</a></li>
</ul>
<div class="tab-content mt-3">
    <div class="tab-pane fade show active" id="tab-users">
        <div class="card p-4">
            <h3 style="font-family: Orbitron;">👥 Users</h3>
            <div class="table-responsive">
                <table class="table table-hover">
                    <thead>
                        <tr><th>ID</th><th>Username</th><th>Generated</th><th>Status</th><th>Register IP</th><th>Last IP</th><th>Joined</th><th>Action</th></tr>
                    </thead>
                    <tbody>
                        {% for u in users %}
                        <tr>
                            <td><code>{{ u[0] }}</code></td>
                            <td><strong>{{ u[1] }}</strong></td>
                            <td>{{ u[2] }}</td>
                            <td>
                                {% if u[3] %}
                                    <span class="badge badge-banned">Banned</span>
                                {% else %}
                                    <span class="badge badge-active">Active</span>
                                {% endif %}
                            </td>
                            <td><code>{{ u[7] or '-' }}</code></td>
                            <td><code>{{ u[5] or '-' }}</code></td>
                            <td style="color: var(--muted);">{{ u[4] }}</td>
                            <td>
                                {% if u[3] %}
                                <a href="/admin/unban/{{ u[0] }}" class="btn btn-sm btn-success">Unban</a>
                                {% else %}
                                <a href="/admin/ban/{{ u[0] }}" class="btn btn-sm btn-danger">Ban</a>
                                {% endif %}
                            </td>
                        </tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
        </div>
    </div>
    <div class="tab-pane fade" id="tab-ips">
        <div class="card p-4">
            <h3 style="font-family: Orbitron;">🌐 Site IP Records</h3>
            <p style="color: var(--muted);">
                <strong>Website registration:</strong> 1 IP = 1 website account.
                Unblock an IP to allow a new website account from that IP.
                <br>
                <small>Note: Guest account generation is <strong>NOT</strong> restricted by IP.</small>
            </p>
            <form method="POST" action="/admin/ip/allow" class="d-flex gap-2 mb-3 flex-wrap">
                <input type="text" name="ip_address" class="form-control flex-fill" placeholder="Enter IP to allow (e.g. 192.168.1.1)" required>
                <button type="submit" class="btn btn-warning"><i class="bi bi-plus-circle"></i> Allow IP</button>
            </form>
            <div class="table-responsive">
                <table class="table table-hover">
                    <thead>
                        <tr><th>IP Address</th><th>Owner</th><th>User ID</th><th>Created</th><th>Status</th><th>Action</th></tr>
                    </thead>
                    <tbody>
                        {% for ip in ips %}
                        <tr>
                            <td><code>{{ ip[1] }}</code></td>
                            <td>{{ ip[3] or '-' }}</td>
                            <td>{{ ip[2] or '-' }}</td>
                            <td style="color: var(--muted);">{{ ip[4] }}</td>
                            <td>
                                {% if ip[6] %}
                                    <span class="badge badge-active">✅ Unblocked</span>
                                {% elif ip[5] %}
                                    <span class="badge badge-banned">🚫 Blocked</span>
                                {% else %}
                                    <span class="badge badge-warn">⚠️ Has Account</span>
                                {% endif %}
                            </td>
                            <td>
                                {% if ip[6] %}
                                <a href="/admin/ip/block/{{ ip[1] }}" class="btn btn-sm btn-danger">Block</a>
                                {% else %}
                                <a href="/admin/ip/unblock/{{ ip[1] }}" class="btn btn-sm btn-success">Unblock</a>
                                {% endif %}
                            </td>
                        </tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
        </div>
    </div>
    <div class="tab-pane fade" id="tab-files">
        <div class="card p-4">
            <h3 style="font-family: Orbitron;">📁 All Files</h3>
            <div class="table-responsive">
                <table class="table table-hover">
                    <thead>
                        <tr><th>Filename</th><th>Type</th><th>Accounts</th><th>Region</th><th>Owner</th><th>Created</th><th>Action</th></tr>
                    </thead>
                    <tbody>
                        {% for f in files %}
                        <tr>
                            <td><code>{{ f[0] }}</code></td>
                            <td>
                                {% if f[1] == 'txt' %}
                                    <span class="badge badge-info">TXT</span>
                                {% else %}
                                    <span class="badge badge-warn">JSON</span>
                                {% endif %}
                            </td>
                            <td>{{ f[2] }}</td>
                            <td><span class="badge badge-active">{{ f[3] }}</span></td>
                            <td>{{ f[5] or '-' }}</td>
                            <td style="color: var(--muted);">{{ f[4] }}</td>
                            <td>
                                <a href="/download/{{ f[0] }}" class="btn btn-primary btn-sm">
                                    <i class="bi bi-download"></i>
                                </a>
                            </td>
                        </tr>
                        {% endfor %}
                    </tbody>
                </table>
            </div>
        </div>
    </div>
</div>
""")

# ==================== ROUTES ====================
def _render(tpl, **kw):
    return render_template_string(
        tpl, year=datetime.now().year, version=BOT_VERSION,
        dev_telegram=DEV_TELEGRAM, **kw
    )

@app.route("/")
def index():
    if "user_id" in session:
        return redirect(url_for("dashboard"))
    return redirect(url_for("login"))

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        user = db_get_user_by_username(username)
        if user and check_password_hash(user[2], password):
            if user[4]:
                flash("Your account is banned. Reason: " + (user[5] or "N/A"), "danger")
                return redirect(url_for("login"))
            session["user_id"] = user[0]
            session["username"] = user[1]
            session["is_admin"] = bool(user[3])
            db_update_user_ip(user[0], get_client_ip())
            flash(f"Welcome back, {username}! 🎉", "success")
            return redirect(url_for("dashboard"))
        flash("Invalid username or password.", "danger")
    return _render(LOGIN_HTML)

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        ip = get_client_ip()
        # Site IP limit check (1 IP = 1 website account)
        allowed, reason = db_check_site_ip_limit(ip)
        if not allowed:
            return _render(REGISTER_HTML, ip_blocked=True, ip_reason=reason, ip_address=ip)
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        if len(username) < 3 or len(password) < 4:
            flash("Username must be 3+ chars and password 4+ chars.", "danger")
            return redirect(url_for("register"))
        if db_create_user(username, password, register_ip=ip):
            # Register this IP as used
            user = db_get_user_by_username(username)
            if user:
                db_register_site_ip(ip, user[0], username)
            flash("Account created! Please login.", "success")
            return redirect(url_for("login"))
        flash("Username already taken.", "danger")
    # Check on GET too — warn the user upfront
    ip = get_client_ip()
    allowed, reason = db_check_site_ip_limit(ip)
    return _render(REGISTER_HTML, ip_blocked=(not allowed), ip_reason=reason, ip_address=ip)

@app.route("/logout")
def logout():
    session.clear()
    flash("Logged out successfully.", "success")
    return redirect(url_for("login"))

@app.route("/dashboard")
@login_required
def dashboard():
    user = db_get_user(session["user_id"])
    return _render(DASHBOARD_HTML, user=user)

@app.route("/generate")
@login_required
def generate_page():
    return _render(GENERATE_HTML, regions=REGION_LIST, batch_limit=PER_USER_BATCH_LIMIT)

@app.route("/generate/stream")
@login_required
def generate_stream():
    user_id = session["user_id"]
    username = session.get("username", "N/A")
    ip = get_client_ip()
    count = min(int(request.args.get("count", 1)), MAX_ACCOUNTS)
    region = request.args.get("region", "BD").upper()
    if region not in REGION_LIST:
        region = "BD"

    # Per-user batch limit
    if count > PER_USER_BATCH_LIMIT:
        def err_stream():
            yield f"data: {json.dumps({'type':'error','message':f'Max {PER_USER_BATCH_LIMIT} accounts per batch. Contact developer for higher limit.'})}\n\n"
        return Response(stream_with_context(err_stream()), mimetype="text/event-stream")

    def event_stream():
        cancel_flags[user_id] = False
        active_jobs[user_id] = True
        results = []
        q = log_bus.subscribe(user_id)

        yield f"data: {json.dumps({'type':'progress','done':0,'total':count})}\n\n"

        for i in range(1, count + 1):
            if cancel_flags.get(user_id):
                break
            while q:
                try:
                    m = q.pop(0)
                    yield f"data: {json.dumps({'type':'log', **m})}\n\n"
                except Exception:
                    break

            acc = None
            attempt = 0
            while acc is None:
                if cancel_flags.get(user_id):
                    break
                attempt += 1
                if attempt > 5:
                    break
                try:
                    # NOTE: No IP limit here — guest account generation is unlimited by IP
                    acc = AccountGenerator.create_one(
                        region=region, prefix=NAME_PREFIX,
                        active_mode=True, user_id=user_id
                    )
                except Exception as e:
                    _emit(user_id, "error", "Generation exception", str(e)[:120])
                    acc = None
                if acc is None and not cancel_flags.get(user_id):
                    time.sleep(0.5)

            while q:
                try:
                    m = q.pop(0)
                    yield f"data: {json.dumps({'type':'log', **m})}\n\n"
                except Exception:
                    break

            if acc is None:
                continue
            results.append(acc)
            db_record_account(user_id, acc, ip)
            db_log(user_id, "generate", f"uid={acc['uid']} region={region} ip={ip}")
            yield f"data: {json.dumps({'type':'progress','done':len(results),'total':count})}\n\n"

        while q:
            try:
                m = q.pop(0)
                yield f"data: {json.dumps({'type':'log', **m})}\n\n"
            except Exception:
                break

        # Write TXT + JSON files (permanent, in ACCOUNTS_DIR)
        file_url = None
        json_url = None
        if results:
            ts = int(time.time())
            base_name = f"NARUTO_GUEST_{user_id}_{ts}"
            txt_name = f"{base_name}.txt"
            json_name = f"{base_name}.json"
            txt_path = os.path.join(ACCOUNTS_DIR, txt_name)
            json_path = os.path.join(ACCOUNTS_DIR, json_name)
            user_info = {"id": user_id, "username": username}
            if _write_batch_txt_file(results, txt_path, user_info):
                db_record_file(user_id, txt_name, "txt", len(results), region)
                file_url = f"/download/{txt_name}"
            if _write_batch_json_file(results, json_path, user_info):
                db_record_file(user_id, json_name, "json", len(results), region)
                json_url = f"/download/{json_name}"

        active_jobs[user_id] = False
        cancelled = cancel_flags.get(user_id, False)
        log_bus.unsubscribe(user_id, q)
        yield f"data: {json.dumps({'type':'done','created':len(results),'cancelled':cancelled,'file_url':file_url,'json_url':json_url})}\n\n"

    return Response(stream_with_context(event_stream()), mimetype="text/event-stream")

@app.route("/generate/cancel", methods=["POST"])
@login_required
def generate_cancel():
    cancel_flags[session["user_id"]] = True
    return jsonify({"ok": True})

@app.route("/download/<filename>")
@login_required
def download_file(filename):
    safe = os.path.basename(filename)
    fpath = os.path.join(ACCOUNTS_DIR, safe)
    if not os.path.exists(fpath):
        abort(404)
    user = db_get_user(session["user_id"])
    is_admin_user = bool(user and user[3])
    if not is_admin_user:
        try:
            conn = _db_connect(); c = conn.cursor()
            c.execute("SELECT user_id FROM files WHERE filename = ?", (safe,))
            row = c.fetchone(); conn.close()
            if row and row[0] != session["user_id"]:
                abort(403)
        except Exception:
            abort(403)
    return send_file(fpath, as_attachment=True, download_name=safe)

@app.route("/myaccounts")
@login_required
def myaccounts():
    accounts = db_get_user_accounts(session["user_id"], 50)
    return _render(MYACCOUNTS_HTML, accounts=accounts)

@app.route("/downloads")
@login_required
def downloads():
    files = db_get_user_files(session["user_id"], 100)
    return _render(DOWNLOADS_HTML, files=files)

@app.route("/profile")
@login_required
def profile():
    user = db_get_user(session["user_id"])
    return _render(PROFILE_HTML, user=user)

@app.route("/admin")
@admin_required
def admin_panel():
    stats = db_get_global_stats()
    users = db_get_all_users()
    ips = db_get_all_site_ips()
    files = db_get_all_files(100)
    return _render(ADMIN_HTML, stats=stats, users=users, ips=ips, files=files)

@app.route("/admin/ban/<int:uid>")
@admin_required
def admin_ban(uid):
    db_ban_user(uid, "Banned by admin")
    flash(f"User {uid} banned.", "success")
    return redirect(url_for("admin_panel"))

@app.route("/admin/unban/<int:uid>")
@admin_required
def admin_unban(uid):
    db_unban_user(uid)
    flash(f"User {uid} unbanned.", "success")
    return redirect(url_for("admin_panel"))

@app.route("/admin/ip/unblock/<path:ip>")
@admin_required
def admin_ip_unblock(ip):
    ok = db_unblock_site_ip(ip, session["user_id"])
    if ok:
        flash(f"IP {ip} unblocked — user can register a new website account.", "success")
    else:
        flash(f"IP {ip} not found.", "warning")
    return redirect(url_for("admin_panel"))

@app.route("/admin/ip/block/<path:ip>")
@admin_required
def admin_ip_block(ip):
    ok = db_block_site_ip(ip)
    if ok:
        flash(f"IP {ip} blocked.", "success")
    else:
        flash(f"IP {ip} not found.", "warning")
    return redirect(url_for("admin_panel"))

@app.route("/admin/ip/allow", methods=["POST"])
@admin_required
def admin_ip_allow():
    ip = request.form.get("ip_address", "").strip()
    if not ip:
        flash("IP address required.", "warning")
        return redirect(url_for("admin_panel"))
    db_allow_site_ip(ip, session["user_id"])
    flash(f"IP {ip} allowed. User can register a new website account from this IP.", "success")
    return redirect(url_for("admin_panel"))

# ==================== INIT ====================
def ensure_admin():
    user = db_get_user_by_username(ADMIN_USERNAME)
    if not user:
        db_create_user(ADMIN_USERNAME, ADMIN_PASSWORD, is_admin=1, register_ip="admin")
        print(f"✅ Default admin created: {ADMIN_USERNAME} / {ADMIN_PASSWORD}")

# ==================== CLI MODE ====================
def run_cli():
    print("=" * 60)
    print(f"🥷 {BOT_NAME} v{BOT_VERSION} — CLI MODE")
    print("=" * 60)
    init_db()
    ensure_admin()
    while True:
        try:
            region = input("\n🌍 Region (e.g. BD, IND, SG) [BD]: ").strip().upper() or "BD"
            if region not in REGION_LIST:
                print(f"❌ Invalid region. Available: {', '.join(REGION_LIST)}")
                continue
            count_str = input(f"🔢 Number of accounts (1-{PER_USER_BATCH_LIMIT}) [1]: ").strip() or "1"
            count = int(count_str)
            if not (1 <= count <= MAX_ACCOUNTS):
                print(f"❌ Count must be 1–{MAX_ACCOUNTS}")
                continue
        except ValueError:
            print("❌ Invalid input.")
            continue
        except KeyboardInterrupt:
            print("\n👋 Goodbye!")
            break
        print(f"\n🚀 Generating {count} account(s) in {region}...\n")
        results = []
        for i in range(1, count + 1):
            print(f"[{i}/{count}] Generating...")
            acc = AccountGenerator.create_one(region=region, prefix=NAME_PREFIX,
                                               active_mode=True, user_id=0)
            if acc:
                results.append(acc)
                print(f"   ✅ UID={acc['uid']} | Name={acc['Account_name']} | Status={acc['status']}")
            else:
                print(f"   ❌ Failed")
        if results:
            ts = int(time.time())
            txt_path = os.path.join(ACCOUNTS_DIR, f"CLI_GUEST_{ts}.txt")
            json_path = os.path.join(ACCOUNTS_DIR, f"CLI_GUEST_{ts}.json")
            _write_batch_txt_file(results, txt_path, {"id": 0, "username": "CLI"})
            _write_batch_json_file(results, json_path, {"id": 0, "username": "CLI"})
            print(f"\n📁 Saved: {txt_path}")
            print(f"📁 Saved: {json_path}")
        else:
            print("\n❌ No accounts generated.")
        again = input("\nGenerate again? (y/N): ").strip().lower()
        if again != "y":
            print("👋 Goodbye!")
            break

# ==================== MAIN ====================
def main():
    parser = argparse.ArgumentParser(description="NARUTO GUEST GENERATOR")
    parser.add_argument("--cli", action="store_true", help="Run in CLI mode")
    parser.add_argument("--web", action="store_true", help="Run in Web mode (default)")
    parser.add_argument("--host", default=HOST, help="Web host")
    parser.add_argument("--port", type=int, default=PORT, help="Web port")
    args = parser.parse_args()

    init_db()
    ensure_admin()

    if args.cli:
        run_cli()
    else:
        print(f"🥷 {BOT_NAME} v{BOT_VERSION} — WEB MODE")
        print(f"🌐 Running on http://{args.host}:{args.port}")
        print(f"🔐 Admin: {ADMIN_USERNAME} / {ADMIN_PASSWORD}")
        print(f"🎯 Per-batch limit: {PER_USER_BATCH_LIMIT} accounts")
        app.run(host=args.host, port=args.port, debug=False, threaded=True)

if __name__ == "__main__":
    main()
