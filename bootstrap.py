# -*- coding: utf-8 -*-
"""North uygulaması sunucusu (Hugging Face Space) başlatıcısı.

Bu Space'te yalnızca bu dosya ve Dockerfile vardır. North'un kodu, sayfası ve modelleri GİZLİ bir model deposunda durur;
açılışta Space'in gizli değişkenleri (HF_TOKEN, NORTH_PRIVATE_REPO) ile oradan indirilir ve site başlatılır.
Kullanıcılar modeli ya da kodu indiremez; yalnızca North'u kullanır.
"""
import os, sys, json, time, urllib.request, urllib.parse

REPO = os.environ.get("NORTH_PRIVATE_REPO", "").strip()
TOKEN = os.environ.get("HF_TOKEN", "").strip()
APP = os.path.join(os.path.expanduser("~"), "north")
DATA = os.environ.get("NORTH_DATA") or os.path.join(os.path.expanduser("~"), "north-data")
HFB = os.environ.get("NORTH_HFB_TEST") or "https://huggingface.co"   # (yalnızca yerel test için değiştirilebilir)


def get(url, dest=None):
    req = urllib.request.Request(url, headers={"Authorization": "Bearer " + TOKEN, "User-Agent": "north-space"})
    for k in range(5):
        try:
            with urllib.request.urlopen(req, timeout=120) as r:
                if dest is None: return r.read()
                tmp = dest + ".part"
                with open(tmp, "wb") as f:
                    while True:
                        b = r.read(1 << 20)
                        if not b: break
                        f.write(b)
                os.replace(tmp, dest); return None
        except Exception as e:
            print("[North] indirme denemesi %d başarısız: %s" % (k + 1, type(e).__name__), flush=True); time.sleep(3 * (k + 1))
    raise SystemExit("[North] %s indirilemedi" % url.split("/resolve/")[-1])


def main():
    if not REPO or not TOKEN:
        raise SystemExit("[North] Space ayarlarında NORTH_PRIVATE_REPO (değişken) ve HF_TOKEN (gizli) tanımlı olmalı.")
    info = json.loads(get(HFB + "/api/models/" + urllib.parse.quote(REPO, safe="/")))
    files = [s["rfilename"] for s in info.get("siblings", [])]
    want = [f for f in files if f.startswith(("code/", "training/"))]
    if "code/north_share.py" not in want: raise SystemExit("[North] gizli depoda code/north_share.py yok")
    for f in want:
        dest = os.path.join(APP, f[5:]) if f.startswith("code/") else os.path.join(DATA, f)
        os.makedirs(os.path.dirname(dest), exist_ok=True)
        print("[North] indiriliyor:", f, flush=True)
        get(HFB + "/%s/resolve/main/%s" % (REPO, urllib.parse.quote(f)), dest)
    env = dict(os.environ, NORTH_SPACE="1", NORTH_DATA=DATA)
    env.pop("HF_TOKEN", None)   # site kodu anahtarı görmez
    os.chdir(APP)
    os.execve(sys.executable, [sys.executable, os.path.join(APP, "north_share.py")], env)


if __name__ == "__main__": main()
