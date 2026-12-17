# -*- coding: utf-8 -*-
import os
import re
import sys
import json
import time
import hmac
import hashlib
import random
import string
import threading
import unicodedata
import urllib3
import requests
from concurrent.futures import ThreadPoolExecutor, wait, FIRST_COMPLETED
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad

urllib3.disable_warnings()

_x = lambda a: bytes([_b ^ 255 for _b in a]).decode("utf-8")
_xb = lambda a: bytes([_b ^ 255 for _b in a])
_k = lambda a: bytes([_b ^ 83 for _b in a]).decode("utf-8")

# ═══════════════════════════════════════════════════════════════
#  CONFIG (ENCODED PAYLOADS)
# ═══════════════════════════════════════════════════════════════
THREADS = 5
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUTPUT_FILE = os.path.join(BASE_DIR, _x([158, 156, 156, 144, 138, 145, 139, 209, 139, 135, 139]))

API_BASE = _x([151, 139, 139, 143, 140, 197, 208, 208, 206, 207, 207, 207, 201, 200, 209, 156, 144, 145, 145, 154, 156, 139, 209, 152, 158, 141, 154, 145, 158, 209, 156, 144, 146])
MAJOR_BASE = _x([151, 139, 139, 143, 140, 197, 208, 208, 147, 144, 152, 150, 145, 157, 143, 209, 143, 143, 146, 158, 150, 145, 154, 156, 144, 144, 145, 152, 151, 149, 209, 156, 144, 146])
API_HOST = _x([206, 207, 207, 207, 201, 200, 209, 156, 144, 145, 145, 154, 156, 139, 209, 152, 158, 141, 154, 145, 158, 209, 156, 144, 146])
MAJOR_HOST = _x([147, 144, 152, 150, 145, 157, 143, 209, 143, 143, 146, 158, 150, 145, 154, 156, 144, 144, 145, 152, 151, 149, 209, 156, 144, 146])

EP_REG = _x([208, 158, 143, 150, 208, 137, 205, 208, 144, 158, 138, 139, 151, 208, 152, 138, 154, 140, 139, 197, 141, 154, 152, 150, 140, 139, 154, 141])
EP_TOK = _x([208, 158, 143, 150, 208, 137, 205, 208, 144, 158, 138, 139, 151, 208, 152, 138, 154, 140, 139, 208, 139, 144, 148, 154, 145, 197, 152, 141, 158, 145, 139])
EP_MAJ = _x([208, 178, 158, 149, 144, 141, 173, 154, 152, 150, 140, 139, 154, 141])

API_HEX_KEY = _k([97, 54, 54, 103, 103, 107, 98, 106, 54, 106, 49, 103, 102, 106, 107, 107, 103, 102, 98, 103, 98, 99, 101, 100, 49, 97, 107, 98, 101, 97, 98, 107, 100, 103, 55, 99, 55, 102, 55, 100, 50, 53, 106, 55, 107, 53, 100, 54, 99, 99, 48, 98, 54, 102, 103, 100, 98, 102, 49, 100, 55, 98, 54, 96])
PASSWORD_PREFIX = _x([185, 176, 170, 180, 160, 189, 166, 160, 190, 173, 182, 166, 190, 177, 170, 160])
DEFAULT_PREFIX = _x([190, 173, 182, 166, 190, 177])
REL_VER = _x([176, 189, 202, 202])

AES_KEY = _xb([166, 152, 217, 139, 156, 218, 187, 186, 138, 151, 201, 218, 165, 156, 161, 199])
AES_IV = _xb([201, 144, 134, 165, 187, 141, 205, 205, 186, 204, 134, 156, 151, 149, 178, 218])

XOR_KEYSTREAM = _xb([
    207, 207, 207, 205, 207, 206, 200, 207,
    207, 207, 207, 207, 205, 207, 206, 200,
    207, 207, 207, 207, 207, 205, 207, 206,
    200, 207, 207, 207, 207, 207, 205, 207,
])

FIELD_22 = bytes.fromhex(
    "4747524501010100620200001052aa0d669c6a368f08338060d2ee0690053af84a41edcd3558556ec10f24f4"
    "6c93ac64ca41a16732c46a2cb071246a79b8929032f9e1b6f4ef331bd53cabf29b09b97349a46e9863c0314e"
    "1a0d80819fef8aabf03876b3d037db354a7ccb5c1bce96411fb3753f6f50e44c69c4ed617fa30efb8ffc0517"
    "ff2f636739be1f304d999cfd6fd48bf69454199794c3dc88f55a4bdbd66534d5a061359cdfd1fb680cd37918"
    "df9fdb3cf7d80067b0a3506c90063cf62b2ccec11e23913a2fd7c4ef091331967bb518a5ad1e551146b90821"
    "be800883abadde39d6c80a5d798611466c748f075481806c5842ce45e6bd4e3368ec08fe2ec41ceb880cd862"
    "49eb71693f79f0bccf9e590c3fae12519fe08c7a1905d0927690109e0df28574bb14847225db1a59230e6662"
    "ed7730e15ff9a6c815cb41b420edeada735a4b03e181037c37c2c850257311df2f07b0a56e759372cbd0268e"
    "3f13a292ee4373e38ab5096e0342a5e0d7fec6da2bbc265d74baadd2b24ee4f74862f82c21d6694bac53f8ce"
    "80312a30068a6276a641c19b11d0305c6fe2f531ac7de578b29f543697f5c73663e6f23aa15277b6122dcd4d"
    "4171e38f9ac0b173f39c58416a16c5c1f4a35acd065ce78f449cf538a249339e763272d458e4ed86c976591a"
    "9c066b3a37111e44091eb6b5a795249f3e5145db022a6055f2cc675936391312f688f89627845df222a91156"
    "555225be36f9714a0ba50246d0f003bda3c9c1292ab73b4f79635ddd023218eda93a302d79e023404c143965"
    "44a930b98ed54771aca7fec10d095587685b473e81a9619764fad9256529dcd6e911f4f4629612287d4ee3ec"
    "5389f6ec4ec020b0e2aac017232a9197be9e46239ce690fe5d4872b2e98e651510c971667f3aca8b59f3e9d5"
    "0e43"
)

COOKIE_POOL = [
    _k([55, 50, 39, 50, 55, 60, 62, 54, 110, 61, 62, 3, 101, 99, 98, 31, 45, 103, 23, 37, 21, 17, 29, 54, 62, 52, 26, 59, 22, 97, 55, 96, 10, 45, 39, 1, 101, 107, 12, 20, 27, 6, 50, 5, 107, 4, 59, 6, 55, 24, 31, 59, 57, 52, 100, 103, 0, 12, 10, 32, 1, 4, 35, 28, 16, 61, 10, 31, 107, 48, 29, 39, 41, 102, 107, 28, 63, 33, 12, 0, 22, 62, 98, 20, 0, 39, 39, 2, 26, 62, 35, 25, 28, 98, 57, 98, 102, 56, 97, 18, 20, 20, 10, 45, 49, 21, 23, 35, 99, 59, 53, 33, 56, 101, 35, 99, 23, 37, 12, 25, 9, 0, 20, 11, 25, 6, 20, 59, 59, 10, 12, 2, 32, 2, 45, 102, 27]),
]

DEVICES = ["SM-S918B", "SM-S908B", "SM-S928B", "OnePlus 11", "Xiaomi 13 Pro", "Pixel 7 Pro", "Nothing Phone 2"]
ANDROID_VERS = ["11", "12", "13", "14"]

REGION_MAP = {
    "1": "ME", "2": "IND", "3": "ID", "4": "VN", "5": "TH",
    "6": "BD", "7": "PK", "8": "TW", "9": "CIS", "10": "SAC",
}
REGION_LANG = {
    "BD": "bn", "IND": "hi", "PK": "ur", "SG": "en", "ID": "id", "ME": "ar",
    "CIS": "ru", "TH": "th", "EU": "en", "US": "en", "SAC": "es", "VN": "vi", "TW": "zh",
}

DIRTY_WORDS = {
    "admin", "moderator", "mod", "gm", "freefire", "ff", "garena", "bot", "test", "null", "none",
    "fuck", "sex", "porn", "xxx", "dick", "ass", "gay", "bitch", "kill", "hack", "cheat", "official",
}

C_CY = "\033[1;36m"
C_MG = "\033[1;35m"
C_GR = "\033[1;32m"
C_YL = "\033[1;33m"
C_RD = "\033[1;31m"
C_WT = "\033[1;37m"
C_RS = "\033[0m"

LOCK = threading.Lock()
TXT_LOCK = threading.Lock()
EXISTING_UIDS = set()
SUCCESS_COUNT = 0
FAILED_COUNT = 0
EXIT_FLAG = False
_TLS = threading.local()

_LOGO_HEX = (
    "202020e29691e29688e29688e29688e29688e29688e29597e29691e29688e29688e29688e29688e29688e29688"
    "e29597e29691e29688e29688e29597e29688e29688e29597e29691e29691e29691e29688e29688e29597e29691"
    "e29688e29688e29688e29688e29688e29597e29691e29688e29688e29688e29597e29691e29691e29688e29688"
    "e295970a202020e29688e29688e29594e29590e29590e29688e29688e29597e29688e29688e29594e29590e29590"
    "e29688e29688e29597e29688e29688e29591e2959ae29688e29688e29597e29691e29688e29688e29594e2959d"
    "e29688e29688e29594e29590e29590e29688e29688e29597e29688e29688e29688e29688e29597e29691e29688"
    "e29688e295910a202020e29688e29688e29688e29688e29688e29688e29688e29591e29688e29688e29688e29688"
    "e29688e29688e29594e2959de29688e29688e29591e29691e2959ae29688e29688e29688e29688e29594e2959d"
    "e29691e29688e29688e29688e29688e29688e29688e29688e29591e29688e29688e29594e29688e29688e29597"
    "e29688e29688e295910a202020e29688e29688e29594e29590e29590e29688e29688e29591e29688e29688e29594"
    "e29590e29590e29688e29688e29597e29688e29688e29591e29691e29691e2959ae29688e29688e29594e2959d"
    "e29691e29691e29688e29688e29594e29590e29590e29688e29688e29591e29688e29688e29591e2959ae29688"
    "e29688e29688e29688e295910a202020e29688e29688e29591e29691e29691e29688e29688e29591e29688e29688"
    "e29591e29691e29691e29688e29688e29591e29688e29688e29591e29691e29691e29691e29688e29688e29591"
    "e29691e29691e29691e29688e29688e29591e29691e29691e29688e29688e29591e29688e29688e29591e29691"
    "e2959ae29688e29688e29688e295910a202020e2959ae29590e2959de29691e29691e2959ae29590e2959de2959a"
    "e29590e2959de29691e29691e2959ae29590e2959de2959ae29590e2959de29691e29691e29691e2959ae29590"
    "e2959de29691e29691e29691e2959ae29590e2959de29691e29691e2959ae29590e2959de2959ae29590e2959d"
    "e29691e29691e2959ae29590e29590e2959d"
)


def show_logo():
    os.system("clear" if os.name == "posix" else "cls")
    print(f"\n{C_CY}{bytes.fromhex(_LOGO_HEX).decode('utf-8')}{C_RS}\n")


def preload_txt():
    if os.path.exists(OUTPUT_FILE):
        try:
            with open(OUTPUT_FILE, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if ":" in line:
                        EXISTING_UIDS.add(line.split(":", 1)[0].strip())
        except Exception:
            pass


def save_account(uid, password):
    us = str(uid).strip()
    with TXT_LOCK:
        if us in EXISTING_UIDS:
            return False
        with open(OUTPUT_FILE, "a", encoding="utf-8") as f:
            f.write(f"{us}:{password}\n")
            f.flush()
            os.fsync(f.fileno())
        EXISTING_UIDS.add(us)
        return True


def get_session():
    s = getattr(_TLS, "sess", None)
    if s is None:
        s = requests.Session()
        s.verify = False
        from requests.adapters import HTTPAdapter
        from urllib3.util.retry import Retry
        ad = HTTPAdapter(max_retries=Retry(total=0), pool_connections=10, pool_maxsize=20)
        s.mount("https://", ad)
        s.mount("http://", ad)
        _TLS.sess = s
    return s


def encode_varint(n):
    if n < 0:
        return b""
    out = bytearray()
    while True:
        b = n & 0x7F
        n >>= 7
        if n:
            b |= 0x80
        out.append(b)
        if not n:
            break
    return bytes(out)


def build_proto(fields):
    out = bytearray()
    for fn, v in fields.items():
        if isinstance(v, int):
            out.extend(encode_varint((fn << 3) | 0) + encode_varint(v))
        elif isinstance(v, (str, bytes)):
            ev = v.encode("utf-8") if isinstance(v, str) else v
            out.extend(encode_varint((fn << 3) | 2) + encode_varint(len(ev)) + ev)
    return bytes(out)


def encrypt_aes(raw_bytes):
    return AES.new(AES_KEY, AES.MODE_CBC, AES_IV).encrypt(pad(raw_bytes, AES.block_size))


def sign_payload(payload_str):
    return hmac.new(API_HEX_KEY.encode(), payload_str.encode(), hashlib.sha256).hexdigest()


def sanitize_name(name):
    name = unicodedata.normalize("NFKD", name or "Player").encode("ascii", "ignore").decode("ascii")
    cleaned = "".join(c for c in name if c.isalnum())
    for w in DIRTY_WORDS:
        if w in cleaned.lower():
            rep = "".join(random.choice("0123456789") for _ in range(len(w)))
            cleaned = re.sub(re.escape(w), rep, cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"(.)\1{2,}", r"\1\1", cleaned)
    if cleaned and not cleaned[0].isalpha():
        cleaned = random.choice(string.ascii_letters) + cleaned
    if len(cleaned) < 4:
        cleaned += "".join(random.choice(string.digits) for _ in range(4 - len(cleaned)))
    return cleaned[:12]


def make_name(prefix):
    base = sanitize_name(prefix)[:8]
    suffix = "".join(random.choices(string.ascii_uppercase + string.digits, k=3))
    return f"{base}_{suffix}"[:12]


def register_one(prefix, lang):
    session = get_session()
    password = f"{PASSWORD_PREFIX}{''.join(random.choice(string.ascii_letters + string.digits) for _ in range(8))}"
    ua = f"GarenaMSDK/4.0.44({random.choice(DEVICES)} ;Android {random.choice(ANDROID_VERS)};{lang};IND;app 2.127.1 2019118047;)"
    name = make_name(prefix)

    try:
        reg_obj = {
            _x([158, 143, 143, 160, 150, 155]): 100067,
            _x([156, 147, 150, 154, 145, 139, 160, 139, 134, 143, 154]): 2,
            _x([143, 158, 140, 140, 136, 144, 141, 155]): password,
            _x([140, 144, 138, 141, 156, 154]): 2,
        }
        reg_payload = json.dumps(reg_obj, separators=(",", ":"))
        rh = {
            "Connection": "Keep-Alive",
            "Accept": "application/json",
            "Accept-Encoding": "gzip",
            "Content-Type": "application/json; charset=utf-8",
            "Host": API_HOST,
            "User-Agent": ua,
            "Cookie": random.choice(COOKIE_POOL),
            "Authorization": f"Signature {sign_payload(reg_payload)}",
        }
        r1 = session.post(f"{API_BASE}{EP_REG}", headers=rh, data=reg_payload, timeout=15)
        if r1.status_code != 200:
            return None
        j1 = r1.json()
        if j1.get("code") != 0:
            return None
        uid = j1["data"]["uid"]

        hx = "0123456789abcdef"
        dev_id = (
            f"02-{''.join(random.choices(hx, k=8))}-{''.join(random.choices(hx, k=4))}-"
            f"{''.join(random.choices(hx, k=4))}-{''.join(random.choices(hx, k=4))}-{''.join(random.choices(hx, k=12))}"
        )
        tok_obj = {
            _x([156, 147, 150, 154, 145, 139, 160, 150, 155]): 100067,
            _x([156, 147, 150, 154, 145, 139, 160, 140, 154, 156, 141, 154, 139]): API_HEX_KEY,
            _x([156, 147, 150, 154, 145, 139, 160, 139, 134, 143, 154]): 2,
            _x([155, 154, 137, 150, 156, 154, 160, 150, 155]): dev_id,
            _x([143, 158, 140, 140, 136, 144, 141, 155]): password,
            _x([141, 154, 140, 143, 144, 145, 140, 154, 160, 139, 134, 143, 154]): _x([139, 144, 148, 154, 145]),
            _x([138, 150, 155]): uid,
        }
        tok_payload = json.dumps(tok_obj, separators=(",", ":"))
        th = dict(rh)
        th["Cookie"] = random.choice(COOKIE_POOL)
        th["Authorization"] = f"Signature {sign_payload(tok_payload)}"
        r2 = session.post(f"{API_BASE}{EP_TOK}", headers=th, data=tok_payload, timeout=15)
        if r2.status_code != 200:
            return None
        j2 = r2.json()
        if j2.get("code") != 0:
            return None
        access_token = j2["data"]["access_token"]
        open_id = j2["data"]["open_id"]

        ob = open_id.encode("utf-8")
        field_14 = bytes([ob[i] ^ XOR_KEYSTREAM[i % 32] for i in range(len(ob))])
        proto = build_proto({
            1: name,
            2: access_token,
            3: open_id,
            5: 102000007,
            6: 4,
            7: 1,
            13: 1,
            14: field_14,
            15: lang,
            16: 1,
            22: FIELD_22,
        })
        enc_major = encrypt_aes(proto)
        mh = {
            "Host": MAJOR_HOST,
            "User-Agent": ua,
            "Accept-Encoding": "deflate, gzip",
            "X-GA-SV": str(int(time.time())),
            "Authorization": f"Bearer {access_token}",
            "X-GA": "v1 1",
            "ReleaseVersion": REL_VER,
            "Content-Type": "application/octet-stream",
            "X-Unity-Version": "2018.4.12f1",
        }
        r3 = session.post(f"{MAJOR_BASE}{EP_MAJ}", headers=mh, data=enc_major, timeout=15)
        if r3.status_code != 200 or b"dirty" in (r3.content or b"").lower():
            return None

        return (str(uid), password, name)
    except Exception:
        return None


def worker(prefix, lang, target):
    global SUCCESS_COUNT, FAILED_COUNT, EXIT_FLAG
    streak = 0
    while not EXIT_FLAG:
        with LOCK:
            if SUCCESS_COUNT >= target:
                return
        res = register_one(prefix, lang)
        if res:
            streak = 0
            uid, pwd, name = res
            with LOCK:
                if SUCCESS_COUNT >= target:
                    return
                if save_account(uid, pwd):
                    SUCCESS_COUNT += 1
                    cur = SUCCESS_COUNT
                    print(f"  {C_GR}[✓ {cur}/{target}]{C_RS} {C_WT}{name}{C_RS} | {C_CY}{uid}:{pwd}{C_RS}", flush=True)
                if SUCCESS_COUNT >= target:
                    EXIT_FLAG = True
                    return
        else:
            streak += 1
            with LOCK:
                FAILED_COUNT += 1
            time.sleep(min(2.0, 0.1 * streak))


def main():
    global EXIT_FLAG
    preload_txt()
    show_logo()

    print(f"  {C_MG}Select Country / Region:{C_RS}")
    print(f"  {C_WT}[1] ME   [2] IND   [3] ID   [4] VN   [5] TH{C_RS}")
    print(f"  {C_WT}[6] BD   [7] PK    [8] TW   [9] CIS  [10] SAC{C_RS}\n")

    while True:
        ch = input(f"  {C_CY}➤ Country [1-10]: {C_RS}").strip()
        if ch in REGION_MAP:
            region = REGION_MAP[ch]
            break
        print(f"  {C_RD}Invalid option!{C_RS}")

    lang = REGION_LANG.get(region, "en")
    prefix = input(f"  {C_CY}➤ Name Prefix [{DEFAULT_PREFIX}]: {C_RS}").strip() or DEFAULT_PREFIX

    while True:
        try:
            target = int(input(f"  {C_CY}➤ How many accounts: {C_RS}").strip())
            if target > 0:
                break
        except ValueError:
            pass
        print(f"  {C_RD}Enter a valid number!{C_RS}")

    print(f"\n  {C_YL}Starting -> Region: {region} | Prefix: {prefix} | Target: {target} | Threads: {THREADS}{C_RS}\n")
    t0 = time.time()

    with ThreadPoolExecutor(max_workers=THREADS) as ex:
        futs = [ex.submit(worker, prefix, lang, target) for _ in range(THREADS)]
        try:
            while not EXIT_FLAG:
                with LOCK:
                    if SUCCESS_COUNT >= target:
                        EXIT_FLAG = True
                        break
                wait(futs, timeout=0.5, return_when=FIRST_COMPLETED)
                if all(f.done() for f in futs):
                    break
        except KeyboardInterrupt:
            EXIT_FLAG = True

    print(f"\n  {C_GR}Done: {SUCCESS_COUNT}/{target} | Failed: {FAILED_COUNT} | Time: {time.time()-t0:.2f}s{C_RS}")
    print(f"  {C_CY}Saved in: {OUTPUT_FILE}{C_RS}\n")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(0)