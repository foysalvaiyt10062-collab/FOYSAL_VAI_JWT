from flask import Flask, request, jsonify
import time, json, requests, urllib3
from Crypto.Cipher import AES

urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)

# Vercel-এর জন্য এন্ট্রি পয়েন্ট
app = Flask(__name__)

MAIN_KEY = b'Yg&tc%DEuh6%Zc^8'
MAIN_IV = b'6oyZDr22E3ychjM%'

def vr(n):
    d = []
    while True:
        b = n & 0x7F; n >>= 7
        if n: b |= 0x80
        d.append(b)
        if not n: break
    return bytes(d)

def pb(F):
    p = bytearray()
    for f, v in F.items():
        if isinstance(v, bool): p.extend(vr((f << 3) | 0)); p.extend(vr(1 if v else 0))
        elif isinstance(v, int): p.extend(vr((f << 3) | 0)); p.extend(vr(v))
        elif isinstance(v, str): d = v.encode(); p.extend(vr((f << 3) | 2)); p.extend(vr(len(d))); p.extend(d)
        elif isinstance(v, (bytes, bytearray)): d = bytes(v); p.extend(vr((f << 3) | 2)); p.extend(vr(len(d))); p.extend(d)
    return bytes(p)

def parse(data):
    f = {}; pos = 0; n = len(data)
    while pos < n:
        try: k, pos = rv(data, pos)
        except: break
        fn = k >> 3; wt = k & 7
        try:
            if wt == 0: v, pos = rv(data, pos)
            elif wt == 2: ln, pos = rv(data, pos); v = data[pos:pos + ln]; pos += ln
            elif wt == 5: v = data[pos:pos + 4]; pos += 4
            elif wt == 1: v = data[pos:pos + 8]; pos += 8
            else: break
        except: break
        f.setdefault(fn, []).append(v)
    return f

def rv(data, pos):
    r = 0; s = 0
    while pos < len(data):
        b = data[pos]; pos += 1; r |= (b & 0x7F) << s
        if not (b & 0x80): break
        s += 7
    return r, pos

def enc(k, i, p):
    pl = 16 - (len(p) % 16)
    return AES.new(k, AES.MODE_CBC, i).encrypt(p + bytes([pl] * pl))

def strip_prefix(b):
    if len(b) <= 64: return b
    try:
        if 8 in parse(b): return b
    except: pass
    try:
        if 8 in parse(b[64:]): return b[64:]
    except: pass
    return b[64:]

def oauth(uid, pwd):
    url = "https://100067.connect.garena.com/api/v2/oauth/guest/token:grant"
    H = {"User-Agent": "GarenaMSDK/4.0.19P4(G011A ;Android 9;en;US;)", "Content-Type": "application/json; charset=utf-8"}
    try:
        R = requests.post(url, headers=H, json={"client_id": 100067, "client_secret": "2ee44819e9b4598845141067b281621874d0d5d7af9d8f7e00c1e54715b7d1e3", "client_type": 2, "device_id": "", "password": pwd, "response_type": "token", "uid": int(uid)}, verify=False, timeout=20)
    except: return None
    if R.status_code not in (200, 201): return None
    J = R.json()
    if J.get("code") != 0: return None
    d = J.get("data", {})
    return {"access_token": d.get("access_token"), "open_id": d.get("open_id")}

def build_login_payload(at, oi):
    P = {}
    P[3] = time.strftime("%Y-%m-%d %H:%M:%S"); P[4]="free fire"; P[5]=1; P[7]="1.132.9"
    P[8]="Android OS 14 / API-34 (UP1A.231005.007/V816.0.15.0.UNQMIXM)"
    P[9]="Handheld"; P[10]="Grameenphone"; P[11]="CarrierDataNetwork"
    P[12]=1666; P[13]=750; P[14]="352"; P[15]="ARM64 FP ASIMD AES | 2400 | 8"
    P[16]=5563; P[17]="Mali-G57 MC2"; P[18]="OpenGL ES 3.2 v1.r32p1-01eac0.0a0b917d9265b4c01be9925306306139"
    P[19]="Google|9cc73f7a-91f6-40f6-87ec-5b67e597eb8c"; P[20]="59.152.5.188"; P[21]="en"; P[22]=oi; P[23]="8"; P[24]="Handheld"
    P[25]="Xiaomi 2312DRAABI"; P[26]="BD"; P[29]=at; P[30]=1; P[41]="Grameenphone"; P[42]="Cellular"
    P[57]="7428b253defc164018c604a1ebbfebdf"; P[60]=109685; P[61]=58294; P[62]=797; P[63]=18000; P[64]=58818; P[65]=109685
    P[66]=58818; P[67]=109685; P[73]=2; P[74]="/data/app/~~cqQgpdMykLQEM3odipXatw==/com.dts.freefireth-G6e5yOt1dtuXG5Ambhj18g==/lib/arm64"
    P[76]=1; P[77]="b8e0cd5e295eee42f5860d3c86e483dd|/data/app/~~cqQgpdMykLQEM3odipXatw==/com.dts.freefireth-G6e5yOt1dtuXG5Ambhj18g==/base.apk"
    P[78]=3; P[79]=2; P[81]="64"; P[83]="2019121229"; P[85]=3; P[86]="OpenGLES2"; P[87]=4095; P[88]=8
    P[89]=b"FwQVTgUPX1UaUllDDwcWCRBpWAUOUgsvA1snWlBaO1kFYg=="; P[90]="Dhaka"; P[91]="C"; P[92]=8043; P[93]="android"
    P[94]="KqsHT4XbSZhqerDNUhjbS3DxG/4+I62zQU2tZFJN91kBUICAlZ5yujshLKvjlk/KiShfKfis8EeB1PMhFHIodWPncZC4fCHYF3TcTwNj95aWY/S3"
    P[95]=111207; P[96]='{"cur_rate":[60,90,120],"support_etc2":false}'; P[97]=1; P[98]=1; P[99]="4"; P[100]="4"; P[102]="GQ]        e"; P[103]=1
    P[104]=45174; P[105]=1; P[106]="https://dl-bs.ggpolarbear.com/live/ABHotUpdates/|https://core-bs.ggpolarbear.com/live/ABHotUpdates/|a4332cb1c1a84e51dd77441e4856ed5a"; P[107]="1.9393e7b8e53e8aeb"
    return enc(MAIN_KEY, MAIN_IV, pb(P))

def major_login(payload):
    url = "https://loginbp.ppmainecoonghj.com/MajorLogin"
    H = {"User-Agent": "UnityPlayer/2018.4.12f1 (UnityWebRequest/1.0, libcurl/8.5.0-DEV)", "Accept": "*/*", "Accept-Encoding": "deflate, gzip", "X-GA-SV": str(int(time.time())), "Authorization": "Bearer ", "X-GA": "v1 1", "ReleaseVersion": "OB55", "Content-Type": "application/x-www-form-urlencoded", "X-Unity-Version": "2018.4.12f1"}
    try:
        R = requests.post(url, headers=H, data=payload, verify=False, timeout=20)
    except: return None
    if R.status_code not in (200, 201) or not R.content: return None
    return R.content

def getv(f, n):
    v = f.get(n)
    if v is None: return None
    if isinstance(v, list): v = v[0]
    return v

def extract(ml):
    body = strip_prefix(ml); f = parse(body)
    jwt_b = getv(f, 8)
    if not jwt_b: return None
    return jwt_b.decode() if isinstance(jwt_b, bytes) else jwt_b

# ================= FLASK ROUTES =================
@app.route("/", methods=["GET"])
def home():
    return jsonify({"api": "JWT Generator API", "status": "running"})

@app.route("/jwt", methods=["GET"])
def get_jwt():
    uid = request.args.get("uid")
    pwd = request.args.get("pwd")

    if not uid or not pwd:
        return jsonify({"error": "uid এবং pwd প্যারামিটার দুটোই দিতে হবে"}), 400

    try:
        acc = oauth(uid, pwd)
        if not acc:
            return jsonify({"error": "OAuth Failed. UID বা পাসওয়ার্ড ভুল।"}), 500
            
        ml = major_login(build_login_payload(acc["access_token"], acc["open_id"]))
        if not ml:
            return jsonify({"error": "MajorLogin Failed. গেম সার্ভার রেসপন্স করছে না।"}), 500
            
        jwt = extract(ml)
        if not jwt:
            return jsonify({"error": "JWT Extract Failed."}), 500

        return jsonify({
            "status": "success",
            "uid": uid,
            "jwt": jwt
        })

    except Exception as e:
        return jsonify({"error": str(e)}), 500

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=3000)