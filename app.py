# -*- coding: utf-8 -*-
"""
🥷 NARUTO GUEST GENERATOR — WEB EDITION
Flask web app for Railway / GitHub deployment
- Web UI for generating guest accounts
- Login/Logout system
- File download
- Admin panel
- SQLite database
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
import asyncio
from datetime import datetime, timezone
from typing import Dict, Optional, List, Any, Tuple
from functools import wraps

import requests
import httpx
from flask import (
    Flask, render_template_string, request, redirect, url_for,
    session, flash, send_file, jsonify, abort, make_response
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

SECRET_KEY = os.environ.get("SECRET_KEY", "naruto-uzumaki-super-secret-key-change-me")
ADMIN_USERNAME = os.environ.get("ADMIN_USERNAME", "admin")
ADMIN_PASSWORD = os.environ.get("ADMIN_PASSWORD", "naruto123")
PORT = int(os.environ.get("PORT", 8080))

NAME_PREFIX = "NARUTO_"
MAX_ACCOUNTS = 9999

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

# ==================== ACCOUNT GENERATOR ====================
class AccountGenerator:
    @classmethod
    def create_one(cls, region="BD", prefix=None, session=None,
                   custom_password=None, active_mode=True, user_id=None):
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
            except Exception:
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
        created_at TEXT
    )""")
    c.execute("""CREATE TABLE IF NOT EXISTS accounts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        user_id INTEGER,
        uid TEXT, password TEXT,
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
                  (user_id, action, detail, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        conn.commit(); conn.close()
    except Exception: pass

def db_create_user(username, password, is_admin=0):
    try:
        conn = _db_connect(); c = conn.cursor()
        pw_hash = generate_password_hash(password)
        c.execute("INSERT INTO users (username, password_hash, is_admin, created_at) VALUES (?,?,?,?)",
                  (username, pw_hash, is_admin, datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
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

def db_record_account(user_id: int, acc: Dict[str, Any]):
    try:
        conn = _db_connect(); c = conn.cursor()
        c.execute(
            "INSERT INTO accounts (user_id, uid, password, account_name, region, status, "
            "jwt_token, access_token, account_id, created_at) VALUES (?,?,?,?,?,?,?,?,?,?)",
            (user_id, acc.get("uid"), acc.get("password"),
             acc.get("Account_name"), acc.get("region"),
             acc.get("status"), acc.get("jwt_token"),
             acc.get("access_token"), acc.get("account_id"),
             acc.get("created")))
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
        c.execute("SELECT id, username, total_generated, banned, created_at FROM users ORDER BY id DESC")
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
        c.execute("SELECT id, username, total_generated FROM users ORDER BY total_generated DESC LIMIT 10")
        top_users = c.fetchall(); conn.close()
        return {"total_users": total_users, "banned_users": banned_users,
                "total_accounts": total_accounts, "active_accounts": active,
                "by_region": by_region, "top_users": top_users}
    except Exception:
        return {"total_users": 0, "banned_users": 0, "total_accounts": 0,
                "active_accounts": 0, "by_region": [], "top_users": []}

# ==================== FILE WRITER ====================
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
        return True
    except Exception:
        return False

# ==================== FLASK APP ====================
app = Flask(__name__)
app.secret_key = SECRET_KEY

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

# ==================== HTML TEMPLATES ====================
BASE_HTML = """
<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>NARUTO GUEST GENERATOR</title>
<link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
<style>
    body { background: #0d0d0d; color: #e0e0e0; font-family: 'Segoe UI', sans-serif; }
    .navbar { background: linear-gradient(135deg, #1a1a2e, #16213e); border-bottom: 1px solid #ff6b35; }
    .navbar-brand { color: #ff6b35 !important; font-weight: bold; }
    .card { background: #1a1a2e; border: 1px solid #2a2a4a; border-radius: 12px; }
    .btn-primary { background: #ff6b35; border-color: #ff6b35; color: #fff; }
    .btn-primary:hover { background: #e55a2b; }
    .form-control { background: #0d0d0d; border: 1px solid #2a2a4a; color: #e0e0e0; }
    .form-control:focus { background: #0d0d0d; border-color: #ff6b35; color: #e0e0e0; box-shadow: 0 0 0 0.2rem rgba(255,107,53,0.25); }
    .form-select { background: #0d0d0d; border: 1px solid #2a2a4a; color: #e0e0e0; }
    .form-select:focus { background: #0d0d0d; border-color: #ff6b35; color: #e0e0e0; }
    .alert-danger { background: #3a1a1a; border-color: #ff4444; color: #ff8888; }
    .alert-success { background: #1a3a1a; border-color: #44ff44; color: #88ff88; }
    .alert-warning { background: #3a3a1a; border-color: #ffaa44; color: #ffcc88; }
    .table { color: #e0e0e0; }
    .table thead th { border-color: #2a2a4a; color: #ff6b35; }
    .table td { border-color: #2a2a4a; }
    .badge-active { background: #1a5a1a; color: #88ff88; }
    .badge-banned { background: #5a1a1a; color: #ff8888; }
    a { color: #ff6b35; }
    .footer { text-align: center; padding: 20px; color: #555; font-size: 0.85rem; border-top: 1px solid #2a2a4a; margin-top: 40px; }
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
                <li class="nav-item"><a class="nav-link" href="/dashboard">🏠 Dashboard</a></li>
                <li class="nav-item"><a class="nav-link" href="/generate">🚀 Generate</a></li>
                <li class="nav-item"><a class="nav-link" href="/myaccounts">📁 My Accounts</a></li>
                {% if session.get('is_admin') %}
                <li class="nav-item"><a class="nav-link" href="/admin">🛡️ Admin Panel</a></li>
                {% endif %}
                <li class="nav-item"><a class="nav-link" href="/profile">👤 Profile</a></li>
                <li class="nav-item"><a class="nav-link" href="/logout">🚪 Logout</a></li>
                {% else %}
                <li class="nav-item"><a class="nav-link" href="/login">🔑 Login</a></li>
                <li class="nav-item"><a class="nav-link" href="/register">📝 Register</a></li>
                {% endif %}
            </ul>
        </div>
    </div>
</nav>
<div class="container mt-4">
    {% with messages = get_flashed_messages(with_categories=true) %}
        {% for category, message in messages %}
            <div class="alert alert-{{ category }} alert-dismissible fade show">{{ message }}
                <button type="button" class="btn-close" data-bs-dismiss="alert"></button>
            </div>
        {% endfor %}
    {% endwith %}
    {% block content %}{% endblock %}
</div>
<div class="footer">
    🥷 NARUTO GUEST GENERATOR &copy; {{ year }} — Developed by NARUTO UZUMAKI
</div>
<script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
</body>
</html>
"""

LOGIN_HTML = BASE_HTML.replace("{% block content %}{% endblock %}", """
<div class="row justify-content-center">
    <div class="col-md-5">
        <div class="card p-4">
            <h3 class="text-center mb-3">🔑 Login</h3>
            <form method="POST">
                <div class="mb-3">
                    <label class="form-label">Username</label>
                    <input type="text" name="username" class="form-control" required autofocus>
                </div>
                <div class="mb-3">
                    <label class="form-label">Password</label>
                    <input type="password" name="password" class="form-control" required>
                </div>
                <button type="submit" class="btn btn-primary w-100">Login</button>
            </form>
            <p class="text-center mt-3 mb-0">No account? <a href="/register">Register here</a></p>
        </div>
    </div>
</div>
""")

REGISTER_HTML = BASE_HTML.replace("{% block content %}{% endblock %}", """
<div class="row justify-content-center">
    <div class="col-md-5">
        <div class="card p-4">
            <h3 class="text-center mb-3">📝 Register</h3>
            <form method="POST">
                <div class="mb-3">
                    <label class="form-label">Username</label>
                    <input type="text" name="username" class="form-control" required>
                </div>
                <div class="mb-3">
                    <label class="form-label">Password</label>
                    <input type="password" name="password" class="form-control" required>
                </div>
                <button type="submit" class="btn btn-primary w-100">Register</button>
            </form>
            <p class="text-center mt-3 mb-0">Already have an account? <a href="/login">Login here</a></p>
        </div>
    </div>
</div>
""")

DASHBOARD_HTML = BASE_HTML.replace("{% block content %}{% endblock %}", """
<div class="row">
    <div class="col-12">
        <div class="card p-4 mb-4">
            <h2>🏠 Dashboard</h2>
            <p>Welcome back, <strong>{{ user[1] }}</strong>! 🎉</p>
            <div class="row mt-3">
                <div class="col-md-4">
                    <div class="card p-3 text-center">
                        <h5>🎯 Total Generated</h5>
                        <h2>{{ user[5] }}</h2>
                    </div>
                </div>
                <div class="col-md-4">
                    <div class="card p-3 text-center">
                        <h5>📅 Joined</h5>
                        <p>{{ user[6] }}</p>
                    </div>
                </div>
                <div class="col-md-4">
                    <div class="card p-3 text-center">
                        <h5>📊 Status</h5>
                        <span class="badge {{ 'badge-banned' if user[4] else 'badge-active' }} p-2">
                            {{ 'Banned' if user[4] else 'Active' }}
                        </span>
                    </div>
                </div>
            </div>
            <div class="mt-4">
                <a href="/generate" class="btn btn-primary btn-lg">🚀 Generate Accounts</a>
                <a href="/myaccounts" class="btn btn-outline-light btn-lg">📁 My Accounts</a>
            </div>
        </div>
    </div>
</div>
""")

GENERATE_HTML = BASE_HTML.replace("{% block content %}{% endblock %}", """
<div class="card p-4">
    <h2>🚀 Generate Guest Accounts</h2>
    <form id="genForm">
        <div class="mb-3">
            <label class="form-label">Number of Accounts (1–9999)</label>
            <input type="number" name="count" id="count" class="form-control" min="1" max="9999" value="1" required>
        </div>
        <div class="mb-3">
            <label class="form-label">Region</label>
            <select name="region" id="region" class="form-select">
                {% for r in regions %}
                <option value="{{ r }}">{{ r }}</option>
                {% endfor %}
            </select>
        </div>
        <button type="submit" class="btn btn-primary" id="genBtn">🚀 Start Generation</button>
        <button type="button" class="btn btn-danger" id="cancelBtn" style="display:none;">❌ Cancel Process</button>
    </form>
    <div id="progress" class="mt-3" style="display:none;">
        <div class="progress mb-2">
            <div id="progressBar" class="progress-bar progress-bar-striped progress-bar-animated" style="width:0%"></div>
        </div>
        <p id="progressText" class="mb-1"></p>
    </div>
    <div id="result" class="mt-3"></div>
</div>
<script>
document.getElementById('genForm').addEventListener('submit', function(e) {
    e.preventDefault();
    const count = document.getElementById('count').value;
    const region = document.getElementById('region').value;
    const genBtn = document.getElementById('genBtn');
    const cancelBtn = document.getElementById('cancelBtn');
    const progress = document.getElementById('progress');
    const progressBar = document.getElementById('progressBar');
    const progressText = document.getElementById('progressText');
    const result = document.getElementById('result');

    genBtn.disabled = true;
    cancelBtn.style.display = 'inline-block';
    progress.style.display = 'block';
    progressBar.style.width = '0%';
    progressText.textContent = 'Starting generation...';
    result.innerHTML = '';

    const startTime = Date.now();
    const eventSource = new EventSource(`/generate/stream?count=${count}&region=${region}`);

    eventSource.onmessage = function(event) {
        const data = JSON.parse(event.data);
        if (data.type === 'progress') {
            const pct = Math.min(100, Math.round((data.done / count) * 100));
            progressBar.style.width = pct + '%';
            progressText.textContent = `Progress: ${data.done} / ${count}`;
        } else if (data.type === 'done') {
            eventSource.close();
            genBtn.disabled = false;
            cancelBtn.style.display = 'none';
            progressBar.style.width = '100%';
            progressText.textContent = data.cancelled ? 'Process cancelled.' : 'Generation complete!';
            if (data.file_url) {
                result.innerHTML = `<div class="alert alert-success">
                    ✅ Generated <strong>${data.created}</strong> accounts!
                    <a href="${data.file_url}" class="btn btn-primary btn-sm ms-2">📥 Download File</a>
                </div>`;
            } else {
                result.innerHTML = '<div class="alert alert-warning">No accounts generated.</div>';
            }
        } else if (data.type === 'error') {
            eventSource.close();
            genBtn.disabled = false;
            cancelBtn.style.display = 'none';
            result.innerHTML = `<div class="alert alert-danger">❌ ${data.message}</div>`;
        }
    };

    eventSource.onerror = function() {
        eventSource.close();
        genBtn.disabled = false;
        cancelBtn.style.display = 'none';
    };

    cancelBtn.onclick = function() {
        fetch('/generate/cancel', { method: 'POST' });
        cancelBtn.disabled = true;
    };
});
</script>
""")

MYACCOUNTS_HTML = BASE_HTML.replace("{% block content %}{% endblock %}", """
<div class="card p-4">
    <h2>📁 My Accounts</h2>
    {% if accounts %}
    <div class="table-responsive">
        <table class="table table-dark table-striped">
            <thead>
                <tr><th>UID</th><th>Name</th><th>Region</th><th>Status</th><th>Created</th></tr>
            </thead>
            <tbody>
                {% for a in accounts %}
                <tr>
                    <td><code>{{ a[0] }}</code></td>
                    <td>{{ a[2] }}</td>
                    <td>{{ a[3] }}</td>
                    <td><span class="badge badge-active">{{ a[4] }}</span></td>
                    <td>{{ a[5] }}</td>
                </tr>
                {% endfor %}
            </tbody>
        </table>
    </div>
    {% else %}
    <p class="text-muted">No accounts generated yet. <a href="/generate">Generate some!</a></p>
    {% endif %}
</div>
""")

PROFILE_HTML = BASE_HTML.replace("{% block content %}{% endblock %}", """
<div class="card p-4">
    <h2>👤 My Profile</h2>
    <table class="table table-dark">
        <tr><td>Username</td><td><strong>{{ user[1] }}</strong></td></tr>
        <tr><td>Role</td><td>{{ '🛡️ Admin' if user[3] else '👤 User' }}</td></tr>
        <tr><td>Status</td><td>{{ '❌ Banned' if user[4] else '✅ Active' }}</td></tr>
        <tr><td>Total Generated</td><td>{{ user[5] }}</td></tr>
        <tr><td>Joined</td><td>{{ user[6] }}</td></tr>
    </table>
</div>
""")

ADMIN_HTML = BASE_HTML.replace("{% block content %}{% endblock %}", """
<div class="card p-4">
    <h2>🛡️ Admin Panel</h2>
    <div class="row mt-3">
        <div class="col-md-3"><div class="card p-3 text-center"><h5>👥 Users</h5><h3>{{ stats.total_users }}</h3></div></div>
        <div class="col-md-3"><div class="card p-3 text-center"><h5>🚫 Banned</h5><h3>{{ stats.banned_users }}</h3></div></div>
        <div class="col-md-3"><div class="card p-3 text-center"><h5>🎯 Accounts</h5><h3>{{ stats.total_accounts }}</h3></div></div>
        <div class="col-md-3"><div class="card p-3 text-center"><h5>✅ Active</h5><h3>{{ stats.active_accounts }}</h3></div></div>
    </div>
    <hr>
    <h4>👥 Users</h4>
    <div class="table-responsive">
        <table class="table table-dark table-striped">
            <thead><tr><th>ID</th><th>Username</th><th>Generated</th><th>Banned</th><th>Action</th></tr></thead>
            <tbody>
                {% for u in users %}
                <tr>
                    <td>{{ u[0] }}</td>
                    <td>{{ u[1] }}</td>
                    <td>{{ u[2] }}</td>
                    <td>{{ '❌' if u[3] else '✅' }}</td>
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
""")

# ==================== ROUTES ====================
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
            flash(f"Welcome back, {username}!", "success")
            return redirect(url_for("dashboard"))
        flash("Invalid username or password.", "danger")
    return render_template_string(LOGIN_HTML, year=datetime.now().year)

@app.route("/register", methods=["GET", "POST"])
def register():
    if request.method == "POST":
        username = request.form.get("username", "").strip()
        password = request.form.get("password", "")
        if len(username) < 3 or len(password) < 4:
            flash("Username must be 3+ chars and password 4+ chars.", "danger")
            return redirect(url_for("register"))
        if db_create_user(username, password):
            flash("Account created! Please login.", "success")
            return redirect(url_for("login"))
        flash("Username already taken.", "danger")
    return render_template_string(REGISTER_HTML, year=datetime.now().year)

@app.route("/logout")
def logout():
    session.clear()
    flash("Logged out successfully.", "success")
    return redirect(url_for("login"))

@app.route("/dashboard")
@login_required
def dashboard():
    user = db_get_user(session["user_id"])
    return render_template_string(DASHBOARD_HTML, user=user, year=datetime.now().year)

@app.route("/generate")
@login_required
def generate_page():
    return render_template_string(GENERATE_HTML, regions=REGION_LIST, year=datetime.now().year)

@app.route("/generate/stream")
@login_required
def generate_stream():
    from flask import Response, stream_with_context
    user_id = session["user_id"]
    count = min(int(request.args.get("count", 1)), MAX_ACCOUNTS)
    region = request.args.get("region", "BD").upper()
    if region not in REGION_LIST:
        region = "BD"

    def event_stream():
        cancel_flags[user_id] = False
        active_jobs[user_id] = True
        results = []
        yield f"data: {json.dumps({'type':'progress','done':0,'total':count})}\n\n"
        for i in range(1, count + 1):
            if cancel_flags.get(user_id):
                break
            acc = None
            attempt = 0
            while acc is None:
                if cancel_flags.get(user_id):
                    break
                attempt += 1
                try:
                    acc = AccountGenerator.create_one(region=region, prefix=NAME_PREFIX,
                                                       active_mode=True, user_id=user_id)
                except Exception:
                    acc = None
                if acc is None and not cancel_flags.get(user_id):
                    time.sleep(1.0)
            if acc is None:
                continue
            results.append(acc)
            db_record_account(user_id, acc)
            db_log(user_id, "generate", f"uid={acc['uid']} region={region}")
            yield f"data: {json.dumps({'type':'progress','done':len(results),'total':count})}\n\n"

        # Write file
        file_url = None
        if results:
            ts = int(time.time())
            fname = f"NARUTO_GUEST_{user_id}_{ts}.txt"
            fpath = os.path.join(ACCOUNTS_DIR, fname)
            _write_batch_txt_file(results, fpath, {"id": user_id, "username": session.get("username", "N/A")})
            file_url = f"/download/{fname}"

        active_jobs[user_id] = False
        cancelled = cancel_flags.get(user_id, False)
        yield f"data: {json.dumps({'type':'done','created':len(results),'cancelled':cancelled,'file_url':file_url})}\n\n"

    return Response(stream_with_context(event_stream()), mimetype="text/event-stream")

@app.route("/generate/cancel", methods=["POST"])
@login_required
def generate_cancel():
    cancel_flags[session["user_id"]] = True
    return jsonify({"ok": True})

@app.route("/download/<filename>")
@login_required
def download_file(filename):
    # Security: only allow files in ACCOUNTS_DIR
    safe = os.path.basename(filename)
    fpath = os.path.join(ACCOUNTS_DIR, safe)
    if not os.path.exists(fpath):
        abort(404)
    return send_file(fpath, as_attachment=True, download_name=safe)

@app.route("/myaccounts")
@login_required
def myaccounts():
    accounts = db_get_user_accounts(session["user_id"], 50)
    return render_template_string(MYACCOUNTS_HTML, accounts=accounts, year=datetime.now().year)

@app.route("/profile")
@login_required
def profile():
    user = db_get_user(session["user_id"])
    return render_template_string(PROFILE_HTML, user=user, year=datetime.now().year)

@app.route("/admin")
@admin_required
def admin_panel():
    stats = db_get_global_stats()
    users = db_get_all_users()
    return render_template_string(ADMIN_HTML, stats=stats, users=users, year=datetime.now().year)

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

# ==================== INIT ====================
def ensure_admin():
    """Create default admin if not exists."""
    user = db_get_user_by_username(ADMIN_USERNAME)
    if not user:
        db_create_user(ADMIN_USERNAME, ADMIN_PASSWORD, is_admin=1)
        print(f"✅ Default admin created: {ADMIN_USERNAME} / {ADMIN_PASSWORD}")

if __name__ == "__main__":
    init_db()
    ensure_admin()
    print(f"🥷 NARUTO GUEST GENERATOR (Web) running on port {PORT}")
    app.run(host="0.0.0.0", port=PORT, debug=False, threaded=True)
