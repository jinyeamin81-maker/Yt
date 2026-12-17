# ═══════════════════════════════════════════════════════════════
#  ARIYAN SUITE — ALL-IN-ONE (BD & IND)
#  Create + Verify + Bio + Homer/Claim/HeadPic + Emote + Friend + Guild
#  Output : accounts.txt (uid:password) + accounts.json (JSON)
# ═══════════════════════════════════════════════════════════════

import hmac, hashlib, requests, string, random, json, os, sys, base64, re, uuid, time
import asyncio, threading, subprocess, importlib.util
from datetime import datetime, timezone, timedelta
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad
from concurrent.futures import ThreadPoolExecutor, as_completed
import urllib3
urllib3.disable_warnings()

for _imp, _pkg in [("aiohttp", "aiohttp"), ("google_play_scraper", "google-play-scraper")]:
    if importlib.util.find_spec(_imp) is None:
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "--quiet", _pkg])
        except Exception:
            pass

import aiohttp
try:
    from google_play_scraper import app as play_scraper
except Exception:
    play_scraper = None

# ═══════════════════════════════════════════════════════════════
#  🎨 UI (main.py Design)
# ═══════════════════════════════════════════════════════════════
class C:
    R="\033[0m"; B="\033[1m"; DIM="\033[2m"
    RED="\033[91m"; GRN="\033[92m"; YLW="\033[93m"
    BLU="\033[94m"; MAG="\033[95m"; CYN="\033[96m"; WHT="\033[97m"
    GOLD="\033[38;5;220m"; PINK="\033[38;5;201m"; AQUA="\033[38;5;51m"
    LIME="\033[38;5;82m"; ORANGE="\033[38;5;208m"; PURPLE="\033[38;5;135m"

def clear():
    os.system('clear' if os.name=='posix' else 'cls')

def banner():
    print(f"""{C.PINK}{C.B}
  ╔═══════════════════════════════════════════════════════════╗
  ║   ░█████╗░██████╗░██╗██╗░░░██╗░█████╗░███╗░░██╗          ║
  ║   ██╔══██╗██╔══██╗██║╚██╗░██╔╝██╔══██╗████╗░██║          ║
  ║   ███████║██████╔╝██║░╚████╔╝░███████║██╔██╗██║          ║
  ║   ██╔══██║██╔══██╗██║░░╚██╔╝░░██╔══██║██║╚████║          ║
  ║   ██║░░██║██║░░██║██║░░░██║░░░██║░░██║██║░╚███║          ║
  ║   ╚═╝░░╚═╝╚═╝░░╚═╝╚═╝░░░╚═╝░░░╚═╝░░╚═╝╚═╝░░╚══╝          ║
  ╠═══════════════════════════════════════════════════════════╣
  ║  {C.AQUA}🇧🇩 BD & 🇮🇳 IND{C.PINK}  │  {C.LIME}ALL-IN-ONE FAST JWT SUITE{C.PINK}           ║
  ╚═══════════════════════════════════════════════════════════╝{C.R}
""")

def box(title, lines, color=C.AQUA, width=64):
    print(f"{color}╔{'═'*(width-2)}╗{C.R}")
    print(f"{color}║{C.R} {C.B}{C.WHT}{title:<{width-4}}{C.R} {color}║{C.R}")
    print(f"{color}╠{'═'*(width-2)}╣{C.R}")
    for ln in lines:
        clean = re.sub(r'\033\[[0-9;]*m', '', ln)
        pd = max(0, width - 4 - len(clean))
        print(f"{color}║{C.R} {ln}{' '*pd} {color}║{C.R}")
    print(f"{color}╚{'═'*(width-2)}╝{C.R}")

def ok(m):   print(f"  {C.LIME}✔{C.R} {m}", flush=True)
def err(m):  print(f"  {C.RED}✘{C.R} {m}", flush=True)
def warn(m): print(f"  {C.YLW}⚠{C.R} {m}", flush=True)
def info(m): print(f"  {C.CYN}ℹ{C.R} {m}", flush=True)
def ask(p, d=""):
    try:
        v = input(f"  {C.GRN}╰─▶{C.R} {p}").strip()
        return v if v else d
    except EOFError:
        return d

def ask_yn(question):
    while True:
        ans = ask(f"{C.WHT}{question}{C.R} (y/n) : ").lower()
        if ans in ("y", "yes"): return True
        if ans in ("n", "no"):  return False
        warn("Please enter Y or N!")

def progress_bar(current, total, prefix="", width=30):
    pct = current / total if total else 0
    filled = int(width * pct)
    bar = "█" * filled + "░" * (width - filled)
    color = C.LIME if pct == 1 else C.AQUA
    print(f"\r  {prefix} {color}{bar}{C.R} {C.WHT}{current}/{total}{C.R}", end="", flush=True)

def typing(msg, delay=0.015, color=C.AQUA):
    for ch in msg:
        print(f"{color}{ch}{C.R}", end="", flush=True)
        time.sleep(delay)
    print()

# ═══════════════════════════════════════════════════════════════
#  REGION CONFIG & NAME BUILDER
# ═══════════════════════════════════════════════════════════════
REGION_LANG_MAP = {"BD": "bn", "IND": "hi"}
REGION_ALIASES  = {"BD": ["BD"], "IND": ["IND", "IN"]}

_SUP = {'0':'\u2070','1':'\u00B9','2':'\u00B2','3':'\u00B3',
        '4':'\u2074','5':'\u2075','6':'\u2076','7':'\u2077',
        '8':'\u2078','9':'\u2079'}
_ARIYAN_STYLIZED = "Aʀɪʏᴀɴ"
PASSWORD_PREFIX  = "FOUK_BY_ARIYAN_"

def _make_ariyan_name():
    d = ''.join(random.choice(string.digits) for _ in range(6))
    return _ARIYAN_STYLIZED + ''.join(_SUP[c] for c in d)

def generate_password():
    s = ''.join(random.choice(string.ascii_letters + string.digits) for _ in range(8))
    return f"{PASSWORD_PREFIX}{s}"

# ═══════════════════════════════════════════════════════════════
#  CRYPTO + PROTO (Nested Dict & List Supported)
# ═══════════════════════════════════════════════════════════════
AES_KEY = bytes([89,103,38,116,99,37,68,69,117,104,54,37,90,99,94,56])
AES_IV  = bytes([54,111,121,90,68,114,50,50,69,51,121,99,104,106,77,37])

def gen_signature(payload):
    return hmac.new(
        b"2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3",
        payload.encode(), hashlib.sha256
    ).hexdigest()

def encrypt_bytes(raw_bytes):
    return AES.new(AES_KEY, AES.MODE_CBC, AES_IV).encrypt(pad(raw_bytes, AES.block_size))

def encrypt_payload(plain_hex):
    return encrypt_bytes(bytes.fromhex(plain_hex)).hex()

def encode_varint(n):
    if n < 0: return b''
    out = bytearray()
    while True:
        b = n & 0x7F; n >>= 7
        if n: b |= 0x80
        out.append(b)
        if not n: break
    return bytes(out)

def create_field(fn, v):
    fn = int(fn)
    if isinstance(v, bool):
        return encode_varint((fn << 3) | 0) + encode_varint(1 if v else 0)
    if isinstance(v, int):
        return encode_varint((fn << 3) | 0) + encode_varint(v)
    if isinstance(v, (str, bytes, bytearray)):
        ev = v.encode() if isinstance(v, str) else bytes(v)
        return encode_varint((fn << 3) | 2) + encode_varint(len(ev)) + ev
    if isinstance(v, dict):
        nested = build_proto(v)
        return encode_varint((fn << 3) | 2) + encode_varint(len(nested)) + nested
    if isinstance(v, list):
        out = bytearray()
        for item in v:
            if isinstance(item, dict):
                nested = build_proto(item)
                out.extend(encode_varint((fn << 3) | 2) + encode_varint(len(nested)) + nested)
        return bytes(out)
    return b''

def build_proto(d):
    return b''.join(create_field(k, v) for k, v in d.items())

def dec_varint(data, off):
    r = 0; s = 0
    while off < len(data):
        b = data[off]; r |= (b & 0x7F) << s; off += 1
        if not (b & 0x80): return r, off
        s += 7
    return None, off

def extract_raw_fields(data):
    r = {}; off = 0; n = len(data)
    while off < n:
        h, off = dec_varint(data, off)
        if h is None: break
        fn, wt = h >> 3, h & 7
        if wt == 0:
            v, off = dec_varint(data, off)
            if v is not None: r[fn] = v
        elif wt == 2:
            ln, off = dec_varint(data, off)
            if ln is None or off + ln > n: break
            r[fn] = bytes(data[off:off+ln]); off += ln
        elif wt == 1: off += 8
        elif wt == 5: off += 4
        else: break
    return r

def dec_proto(data):
    out = {}; off = 0
    while off < len(data):
        h, off = dec_varint(data, off)
        if h is None: break
        fn, wt = h >> 3, h & 7
        if wt == 0:
            v, off = dec_varint(data, off)
            if v is not None: out[fn] = v
        elif wt == 2:
            ln, off = dec_varint(data, off)
            if ln is None or off + ln > len(data): break
            val = data[off:off+ln]; off += ln
            try:
                s = val.decode("utf-8"); out[fn] = s if s else val.hex()
            except UnicodeDecodeError:
                n = dec_proto(val); out[fn] = n if n else val.hex()
        elif wt == 1: off += 8
        elif wt == 5: off += 4
        else: break
    return out

def extract_major_login(ml_resp):
    if not ml_resp or len(ml_resp) <= 32:
        return None
    cands = [ml_resp[64:], ml_resp] if (len(ml_resp) > 64 and ml_resp[0] != 0x0a) else [ml_resp, ml_resp[64:]]
    for cand in cands:
        if not cand: continue
        rf = extract_raw_fields(cand)
        jb = rf.get(8)
        if isinstance(jb, bytes) and len(jb) > 50:
            ub = rf.get(10)
            return {
                "account_id": rf.get(1) if isinstance(rf.get(1), int) else None,
                "jwt": jb.decode("utf-8", "ignore"),
                "url": ub.decode("utf-8", "ignore") if isinstance(ub, bytes) else None,
                "key": rf.get(22),
                "iv": rf.get(23),
            }
    return None

_XOR_KEYSTREAM = bytes([
    0x30,0x30,0x30,0x32,0x30,0x31,0x37,0x30,0x30,0x30,0x30,0x30,0x32,0x30,0x31,0x37,
    0x30,0x30,0x30,0x30,0x30,0x32,0x30,0x31,0x37,0x30,0x30,0x30,0x30,0x30,0x32,0x30,
])
def build_field_14(open_id):
    ob = open_id.encode('utf-8')
    return bytes([ob[i] ^ _XOR_KEYSTREAM[i % 32] for i in range(len(ob))])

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

def make_session():
    s = requests.Session(); s.verify = False
    from requests.adapters import HTTPAdapter
    from urllib3.util.retry import Retry
    r = Retry(total=0, connect=0, read=0, redirect=0, status=0,
              backoff_factor=0.0, status_forcelist=[], allowed_methods=None)
    ad = HTTPAdapter(max_retries=r, pool_connections=20, pool_maxsize=40)
    s.mount('https://', ad); s.mount('http://', ad)
    return s

# ═══════════════════════════════════════════════════════════════
#  ENDPOINTS + GAME VERSION CHECK + ACTION CONSTANTS
# ═══════════════════════════════════════════════════════════════
FALLBACK_APP_VERSION     = "1.134.14"
FALLBACK_RELEASE_VERSION = "OB55"
FALLBACK_API_BASE        = "https://100067.connect.garena.com"
FALLBACK_MAJOR_BASE      = "https://loginbp.ppmainecoonghj.com"
API_HEX_KEY              = "2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3"
CLAN_JOIN_API            = "https://ariyan-join-a9x.vercel.app/join"

SKILL_HOMOR         = 5506
CLAIM_AVATAR_DATA   = bytes.fromhex("27 D2 78 C5 57 91 4A 29 99 12 90 FC 2D C8 F6 D2")
CHOOSE_HEADPIC_DATA = bytes.fromhex("9B B7 A3 17 CD 23 52 54 FE D7 1E C2 EB A1 E7 18")
EMOTE_DATA          = bytes.fromhex("CA F6 83 22 2A 25 C7 BE FE B5 1F 59 54 4D B3 13")

REG_HEADERS = {
    "Connection":"Keep-Alive","Accept":"application/json","Accept-Encoding":"gzip",
    "Content-Type":"application/json; charset=utf-8","Host":"100067.connect.garena.com",
}
COOKIE = ("datadome=y23Z3X17pgkMHEt5zY8dqxC6BIf7WJMgC0RXNbqifHT7t9zajKe_hegFb1Ie9_7Jix"
          "Xpz7FRGVodOn~mWPk_NrqIIhUOXDYqKOahzoRQcyEy77GWEMcdA9_MqPJeM5qv")
MAJOR_HEADERS = {
    "User-Agent":"UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
    "Accept-Encoding":"deflate, gzip","X-GA-SV":"1789535859","Authorization":"Bearer",
    "X-GA":"v1 1","ReleaseVersion":FALLBACK_RELEASE_VERSION,
    "Content-Type":"application/octet-stream",
    "X-Unity-Version":"2018.4.12f1",
}

def check_version(region="BD"):
    region_up = str(region or "BD").upper()
    appv = FALLBACK_APP_VERSION
    if play_scraper:
        try:
            av = play_scraper('com.dts.freefireth').get('version')
            if av:
                appv = av
        except Exception:
            pass

    aliases = REGION_ALIASES.get(region_up, [region_up])
    for reg_code in aliases:
        lang = REGION_LANG_MAP.get(reg_code, "en")
        urls = [
            f"https://version.ggwhitehawk.com/live/ver.php?version={appv}&lang={lang}"
            f"&device=android&channel=android&appstore=googleplay&region={reg_code}"
            f"&whitelist_version=1.3.0&whitelist_sp_version=1.0.0",
            f"https://version.ggwhitehawk.com/live/ver.php?version={appv}&lang=en"
            f"&device=android&channel=android&appstore=googleplay&region=ID"
            f"&whitelist_version=1.3.0&whitelist_sp_version=1.0.0",
        ]
        for url in urls:
            try:
                r = requests.get(url, timeout=6, verify=False)
                if r.status_code != 200:
                    continue
                j = r.json()
                su = (j.get("server_url") or "").strip().rstrip("/")
                if not su:
                    continue
                rel = j.get("latest_release_version") or FALLBACK_RELEASE_VERSION
                rv = j.get("remote_version") or appv
                gops = [u.strip().rstrip("/") for u in j.get("gop_url", "").split(";") if u.strip()]
                gop1 = gops[0] if gops else FALLBACK_API_BASE
                return rel, rv, su, gop1, appv
            except Exception:
                pass

    return (FALLBACK_RELEASE_VERSION, FALLBACK_APP_VERSION,
            FALLBACK_MAJOR_BASE, FALLBACK_API_BASE, FALLBACK_APP_VERSION)

def random_ua(region="BD", appv=FALLBACK_APP_VERSION):
    reg = str(region or "BD").upper()
    if reg in ("IND", "IN"):
        dev = random.choice(["SM-A155F", "SM-S918B", "OnePlus 11", "Xiaomi 13 Pro"])
        return f"GarenaMSDK/4.0.44({dev} ;Android 14;hi;IND;app {appv} 2019118525;)"
    return f"GarenaMSDK/4.0.44(HONOR LGN-LX2 ;Android 15;bn;BD;app {appv} 2019118525;)"

def get_fast_time_str():
    tz_bd = timezone(timedelta(hours=6))
    return datetime.now(tz_bd).strftime("%Y-%m-%d %H:%M:%S")

def _random_ip(region="BD"):
    if str(region).upper() in ("IND", "IN"):
        a, b = random.choice([
            (27, 56), (27, 61), (49, 36), (106, 200),
            (157, 48), (223, 178), (103, 21), (117, 198),
        ])
    else:
        a, b = random.choice([
            (42, 0), (59, 152), (103, 108), (103, 230),
            (118, 179), (27, 147), (103, 78), (116, 204),
        ])
    return f"{a}.{b}.{random.randint(1,254)}.{random.randint(2,253)}"

def _random_device_id():
    return f"02-{uuid.uuid4()}"

# ═══════════════════════════════════════════════════════════════
#  MAJOR LOGIN PAYLOAD (ARIYAN_A9X Serial Design)
# ═══════════════════════════════════════════════════════════════
def build_majorlogin_payload(open_id, access_token, region="BD", client_ver=None):
    ts_str = get_fast_time_str()
    reg = str(region or "BD").upper()
    rand_ip = _random_ip(reg)
    rand_ad_id = f"Google|{uuid.uuid4()}"

    ARIYAN_A9X = {}

    if reg in ("IND", "IN"):
        ver = client_ver or FALLBACK_APP_VERSION
        ARIYAN_A9X[3] = ts_str
        ARIYAN_A9X[4] = "free fire"
        ARIYAN_A9X[5] = 1
        ARIYAN_A9X[7] = ver
        ARIYAN_A9X[8] = "Android OS 14 / API-34 (UP1A.231005.007/E156BXXS6AYD4)"
        ARIYAN_A9X[9] = "Handheld"
        ARIYAN_A9X[10] = "airtel"
        ARIYAN_A9X[11] = "CarrierDataNetwork"
        ARIYAN_A9X[12] = 2340
        ARIYAN_A9X[13] = 1080
        ARIYAN_A9X[14] = "295"
        ARIYAN_A9X[15] = "ARM64 FP ASIMD AES | 2200 | 8"
        ARIYAN_A9X[16] = 5586
        ARIYAN_A9X[17] = "Mali-G57 MC2"
        ARIYAN_A9X[18] = "OpenGL ES 3.2 v1.r38p1"
        ARIYAN_A9X[19] = rand_ad_id
        ARIYAN_A9X[20] = rand_ip
        ARIYAN_A9X[21] = "en"
        ARIYAN_A9X[22] = str(open_id)
        ARIYAN_A9X[23] = "4"
        ARIYAN_A9X[24] = "Handheld"
        ARIYAN_A9X[25] = "samsung SM-A155F"
        ARIYAN_A9X[26] = "IND"
        ARIYAN_A9X[29] = str(access_token)
        ARIYAN_A9X[30] = 1
        ARIYAN_A9X[41] = "airtel"
        ARIYAN_A9X[42] = "4G"
        ARIYAN_A9X[57] = "7428b253defc164018c604a1ebbfebdf"
        ARIYAN_A9X[60] = 108009
        ARIYAN_A9X[61] = 3859
        ARIYAN_A9X[62] = 5023
        ARIYAN_A9X[64] = 3987
        ARIYAN_A9X[65] = 108009
        ARIYAN_A9X[66] = 3987
        ARIYAN_A9X[67] = 108009
        ARIYAN_A9X[70] = 4
        ARIYAN_A9X[73] = 3
        ARIYAN_A9X[74] = "/data/app/~~OlJmIW-Yzl-44x2WnJP4Nw==/com.garena.game.ffi-_eDk_pQQMiFk1YUeqwJBvQ==/lib/arm64"
        ARIYAN_A9X[76] = 3
        ARIYAN_A9X[77] = "dd9d4c174e0472d34b7fd34bd5924bc9|/data/app/~~OlJmIW-Yzl-44x2WnJP4Nw==/com.garena.game.ffi-_eDk_pQQMiFk1YUeqwJBvQ==/base.apk"
        ARIYAN_A9X[78] = 3
        ARIYAN_A9X[79] = 2
        ARIYAN_A9X[81] = "64"
        ARIYAN_A9X[83] = "2019121269"
        ARIYAN_A9X[85] = 3
        ARIYAN_A9X[86] = "OpenGLES2"
        ARIYAN_A9X[87] = 8191
        ARIYAN_A9X[88] = 4
        ARIYAN_A9X[90] = "Coimbatore"
        ARIYAN_A9X[91] = "TN"
        ARIYAN_A9X[92] = 9570
        ARIYAN_A9X[93] = "android"
        ARIYAN_A9X[94] = "KqsHT54jON6bxITmlrRyOrXWBqKqZ4BoqPzT/mhtriAfRt2dt7gC8pnAJfj11alcEUA5sD8BshSYQhxXT9RFmU6YzcI1FKK4MwxJcF4+kvelPD1H"
        ARIYAN_A9X[95] = 111207
        ARIYAN_A9X[96] = '{"cur_rate":null,"support_etc2":false}'
        ARIYAN_A9X[97] = 1
        ARIYAN_A9X[99] = "4"
        ARIYAN_A9X[100] = "4"
        ARIYAN_A9X[104] = 11921
        ARIYAN_A9X[105] = 1
        ARIYAN_A9X[106] = "https://dl-tata.freefireind.in/live/ABHotUpdates/|https://core-tata.freefireind.in/live/ABHotUpdates/|dff941d41e6e3a9e76f05ed71fdc8d87"
        ARIYAN_A9X[107] = "1.6168622e0868ddbd"
    else:
        ver = client_ver or FALLBACK_APP_VERSION
        ARIYAN_A9X[3] = ts_str
        ARIYAN_A9X[4] = "free fire"
        ARIYAN_A9X[5] = 1
        ARIYAN_A9X[7] = ver
        ARIYAN_A9X[8] = "Android OS 15 / API-35 (HONORLGN-L42/9.0.0.226C636E10R2P2)"
        ARIYAN_A9X[9] = "Handheld"
        ARIYAN_A9X[10] = "airtel"
        ARIYAN_A9X[11] = "CarrierDataNetwork"
        ARIYAN_A9X[12] = 1610
        ARIYAN_A9X[13] = 720
        ARIYAN_A9X[14] = "272"
        ARIYAN_A9X[15] = "ARM64 FP ASIMD AES | 5606 | 8"
        ARIYAN_A9X[16] = 7659
        ARIYAN_A9X[17] = "Adreno (TM) 610"
        ARIYAN_A9X[18] = "OpenGL ES 3.2 V@0615.98 (GIT@0c393b63cf, I94e2bd5684, 1746191168) (Date:05/02/25)"
        ARIYAN_A9X[19] = rand_ad_id
        ARIYAN_A9X[20] = rand_ip
        ARIYAN_A9X[21] = "en"
        ARIYAN_A9X[22] = str(open_id)
        ARIYAN_A9X[23] = "8"
        ARIYAN_A9X[24] = "Handheld"
        ARIYAN_A9X[25] = "HONOR LGN-LX2"
        ARIYAN_A9X[26] = "BD"
        ARIYAN_A9X[29] = str(access_token)
        ARIYAN_A9X[30] = 1
        ARIYAN_A9X[41] = "airtel"
        ARIYAN_A9X[42] = "2G"
        ARIYAN_A9X[57] = "7428b253defc164018c604a1ebbfebdf"
        ARIYAN_A9X[60] = 105308
        ARIYAN_A9X[61] = 77339
        ARIYAN_A9X[62] = 2425
        ARIYAN_A9X[64] = 77467
        ARIYAN_A9X[65] = 105308
        ARIYAN_A9X[66] = 77467
        ARIYAN_A9X[67] = 105308
        ARIYAN_A9X[73] = 2
        ARIYAN_A9X[74] = "/data/app/~~vedwAbbHwtiShSYZg7WYSg==/com.dts.freefireth-wUl0d9zHDdl9ByuesHW2xQ==/lib/arm64"
        ARIYAN_A9X[76] = 1
        ARIYAN_A9X[77] = "b8e0cd5e295eee42f5860d3c86e483dd|/data/app/~~vedwAbbHwtiShSYZg7WYSg==/com.dts.freefireth-wUl0d9zHDdl9ByuesHW2xQ==/base.apk"
        ARIYAN_A9X[78] = 3
        ARIYAN_A9X[79] = 2
        ARIYAN_A9X[81] = "64"
        ARIYAN_A9X[83] = "2019121229"
        ARIYAN_A9X[85] = 3
        ARIYAN_A9X[86] = "OpenGLES2"
        ARIYAN_A9X[87] = 4095
        ARIYAN_A9X[88] = 8
        ARIYAN_A9X[90] = "Dhaka"
        ARIYAN_A9X[91] = "C"
        ARIYAN_A9X[92] = 8275
        ARIYAN_A9X[93] = "android"
        ARIYAN_A9X[94] = "KqsHTykz1XBsfccARJSxYfdKw6dK6AInm/WiC1b9HlKGY07MKTY1Ox4IlqPSh0HL7zhh8rOXQaA5iQO8RQnaFYqWqVMogItwQCHAtpYtwIyhWJzQ"
        ARIYAN_A9X[95] = 111207
        ARIYAN_A9X[96] = '{"cur_rate":[60,90,120],"support_etc2":false}'
        ARIYAN_A9X[97] = 1
        ARIYAN_A9X[99] = "4"
        ARIYAN_A9X[100] = "4"
        ARIYAN_A9X[102] = bytes.fromhex("4a00124f025c0f0231")
        ARIYAN_A9X[103] = 1
        ARIYAN_A9X[104] = 44246
        ARIYAN_A9X[105] = 1
        ARIYAN_A9X[106] = "https://dl-bs.ggpolarbear.com/live/ABHotUpdates/|https://core-bs.ggpolarbear.com/live/ABHotUpdates/|ac2c27398b1d5d95a4b6b6e04fa94066"
        ARIYAN_A9X[107] = "1.7808b26c4b1c200c"

    raw = build_proto(ARIYAN_A9X)
    try:
        return encrypt_bytes(raw), rand_ip
    except Exception:
        return raw, rand_ip

# ═══════════════════════════════════════════════════════════════
#  IN-GAME ACTIONS (একই JWT ও Session দিয়ে ফাস্ট এক্সিকিউশন)
# ═══════════════════════════════════════════════════════════════
def _client_headers(jwt, surl, rel_ver):
    host = surl.replace("https://", "").replace("http://", "").split("/")[0]
    return {
        "authorization":   f"Bearer {jwt}",
        "x-ga":            "v1 1",
        "content-type":    "application/x-www-form-urlencoded",
        "accept-encoding": "deflate, gzip",
        "releaseversion":  str(rel_ver),
        "user-agent":      "UnityPlayer/2022.3.47f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)",
        "accept":          "*/*",
        "x-unity-version": "2022.3.47f1",
        "host":            host,
    }

def _do_bio(session, jwt, surl, rel_ver, bio):
    try:
        clean_bio = bio.replace("\r\n", "\n").replace("\r", "\n")
        data = encrypt_bytes(build_proto({2: 17, 8: clean_bio, 9: 1}))
        hdrs = _client_headers(jwt, surl, rel_ver)
        hdrs["user-agent"] = "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)"
        hdrs["x-unity-version"] = "2018.4.12f1"
        hdrs["x-ga-sv"] = str(int(time.time()))
        r = session.post(f"{surl}/UpdateSocialBasicInfo", headers=hdrs, data=data, timeout=12, verify=False)
        return r.status_code == 200
    except Exception:
        return False

def _do_c_bundle(session, jwt, surl, rel_ver):
    """c.py এর ৩টি কাজ একসাথে: Homer Equip + ClaimAvatar + ChooseHeadPic"""
    try:
        hdrs = _client_headers(jwt, surl, rel_ver)
        # 1) GiveAccountNewbieRoles + SelectPresetLoadout (Homer)
        p1 = encrypt_bytes(build_proto({1: 1}))
        r1 = session.post(f"{surl}/GiveAccountNewbieRoles", headers=hdrs, data=p1, timeout=12, verify=False)
        time.sleep(0.3)
        homer_fields = {
            1: {1: 102000037},
            2: {1: 102000037, 2: 50462976, 3: 414929892933512066, 4: 0},
            6: {1: {1: 1, 2: 102000037, 3: {1: 3, 2: SKILL_HOMOR}, 6: "PRESET 1", 7: 1}},
            11: 1,
        }
        p2 = encrypt_bytes(build_proto(homer_fields))
        r2 = session.post(f"{surl}/SelectPresetLoadout", headers=hdrs, data=p2, timeout=12, verify=False)
        # 2) ClaimAvatarProficiencyAward
        r3 = session.post(f"{surl}/ClaimAvatarProficiencyAward", headers=hdrs, data=CLAIM_AVATAR_DATA, timeout=12, verify=False)
        # 3) ChooseHeadPic
        r4 = session.post(f"{surl}/ChooseHeadPic", headers=hdrs, data=CHOOSE_HEADPIC_DATA, timeout=12, verify=False)
        return (r1.status_code == 200 and r2.status_code == 200
                and r3.status_code == 200 and r4.status_code == 200)
    except Exception:
        return False

def _do_emote(session, jwt, surl, rel_ver):
    try:
        host = surl.replace("https://", "").replace("http://", "").split("/")[0]
        hdrs = {
            "Accept-Encoding": "gzip",
            "Authorization": f"Bearer {jwt}",
            "Connection": "Keep-Alive",
            "Content-Type": "application/x-www-form-urlencoded",
            "Expect": "100-continue",
            "ReleaseVersion": str(rel_ver),
            "User-Agent": "Dalvik/2.1.0 (Linux; U; Android 9; G011A Build/PI)",
            "X-GA": "v1 1",
            "X-Unity-Version": "2018.4.11f1",
            "Host": host,
        }
        r = session.post(f"{surl}/ChooseEmote", headers=hdrs, data=EMOTE_DATA, timeout=12, verify=False)
        return r.status_code == 200
    except Exception:
        return False

def _do_friend(session, jwt, surl, rel_ver, target_uid):
    try:
        host = surl.replace("https://", "").replace("http://", "").split("/")[0]
        hdrs = {
            "Expect": "100-continue",
            "Authorization": f"Bearer {jwt}",
            "X-Unity-Version": "2018.4.11f1",
            "X-GA": "v1 1",
            "ReleaseVersion": str(rel_ver),
            "Content-Type": "application/x-www-form-urlencoded",
            "User-Agent": "Dalvik/2.1.0 (Linux; U; Android 11; SM-A305F Build/RP1A.200720.012)",
            "Host": host,
            "Connection": "Keep-Alive",
            "Accept-Encoding": "gzip",
        }
        raw_fr = bytes.fromhex("08c8b5cfea1810" + encode_varint(int(target_uid)).hex() + "18012008")
        r = session.post(f"{surl}/RequestAddingFriend", headers=hdrs, data=encrypt_bytes(raw_fr), timeout=12, verify=False)
        return r.status_code == 200
    except Exception:
        return False

# ═══════════════════════════════════════════════════════════════
#  SILENT REGISTER + LOGIN + VERIFY + FAST JWT ACTIONS
# ═══════════════════════════════════════════════════════════════
def register_one(region="BD", vc=None, opts=None):
    opts = opts or {}
    reg = str(region or "BD").upper()
    lang_reg = REGION_LANG_MAP.get(reg, "bn")
    aliases = REGION_ALIASES.get(reg, [reg])
    server_name = "INDIA" if reg == "IND" else "BANGLADESH"

    if vc:
        rel_ver, remote_v, major_base, api_base, appv = vc
    else:
        rel_ver, remote_v, major_base, api_base, appv = (
            FALLBACK_RELEASE_VERSION, FALLBACK_APP_VERSION,
            FALLBACK_MAJOR_BASE, FALLBACK_API_BASE, FALLBACK_APP_VERSION
        )
    client_ver = remote_v or appv

    session = make_session()
    try:
        name = _make_ariyan_name()
        password = generate_password()
        ua = random_ua(reg, appv)
        dev_id = _random_device_id()

        # ── Step 1: guest:register ──
        reg_payload = '{"app_id":100067,"client_type":2,"password":"%s","source":2}' % password
        rh = dict(REG_HEADERS)
        rh["Host"] = api_base.replace("https://", "").replace("http://", "").split("/")[0]
        rh["User-Agent"] = ua
        rh["Cookie"] = COOKIE
        rh["Authorization"] = f"Signature {gen_signature(reg_payload)}"
        r = session.post(f"{api_base}/api/v2/oauth/guest:register",
                         headers=rh, data=reg_payload, timeout=15, verify=False)
        if r.status_code in (429, 503):
            return "RATE_LIMIT"
        if r.status_code != 200:
            return None
        j = r.json()
        if j.get("code") != 0:
            return None
        uid = j['data']['uid']

        # ── Step 2: token:grant ──
        tok_payload = ('{"client_id":100067,"client_secret":"%s","client_type":2,'
                       '"device_id":"%s","password":"%s","response_type":"token","uid":%s}'
                       ) % (API_HEX_KEY, dev_id, password, uid)
        th = dict(rh); th["Authorization"] = f"Signature {gen_signature(tok_payload)}"
        r = session.post(f"{api_base}/api/v2/oauth/guest/token:grant",
                         headers=th, data=tok_payload, timeout=15, verify=False)
        if r.status_code in (429, 503):
            return "RATE_LIMIT"
        if r.status_code != 200:
            return None
        j = r.json()
        if j.get("code") != 0:
            return None
        access_token = j['data']['access_token']
        open_id = j['data']['open_id']

        # ── Step 3: MajorRegister ──
        proto = build_proto({
            1: name, 2: access_token, 3: open_id, 5: 102000007, 6: 4, 7: 1, 13: 1,
            14: build_field_14(open_id), 15: lang_reg, 16: 1, 22: FIELD_22,
        })
        enc_reg = encrypt_bytes(proto)
        mh = dict(MAJOR_HEADERS)
        mh["User-Agent"] = ua
        mh["ReleaseVersion"] = str(rel_ver)
        mh["X-GA-SV"] = str(int(time.time()))
        mh["Authorization"] = f"Bearer {access_token}"
        r = session.post(f"{major_base}/MajorRegister",
                         headers=mh, data=enc_reg, timeout=15, verify=False)
        if r.status_code != 200:
            return None

        # ── Step 4: MajorLogin ──
        enc_login, used_ip = build_majorlogin_payload(open_id, access_token, region=reg, client_ver=client_ver)
        if not enc_login:
            return None
        r = session.post(f"{major_base}/MajorLogin",
                         headers=mh, data=enc_login, timeout=15, verify=False)
        if r.status_code != 200:
            return None

        parsed = extract_major_login(r.content)
        if parsed and parsed.get("jwt"):
            token = parsed["jwt"]
            surl = parsed.get("url")
            acc_id = parsed.get("account_id")
        else:
            m = re.search(rb"eyJ[A-Za-z0-9_\-]+\.[A-Za-z0-9_\-]+\.[A-Za-z0-9_\-]+", r.content)
            if not m:
                return None
            token = m.group(0).decode('utf-8', errors='ignore')
            surl = None
            acc_id = None

        # ── ChooseRegion (প্রয়োজন হলে) ──
        if not surl:
            chosen = None
            ch_hdr = dict(MAJOR_HEADERS)
            ch_hdr["User-Agent"] = ua
            ch_hdr["ReleaseVersion"] = str(rel_ver)
            ch_hdr["X-GA-SV"] = str(int(time.time()))
            ch_hdr["Authorization"] = f"Bearer {token}"
            for reg_try in aliases:
                cr_enc = encrypt_bytes(build_proto({1: reg_try}))
                cr = session.post(f"{major_base}/ChooseRegion",
                                  headers=ch_hdr, data=cr_enc, timeout=15, verify=False)
                if cr.status_code == 200:
                    chosen = reg_try
                    break
            if not chosen:
                return None
            time.sleep(0.3)
            r2 = session.post(f"{major_base}/MajorLogin",
                              headers=mh, data=enc_login, timeout=15, verify=False)
            p2 = extract_major_login(r2.content) if r2.status_code == 200 else None
            if p2 and p2.get("url"):
                token = p2.get("jwt") or token
                surl = p2["url"]
                acc_id = p2.get("account_id") or acc_id
            else:
                return None

        if not surl.startswith(("http://", "https://")):
            surl = "https://" + surl
        surl = surl.rstrip("/")

        # ── Step 5: GetLoginData (ইন-গেম ভেরিফাই) ──
        gld_hdr = dict(MAJOR_HEADERS)
        gld_hdr["User-Agent"] = ua
        gld_hdr["ReleaseVersion"] = str(rel_ver)
        gld_hdr["X-GA-SV"] = str(int(time.time()))
        gld_hdr["Authorization"] = f"Bearer {token}"
        gr = session.post(f"{surl}/GetLoginData",
                          headers=gld_hdr, data=enc_login, timeout=15, verify=False)
        if gr.status_code != 200 or not gr.content:
            return None

        ld = None
        for off in [0, 64, 48, 32, 80, 16, 128, 8, 96]:
            if off >= len(gr.content): continue
            c = dec_proto(gr.content[off:])
            if c and len(c) >= 3:
                ld = c
                break
        if not ld:
            return None

        try: level = int(ld.get(6, 1) or 1)
        except Exception: level = 1
        acc_id = acc_id or ld.get(1) or ld.get(5)

        if not acc_id:
            try:
                pb = token.split('.')[1]; pad_ = '=' * (4 - len(pb) % 4)
                dj = json.loads(base64.urlsafe_b64decode(pb + pad_))
                acc_id = dj.get('account_id') or dj.get('external_id') or dj.get('uid')
            except Exception:
                acc_id = None
        if not acc_id:
            return None

        # ── Step 6: একই JWT দিয়ে তাৎক্ষণিক সব অ্যাকশন ──
        act = {}
        if opts.get("bio"):
            act["bio"] = _do_bio(session, token, surl, rel_ver, opts["bio"])
        if opts.get("c_bundle"):
            act["c_bundle"] = _do_c_bundle(session, token, surl, rel_ver)
        if opts.get("emote"):
            act["emote"] = _do_emote(session, token, surl, rel_ver)
        if opts.get("friend_uid"):
            act["friend"] = _do_friend(session, token, surl, rel_ver, opts["friend_uid"])

        return {
            "uid": str(uid),
            "password": password,
            "account_id": str(acc_id),
            "name": name,
            "region": reg,
            "server": server_name,
            "level": level,
            "ip": used_ip,
            "device_id": dev_id,
            "jwt_token": token,
            "actions": act,
            "date_created": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        }
    except Exception:
        return None
    finally:
        try:
            session.close()
        except Exception:
            pass

# ═══════════════════════════════════════════════════════════════
#  GUILD JOIN
# ═══════════════════════════════════════════════════════════════
async def _join_async(uid, password, clan_id, region="BD"):
    for attempt in range(5):
        params = {"uid":str(uid),"pass":str(password),
                  "clan_id":str(clan_id),"region":str(region).upper()}
        try:
            async with aiohttp.ClientSession() as s:
                async with s.get(CLAN_JOIN_API, params=params, ssl=False,
                                 timeout=aiohttp.ClientTimeout(total=45)) as r:
                    if r.status != 200: continue
                    d = await r.json(content_type=None)
                    if d.get("success"):
                        nick = (d.get("player") or {}).get("nickname", uid)
                        return True, nick
        except Exception:
            pass
        if attempt < 4:
            await asyncio.sleep(2)
    return False, None

def _join_sync(uid, password, clan_id, region="BD"):
    try:
        loop = asyncio.new_event_loop(); asyncio.set_event_loop(loop)
        try: return loop.run_until_complete(_join_async(uid, password, clan_id, region))
        finally: loop.close()
    except Exception:
        return False, None

# ═══════════════════════════════════════════════════════════════
#  SAVE — accounts.txt (uid:password) + accounts.json (JSON)
# ═══════════════════════════════════════════════════════════════
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
ACCOUNT_JSON_PATH = os.path.join(BASE_DIR, "accounts.json")
ACCOUNT_TXT_PATH  = os.path.join(BASE_DIR, "accounts.txt")

def save_accounts(accounts):
    existing = []
    if os.path.exists(ACCOUNT_JSON_PATH):
        try:
            with open(ACCOUNT_JSON_PATH, "r", encoding="utf-8") as f:
                existing = json.load(f) or []
        except Exception:
            existing = []

    have_json = {str(a.get("uid")) for a in existing if isinstance(a, dict)}
    json_added = 0
    for a in accounts:
        if a["uid"] in have_json: continue
        clean_entry = {k: v for k, v in a.items() if k != "actions"}
        existing.append(clean_entry)
        have_json.add(a["uid"])
        json_added += 1

    tmp_json = ACCOUNT_JSON_PATH + ".tmp"
    with open(tmp_json, "w", encoding="utf-8") as f:
        json.dump(existing, f, indent=2, ensure_ascii=False)
    os.replace(tmp_json, ACCOUNT_JSON_PATH)

    have_txt = set()
    if os.path.exists(ACCOUNT_TXT_PATH):
        try:
            with open(ACCOUNT_TXT_PATH, "r", encoding="utf-8") as f:
                for line in f:
                    if ":" in line:
                        have_txt.add(line.strip().split(":", 1)[0])
        except Exception:
            pass

    txt_added = 0
    with open(ACCOUNT_TXT_PATH, "a", encoding="utf-8") as f:
        for a in accounts:
            u = str(a["uid"])
            if u in have_txt: continue
            f.write(f"{u}:{a['password']}\n")
            have_txt.add(u)
            txt_added += 1

    return json_added, len(existing), txt_added, len(have_txt)

# ═══════════════════════════════════════════════════════════════
#  MAIN FLOW (Y/N Options + Classic main.py Design)
# ═══════════════════════════════════════════════════════════════
def main():
    clear()
    banner()

    # ── Step 1: Select Region ──
    print(f"{C.AQUA}  ╔═══════════════════════════════════════════════════════════╗{C.R}")
    print(f"{C.AQUA}  ║{C.R}  {C.B}{C.WHT}SELECT SERVER / REGION{C.R}                                 {C.AQUA}║{C.R}")
    print(f"{C.AQUA}  ╠═══════════════════════════════════════════════════════════╣{C.R}")
    print(f"{C.AQUA}  ║{C.R}    {C.LIME}[1]{C.R}  →  {C.WHT}BANGLADESH (BD){C.R}                              {C.AQUA}║{C.R}")
    print(f"{C.AQUA}  ║{C.R}    {C.LIME}[2]{C.R}  →  {C.WHT}INDIA (IND){C.R}                                  {C.AQUA}║{C.R}")
    print(f"{C.AQUA}  ╚═══════════════════════════════════════════════════════════╝{C.R}")
    print()
    while True:
        rc = ask(f"{C.WHT}Choose Region{C.R} (1/2) : ")
        if rc == "1": region = "BD"; break
        if rc == "2": region = "IND"; break
        warn("Invalid option! Choose 1 or 2.")

    # ── Step 2: Account Count & Threads ──
    print()
    while True:
        cnt_s = ask(f"{C.WHT}How many accounts?{C.R} (e.g. 4, 8, 20) : ")
        if cnt_s.isdigit() and int(cnt_s) > 0:
            total = int(cnt_s)
            break
        warn("Enter a valid positive number!")

    while True:
        th_s = ask(f"{C.WHT}Threads{C.R} [default: 3] : ", "3")
        if th_s.isdigit() and 1 <= int(th_s) <= 20:
            num_threads = min(int(th_s), total)
            break
        warn("Threads must be between 1 and 20!")

    # ── Step 3: Y/N Feature Toggles ──
    print()
    box("⚙ SELECT FEATURES (Y / N)",
        [f"{C.CYN}যেটা যেটা দরকার সেগুলো Y দিন, বাকিগুলো N দিন:{C.R}"], color=C.AQUA)
    print()

    clan_id = None
    if ask_yn("Auto Join Guild করাবেন?"):
        while True:
            cid = ask(f"{C.WHT}Guild ID{C.R} (numeric) : ")
            if cid.isdigit() and int(cid) > 0:
                clan_id = cid
                break
            warn("Guild ID must be numeric!")

    bio_text = None
    if ask_yn("Bio চেঞ্জ করবেন?"):
        while True:
            b = ask(f"{C.WHT}Bio লিখুন{C.R} (max 200 chars) : ")
            if b and len(b) <= 200:
                bio_text = b.replace("\\n", "\n")
                break
            warn("Bio 1 to 200 characters হতে হবে!")

    do_c_bundle = ask_yn("Homer + Avatar Claim + HeadPic (৩টা একসাথে) করবেন?")
    do_emote    = ask_yn("Emote Equip করবেন?")

    friend_uid = None
    if ask_yn("Friend Request পাঠাবেন?"):
        while True:
            fuid = ask(f"{C.WHT}Target UID{C.R} (numeric) : ")
            if fuid.isdigit() and int(fuid) > 0:
                friend_uid = fuid
                break
            warn("Target UID must be numeric!")

    opts = {
        "bio": bio_text,
        "c_bundle": do_c_bundle,
        "emote": do_emote,
        "friend_uid": friend_uid,
    }

    # ── Step 4: Live Game Version Check ──
    print()
    info(f"Checking latest game version for {C.AQUA}{region}{C.R}...")
    vc = check_version(region)
    rel_ver, remote_v, major_base, api_base, appv = vc
    ok(f"Version Locked: {C.WHT}{rel_ver}{C.R} | Game: {C.AQUA}{remote_v}{C.R}")
    time.sleep(0.5)

    # ── Step 5: Register + Verify + JWT Actions ──
    clear(); banner()
    active_tags = []
    if clan_id:     active_tags.append(f"Guild:{clan_id}")
    if bio_text:    active_tags.append("Bio")
    if do_c_bundle: active_tags.append("Homer+Claim+Pic")
    if do_emote:    active_tags.append("Emote")
    if friend_uid:  active_tags.append(f"Friend:{friend_uid}")
    feat_str = ", ".join(active_tags) if active_tags else "Register Only"

    box(f"🚀 RUNNING {total} {region} ACCOUNTS",
        [f"{C.LIME}Region{C.R}   : {C.AQUA}{region}{C.R}  │  {C.LIME}Version{C.R}: {C.AQUA}{rel_ver} / {remote_v}{C.R}",
         f"{C.LIME}Threads{C.R}  : {C.AQUA}{num_threads}{C.R}  │  {C.LIME}Verify{C.R} : {C.LIME}In-Game (GetLoginData){C.R}",
         f"{C.LIME}Actions{C.R}  : {C.GOLD}{feat_str}{C.R}"], color=C.PINK)
    print()

    start_reg = time.time()
    accounts = []
    lock = threading.Lock()
    stop = threading.Event()
    state_ctl = {"fails": 0, "rl_rounds": 0, "cooldown_until": 0.0}

    def _badge(act):
        parts = []
        if "bio" in act:
            parts.append(f"{C.LIME}Bio✔{C.R}" if act["bio"] else f"{C.RED}Bio✘{C.R}")
        if "c_bundle" in act:
            parts.append(f"{C.LIME}Homer3✔{C.R}" if act["c_bundle"] else f"{C.RED}Homer3✘{C.R}")
        if "emote" in act:
            parts.append(f"{C.LIME}Emote✔{C.R}" if act["emote"] else f"{C.RED}Emote✘{C.R}")
        if "friend" in act:
            parts.append(f"{C.LIME}Friend✔{C.R}" if act["friend"] else f"{C.RED}Friend✘{C.R}")
        return f"  [{' '.join(parts)}]" if parts else ""

    def worker():
        while not stop.is_set():
            with lock:
                if len(accounts) >= total:
                    stop.set()
                    return
                wait_sec = state_ctl["cooldown_until"] - time.time()
            if wait_sec > 0:
                time.sleep(min(wait_sec, 1.0))
                continue

            res = register_one(region=region, vc=vc, opts=opts)
            if isinstance(res, dict):
                with lock:
                    state_ctl["fails"] = 0
                    state_ctl["rl_rounds"] = 0
                    if len(accounts) >= total:
                        stop.set()
                        return
                    accounts.append(res)
                    n = len(accounts)
                    b_str = _badge(res.get("actions", {}))
                    print(f"  {C.LIME}✅ [{n}/{total}]{C.R} "
                          f"{C.WHT}{res['name']}{C.R}  "
                          f"{C.AQUA}UID:{res['uid']}{C.R}  "
                          f"{C.CYN}ID:{res['account_id']}{C.R}  "
                          f"{C.LIME}Lv.{res['level']}{C.R}{b_str}", flush=True)
            elif res == "RATE_LIMIT":
                with lock:
                    now = time.time()
                    if now >= state_ctl["cooldown_until"]:
                        state_ctl["rl_rounds"] += 1
                        if state_ctl["rl_rounds"] > 4:
                            stop.set()
                            return
                        cd = min(15 * state_ctl["rl_rounds"], 45)
                        state_ctl["cooldown_until"] = now + cd
                time.sleep(1.0)
            else:
                with lock:
                    state_ctl["fails"] += 1
                    if state_ctl["fails"] >= 20:
                        stop.set()
                        return
                time.sleep(0.3)

    threads = [threading.Thread(target=worker, daemon=True) for _ in range(num_threads)]
    for t in threads: t.start()
    for t in threads: t.join()

    if len(accounts) > total:
        accounts = accounts[:total]

    if not accounts:
        print()
        err("No accounts created.")
        return

    print()
    ok(f"Registered & Verified {C.WHT}{len(accounts)}{C.R} {region} account(s).")
    time.sleep(0.4)

    # ── Step 6: Auto Join Guild (যদি Y দেওয়া থাকে) ──
    joined = 0
    if clan_id:
        print()
        box(f"🔗 AUTO JOINING GUILD {clan_id}",
            [f"{C.LIME}Accounts{C.R} : {C.WHT}{len(accounts)}{C.R}",
             f"{C.LIME}Region{C.R}   : {C.AQUA}{region}{C.R}",
             f"{C.LIME}Guild ID{C.R} : {C.AQUA}{clan_id}{C.R}",
             f"{C.LIME}Workers{C.R}  : {C.AQUA}{min(len(accounts),10)}{C.R}"],
            color=C.AQUA)
        print()

        with ThreadPoolExecutor(max_workers=min(len(accounts),10)) as ex:
            futures = {ex.submit(_join_sync, a["uid"], a["password"], clan_id, region): a
                       for a in accounts}
            done = 0
            for fut in as_completed(futures):
                a = futures[fut]; success, nick = fut.result()
                done += 1
                if success:
                    joined += 1
                    print(f"\r{' '*65}\r  {C.LIME}✔{C.R} Joined: {C.WHT}{nick}{C.R} ({a['uid']})")
                progress_bar(done, len(accounts), prefix=f"{C.CYN}Progress{C.R}")
        print()
        for a in accounts:
            a["clan_id"] = str(clan_id)

    # ── Step 7: Save accounts.txt + accounts.json ──
    j_add, j_tot, t_add, t_tot = save_accounts(accounts)

    n_acc = len(accounts)
    bio_ok    = sum(1 for a in accounts if a.get("actions", {}).get("bio"))
    cb_ok     = sum(1 for a in accounts if a.get("actions", {}).get("c_bundle"))
    emote_ok  = sum(1 for a in accounts if a.get("actions", {}).get("emote"))
    friend_ok = sum(1 for a in accounts if a.get("actions", {}).get("friend"))

    summary_lines = [
        f"{C.LIME}Region{C.R}            : {C.AQUA}{region}{C.R} ({rel_ver} / {remote_v})",
        f"{C.LIME}Accounts Created{C.R}  : {C.WHT}{n_acc}{C.R} (In-Game Verified)",
    ]
    if clan_id:     summary_lines.append(f"{C.LIME}Guild Joined{C.R}      : {C.LIME}{joined}/{n_acc}{C.R}")
    if bio_text:    summary_lines.append(f"{C.LIME}Bio Updated{C.R}       : {C.LIME}{bio_ok}/{n_acc}{C.R}")
    if do_c_bundle: summary_lines.append(f"{C.LIME}Homer+Claim+Pic{C.R}   : {C.LIME}{cb_ok}/{n_acc}{C.R}")
    if do_emote:    summary_lines.append(f"{C.LIME}Emote Equipped{C.R}    : {C.LIME}{emote_ok}/{n_acc}{C.R}")
    if friend_uid:  summary_lines.append(f"{C.LIME}Friend Sent{C.R}       : {C.LIME}{friend_ok}/{n_acc}{C.R}")
    summary_lines.extend([
        f"{C.LIME}accounts.json{C.R}     : {C.LIME}+{j_add} (Total: {j_tot}){C.R}",
        f"{C.LIME}accounts.txt{C.R}      : {C.CYN}+{t_add} (Total: {t_tot}){C.R}",
        f"{C.LIME}Time Taken{C.R}        : {C.CYN}{time.time()-start_reg:.1f}s{C.R}",
    ])

    print()
    box("📊 FINAL SUMMARY", summary_lines, color=C.GRN)
    print()
    typing("  ✨ All done! Saved to accounts.txt & accounts.json.", 0.015, C.LIME)
    print()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n{C.RED}[!] Stopped by user.{C.R}\n")
        sys.exit(0)