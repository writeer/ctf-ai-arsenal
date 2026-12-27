#!/usr/bin/env python3
"""ctf-ai-arsenal 统一部署脚本。

用法:
    python scripts/deploy.py list                 # 列出 manifest 中的仓库与策略
    python scripts/deploy.py status               # 打印 reports/status.json 汇总
    python scripts/deploy.py all                  # 克隆 + 安装 + 冒烟测试（全部 mode=deploy 的仓库）
    python scripts/deploy.py clone [owner/name]   # 只克隆
    python scripts/deploy.py install [owner/name] # 只安装依赖
    python scripts/deploy.py test [owner/name]    # 只跑冒烟测试

约定:
    - 第三方仓库统一放到 vendor/<owner>__<name>/，已被 .gitignore 忽略，不入库。
    - 每个仓库的安装/测试命令在 scripts/steps.json，可单独修改。
    - 结果写入 reports/status.json。
"""
import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
import urllib.request

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
VENDOR = os.path.join(ROOT, "vendor")
REPORT_PATH = os.path.join(ROOT, "reports", "status.json")


def load_json(rel):
    with open(os.path.join(ROOT, rel), encoding="utf-8") as f:
        return json.load(f)


def repo_dir(owner, name):
    return os.path.join(VENDOR, "%s__%s" % (owner, name))


def repo_key(entry):
    return "%s/%s" % (entry["owner"], entry["name"])


def venv_python(d):
    for rel in ((".venv", "Scripts", "python.exe"), (".venv", "bin", "python")):
        p = os.path.join(d, *rel)
        if os.path.exists(p):
            return p
    return sys.executable


def run(cmd, cwd, timeout=1800, env_extra=None):
    env = os.environ.copy()
    if env_extra:
        env.update(env_extra)
    t0 = time.time()
    try:
        p = subprocess.run(cmd, cwd=cwd, shell=True, capture_output=True, text=True,
                           timeout=timeout, env=env)
        return {"cmd": cmd, "rc": p.returncode, "sec": round(time.time() - t0, 1),
                "tail": ((p.stdout or "") + (p.stderr or ""))[-800:]}
    except subprocess.TimeoutExpired:
        return {"cmd": cmd, "rc": -1, "sec": round(time.time() - t0, 1), "tail": "TIMEOUT"}


def do_clone(entry, step):
    d = repo_dir(entry["owner"], entry["name"])
    if os.path.isdir(d) and os.listdir(d):
        return {"skipped": "exists"}
    url = "https://github.com/%s.git" % repo_key(entry)
    mode = (step or {}).get("clone", "full")
    os.makedirs(VENDOR, exist_ok=True)
    if mode == "none":
        os.makedirs(d, exist_ok=True)
        return {"skipped": "package/artifact-only project; no source clone"}
    if mode == "npm":
        os.makedirs(d, exist_ok=True)
        with open(os.path.join(d, "package.json"), "w") as f:
            f.write('{"name":"%s-local","private":true}\n' % entry["name"].lower())
        return {"skipped": "npm project scaffolded"}
    if mode.startswith("sparse:"):
        paths = mode.split(":", 1)[1].split(",")
        r1 = run("git clone --depth 1 --filter=blob:none --sparse %s \"%s\"" % (url, d), cwd=VENDOR)
        if r1["rc"] != 0:
            return r1
        return run("git sparse-checkout set %s" % " ".join(paths), cwd=d)
    return run("git clone --depth 1 %s \"%s\"" % (url, d), cwd=VENDOR)


def download_artifacts(entry, step):
    d = repo_dir(entry["owner"], entry["name"])
    outs = []
    for art in (step or {}).get("artifacts", []):
        url = art["url"]
        rel = art.get("path") or os.path.basename(url.split("?", 1)[0])
        path = os.path.join(d, *rel.replace("/", os.sep).split(os.sep))
        os.makedirs(os.path.dirname(path), exist_ok=True)
        if os.path.exists(path) and (not art.get("size") or os.path.getsize(path) == art["size"]):
            outs.append({"cmd": "artifact exists: %s" % rel, "rc": 0,
                         "sec": 0, "tail": path})
            continue
        t0 = time.time()
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "ctf-ai-arsenal"})
            with urllib.request.urlopen(req, timeout=180) as resp, open(path, "wb") as f:
                shutil.copyfileobj(resp, f)
            if art.get("sha256"):
                h = hashlib.sha256()
                with open(path, "rb") as f:
                    for chunk in iter(lambda: f.read(1024 * 1024), b""):
                        h.update(chunk)
                if h.hexdigest().lower() != art["sha256"].lower():
                    raise IOError("sha256 mismatch: got %s" % h.hexdigest())
            outs.append({"cmd": "download %s" % url, "rc": 0,
                         "sec": round(time.time() - t0, 1),
                         "tail": "%s bytes -> %s" % (os.path.getsize(path), path)})
        except Exception as exc:
            outs.append({"cmd": "download %s" % url, "rc": 1,
                         "sec": round(time.time() - t0, 1), "tail": repr(exc)})
            break
    return outs


def do_install(entry, step):
    d = repo_dir(entry["owner"], entry["name"])
    outs = download_artifacts(entry, step)
    env_extra = (step or {}).get("env")
    for cmd in (step or {}).get("install", []):
        r = run(cmd, cwd=d, env_extra=env_extra)
        outs.append(r)
        if r["rc"] != 0:
            break
    return outs


def do_test(entry, step):
    d = repo_dir(entry["owner"], entry["name"])
    py = venv_python(d)
    env_extra = (step or {}).get("env")
    outs = []
    for cmd in (step or {}).get("smoke", []):
        r = run(cmd.replace("{PY}", '"%s"' % py), cwd=d, env_extra=env_extra)
        outs.append(r)
    return outs


def update_report(key, patch):
    os.makedirs(os.path.dirname(REPORT_PATH), exist_ok=True)
    data = {}
    if os.path.exists(REPORT_PATH):
        with open(REPORT_PATH, encoding="utf-8") as f:
            data = json.load(f)
    data.setdefault("repos", {}).setdefault(key, {}).update(patch)
    data["updated"] = time.strftime("%Y-%m-%d %H:%M:%S")
    with open(REPORT_PATH, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def select(manifest, names):
    entries = [e for e in manifest["repos"] if e.get("mode") == "deploy"]
    if names:
        wanted = set(names)
        entries = [e for e in entries if repo_key(e) in wanted]
    return entries


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("action", choices=["list", "status", "all", "clone", "install", "test"])
    ap.add_argument("repos", nargs="*")
    args = ap.parse_args()

    manifest = load_json("manifest.json")
    steps = load_json("scripts/steps.json").get("repos", {})

    if args.action == "list":
        for e in manifest["repos"]:
            print("%-6s %-46s %s" % (e["mode"], repo_key(e), e["category"]))
        return

    if args.action == "status":
        if not os.path.exists(REPORT_PATH):
            print("reports/status.json 不存在，先运行: python scripts/deploy.py all")
            return
        with open(REPORT_PATH, encoding="utf-8") as f:
            rep = json.load(f)
        for k, v in rep.get("repos", {}).items():
            print("%-46s %s" % (k, v.get("summary", v)))
        return

    entries = select(manifest, args.repos)
    for e in entries:
        key = repo_key(e)
        step = steps.get(key)
        if step is None:
            print("[skip] %s 无 steps.json 配置" % key)
            continue
        print("==> %s" % key, flush=True)
        if args.action in ("all", "clone"):
            r = do_clone(e, step)
            update_report(key, {"clone": r})
            print("    clone rc=%s" % r.get("rc", "skip"), flush=True)
            if r.get("rc", 0) != 0:
                update_report(key, {"summary": "clone失败"})
                continue
        if args.action in ("all", "install"):
            outs = do_install(e, step)
            update_report(key, {"install": outs})
            bad = [o for o in outs if o["rc"] != 0]
            print("    install %s" % ("FAIL: " + bad[0]["cmd"] if bad else "ok"), flush=True)
            if bad:
                update_report(key, {"summary": "安装失败"})
                continue
        if args.action in ("all", "test"):
            outs = do_test(e, step)
            update_report(key, {"smoke": outs})
            bad = [o for o in outs if o["rc"] != 0]
            update_report(key, {"summary": "冒烟失败" if bad else "冒烟通过"})
            print("    smoke %s" % ("FAIL: " + bad[0]["cmd"] if bad else "ok"), flush=True)


if __name__ == "__main__":
    main()
