#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PTA 题目抓取 -> Hugo 题解页骨架

只用标准库，Python 3.8+ 即可运行。

准备工作
--------
PTA 的登录接口（POST passport.pintia.cn/api/users/sessions）**要求腾讯验证码**
（randStr + ticket，实测不带就返回 GATEWAY_WRONG_CAPTCHA），脚本不去绕过它。
所以"自动登录"的正确做法是：登录一次 → 保存会话 Cookie → 之后一直复用，失效了再更新。

1. 浏览器登录 pintia.cn（正常过验证码），打开任意题目页；
2. F12 -> Network，随便点一个 pintia.cn 的请求，右键 "Copy request headers"；
3. 存成 headers.txt（`Key: Value` 每行一个，至少要有含 PTASession 的 Cookie），然后：

   python tools/pta/pta_crawl.py login --headers headers.txt

   会话会被 DPAPI 加密存到 `~/.pta/session.json`（仓库外，只有当前 Windows 用户能解开）。

常用命令
--------
# 保存会话（三种来源任选）
python tools/pta/pta_crawl.py login --headers headers.txt
python tools/pta/pta_crawl.py login --cookie "PTASession=xxxxxxxx"
python tools/pta/pta_crawl.py login --email you@example.com     # 密码登录；多半被验证码挡

# 保存后就不用再管 Cookie，直接抓
python tools/pta/pta_crawl.py dump --ps 2129757115693887488 --types 6,7

# 也可以临时指定，不落盘
python tools/pta/pta_crawl.py dump --ps ... --headers headers.txt
python tools/pta/pta_crawl.py dump --ps ... --cookie "PTASession=xxx"

# 看一眼这个题目集下有哪些题（不落盘）
python tools/pta/pta_crawl.py list --ps 2129757115693887488 --types 6,7

# 渲染：离线把 raw/ 里的 JSON 拼成页面（字段对不上时可以反复改脚本再跑，不再联网）
python tools/pta/pta_crawl.py render --ps 2129757115693887488 \
    --out content/post/pta/8-2 --title "8.2 指针与字符串" --slug pta/8-2

# 查看某个 JSON 的字段结构（排查字段映射用）
python tools/pta/pta_crawl.py inspect --file tools/pta/raw/2129757115693887488/2129757115710664704-detail.json

流程说明
--------
login  保存/更新会话（校验通过才落盘），凭据加密存仓库外
dump   联网抓取，一题一个 detail.json + 一个 submission.json
render 完全离线，只读 raw/ 目录；生成的页面里解析位置留 <!-- 待补写解析 --> 注释
解析本身仍按 docs/pta-write-spec.md 手写或交给模型，本脚本只负责题面、代码和排版。

注意
----
- 只用于抓自己的账号看自己的作业；分享脚本时别带上 ~/.pta/ 里的文件。
- 账号开了短信二次验证（MFA）时，密码登录同样走不通，只能保存会话。
"""

from __future__ import annotations

import argparse
import base64
import datetime as _dt
import getpass
import html
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from html.parser import HTMLParser

BASE = "https://pintia.cn"
PASSPORT = "https://passport.pintia.cn"   # 身份服务：登录、当前用户都在这个域名下

# 接口路径：与 PTA 前端保持一致，接口若变动只改这里
API_LIST = "/api/problem-sets/{ps}/exam-problem-list"      # ?examId=&problemType=&page=&limit=
API_TYPES = "/api/problem-sets/{ps}/exam-problem-types"    # 兜底列表，一次返回全部题型
API_DETAIL = "/api/problem-sets/{ps}/exam-problems/{psp}"
API_LAST = "/api/problem-sets/{ps}/last-submissions"       # ?problemType=&problemSetProblemId=&targetUserId=
API_EXAMS = "/api/problem-sets/{ps}/exams"
API_PS = "/api/problem-sets/{ps}"
API_SUB_FILE = "/api/submissions/{sid}/file"
API_DRAFT = "/api/problem-sets/problems/{psp}/exam-draft"  # 编辑器里保存的答案（考试进行中也可读）
API_LOGIN = "/api/users/sessions"                  # POST {email|phone, password, rememberMe}
API_STUDENT_LOGIN = "/api/student-users/sessions"  # POST {organizationId, studentNumber, name, password}

# 题目类型：URL 里的 type/6 是函数题，type/7 是编程题
TYPE_NAMES = {
    # ordinal 即 URL 里 /exam/problems/type/{n} 的编号（从前端 bundle 的题型定义块逆出）
    "3": "MULTIPLE_CHOICE_MORE_THAN_ONE_ANSWER",
    "4": "FILL_IN_THE_BLANK",
    "5": "FILL_IN_THE_BLANK_FOR_PROGRAMMING",
    "6": "CODE_COMPLETION",     # 函数题
    "7": "PROGRAMMING",         # 编程题
    "8": "SUBJECTIVE",
    "9": "MULTIPLE_FILE",
    "10": "SQL_PROGRAMMING",
}

DEFAULT_HEADERS = {
    "Accept": "application/json, text/plain, */*",
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/131.0 Safari/537.36"
    ),
    "Referer": BASE + "/",
}


# --------------------------------------------------------------------------- #
# 网络
# --------------------------------------------------------------------------- #
def load_headers(path: str | None, cookie: str | None) -> dict[str, str]:
    """读取 headers.txt。支持两种格式：JSON 对象，或每行 `Key: Value`。"""
    hdrs = dict(DEFAULT_HEADERS)
    if path:
        with open(path, "r", encoding="utf-8") as f:
            raw = f.read().strip()
        if raw.startswith("{"):
            hdrs.update({k: str(v) for k, v in json.loads(raw).items()})
        else:
            name = None
            for line in raw.splitlines():
                if not line.strip():
                    continue
                if re.match(r"^[A-Za-z0-9-]+:\s?", line):
                    name, _, value = line.partition(":")
                    name, value = name.strip(), value.strip()
                    hdrs[name] = value
                elif name and line.startswith((" ", "\t")):
                    hdrs[name] += " " + line.strip()
    if cookie:
        hdrs["Cookie"] = cookie.strip()
    # 浏览器复制过来的头里这几项会干扰 urllib，直接丢掉
    for bad in ("Host", "Content-Length", "Connection", "Accept-Encoding"):
        hdrs.pop(bad, None)
    if not any(k.lower() == "cookie" for k in hdrs):
        print("[!] 提示：headers 里没有 Cookie，多半会 401。请确认复制的是登录后的请求头。", file=sys.stderr)
    return hdrs


def http_get(url: str, headers: dict[str, str], params: dict | None = None,
             retries: int = 3, quiet: bool = False) -> tuple[int, str]:
    if params:
        url = url + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers=headers, method="GET")
    last_err = None
    for attempt in range(retries):
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                return resp.status, resp.read().decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            body = e.read().decode("utf-8", "replace")
            if e.code in (401, 403):
                if not quiet:
                    print(f"[!] {e.code} {url}\n    {body[:160]}\n"
                          f"    -> Cookie 可能过期，重新从浏览器复制请求头。", file=sys.stderr)
                return e.code, body
            last_err = f"HTTP {e.code}"
        except Exception as e:  # 超时、断网等
            last_err = repr(e)
        time.sleep(1.2 * (attempt + 1))
    if not quiet:
        print(f"[!] 请求失败 {url} ({last_err})", file=sys.stderr)
    return 0, ""


def get_json(url: str, headers: dict[str, str], params: dict | None = None,
             quiet: bool = False) -> dict | None:
    code, body = http_get(url, headers, params, quiet=quiet)
    if code != 200:
        return None
    try:
        return json.loads(body)
    except json.JSONDecodeError:
        return None


# --------------------------------------------------------------------------- #
# 凭据与登录
# --------------------------------------------------------------------------- #
SESSION_DEFAULT = os.path.join(os.path.expanduser("~"), ".pta", "session.json")
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _inside_repo(path: str) -> bool:
    try:
        return os.path.commonpath([os.path.abspath(path), REPO_ROOT]) == REPO_ROOT
    except ValueError:      # 不同盘符
        return False


def _dpapi(data: bytes, protect: bool) -> bytes:
    """Windows DPAPI：只有当前用户能解开，不需要自己管密钥。"""
    if os.name != "nt":
        raise OSError("DPAPI 只在 Windows 上可用")
    import ctypes
    from ctypes import wintypes

    class DATA_BLOB(ctypes.Structure):
        _fields_ = [("cbData", wintypes.DWORD),
                    ("pbData", ctypes.POINTER(ctypes.c_char))]

    buf = ctypes.create_string_buffer(data, len(data))
    blob_in = DATA_BLOB(len(data), ctypes.cast(buf, ctypes.POINTER(ctypes.c_char)))
    blob_out = DATA_BLOB(0, None)
    crypt = ctypes.windll.crypt32
    fn = crypt.CryptProtectData if protect else crypt.CryptUnprotectData
    if not fn(ctypes.byref(blob_in), None, None, None, None, 0, ctypes.byref(blob_out)):
        raise OSError("DPAPI 调用失败")
    try:
        return ctypes.string_at(blob_out.pbData, blob_out.cbData)
    finally:
        ctypes.windll.kernel32.LocalFree(blob_out.pbData)


def _store(path: str, payload: dict) -> str:
    """把 dict 里的 secret 字段加密后落盘，统一走仓库外 + DPAPI。"""
    path = os.path.abspath(os.path.expanduser(path))
    if _inside_repo(path):
        raise SystemExit(f"[!] 拒绝把凭据写进仓库：{path}\n"
                         f"    这个仓库是公开站点，换到仓库外（默认放 ~/.pta/）。")
    os.makedirs(os.path.dirname(path), exist_ok=True)
    secret = payload.pop("secret")
    if os.name == "nt":
        payload["secret"] = "dpapi:" + base64.b64encode(_dpapi(secret.encode(), True)).decode()
    else:
        payload["secret"] = "plain:" + base64.b64encode(secret.encode()).decode()
    payload["saved_at"] = _dt.datetime.now().isoformat(timespec="seconds")
    with open(path, "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    try:
        os.chmod(path, 0o600)
    except OSError:
        pass
    return path


def _read_secret(path: str) -> str | None:
    path = os.path.abspath(os.path.expanduser(path))
    if not os.path.exists(path):
        return None
    try:
        data = json.load(open(path, encoding="utf-8"))
        secret = data.get("secret", "")
        if secret.startswith("dpapi:"):
            return _dpapi(base64.b64decode(secret[6:]), False).decode("utf-8")
        if secret.startswith("plain:"):
            return base64.b64decode(secret[6:]).decode("utf-8")
    except Exception as e:
        print(f"[!] 读不出 {path}（{e}），重新 login 一次。", file=sys.stderr)
    return None


def save_session(cookie: str, path: str = SESSION_DEFAULT, user: str = "") -> str:
    return _store(path, {"kind": "session", "user": user, "secret": cookie})


def load_session(path: str = SESSION_DEFAULT) -> str | None:
    return _read_secret(path)


def whoami(cookie: str) -> dict | None:
    """用会话 Cookie 问一下 /api/u/current，能拿到用户就说明会话有效。"""
    hdrs = load_headers(None, cookie)
    code, body = http_get(PASSPORT + "/api/u/current", hdrs, quiet=True)
    if code != 200 or not body.strip().startswith("{"):
        return None
    try:
        data = json.loads(body)
    except json.JSONDecodeError:
        return None
    return data if deep_find(data, ("id", "userId", "nickname", "email")) else None


def _extract_cookie(set_cookies: list[str], names=("PTASession", "SESSION", "JSESSIONID")) -> str | None:
    for raw in set_cookies:
        for name in names:
            m = re.search(rf"(?:^|;\s*){name}=([^;]+)", raw)
            if m:
                return f"{name}={m.group(1)}"
    return None


def login(email: str, password: str, student: bool = False, org: str | None = None,
          number: str | None = None, name: str | None = None, quiet: bool = False) -> str | None:
    """POST 登录接口，返回可直接放进 Cookie 头的字符串。"""
    hdrs = dict(DEFAULT_HEADERS)
    hdrs.update({"Content-Type": "application/json;charset=UTF-8",
                 "Origin": BASE, "Referer": BASE + "/"})
    if student:
        url = PASSPORT + API_STUDENT_LOGIN
        payload = {"organizationId": org or "", "organizationCode": org or "",
                   "studentNumber": number or "", "name": name or "", "password": password}
    else:
        url = PASSPORT + API_LOGIN
        key = "phone" if re.fullmatch(r"1\d{10}", email or "") else "email"
        payload = {key: email, "password": password, "rememberMe": True}

    req = urllib.request.Request(url, data=json.dumps(payload).encode("utf-8"),
                                 headers=hdrs, method="POST")
    try:
        with urllib.request.urlopen(req, timeout=20) as resp:
            cookies = resp.headers.get_all("Set-Cookie") or []
    except urllib.error.HTTPError as e:
        detail = e.read().decode("utf-8", "replace")
        if not quiet:
            print(f"[!] 登录失败（HTTP {e.code}）：{detail[:240]}", file=sys.stderr)
            low = detail.lower()
            if "captcha" in low or "randstr" in low:
                print("    -> PTA 登录接口要过腾讯验证码（randStr/ticket），脚本不绕过它。\n"
                      "       请在浏览器登录后保存会话：\n"
                      "       python tools/pta/pta_crawl.py login --headers headers.txt",
                      file=sys.stderr)
            elif "mfa" in low or "verify" in low:
                print("    -> 账号开了二次验证，密码登录走不通，同样改用会话 Cookie。",
                      file=sys.stderr)
        return None
    except Exception as e:
        if not quiet:
            print(f"[!] 登录请求出错：{e}", file=sys.stderr)
        return None

    cookie = _extract_cookie(cookies)
    if not cookie and not quiet:
        print("[!] 登录响应没有下发 PTASession，可能被二次验证或风控拦下了。", file=sys.stderr)
    return cookie


def resolve_auth(args) -> dict[str, str]:
    """优先级：显式 headers/cookie > 已保存会话 > 账号密码（可能被验证码拦住）。"""
    if getattr(args, "headers", None):
        return load_headers(args.headers, None)
    if getattr(args, "cookie", None):
        return load_headers(None, args.cookie)

    session_path = getattr(args, "session", None) or SESSION_DEFAULT
    if not getattr(args, "no_auto_login", False):
        cookie = load_session(session_path)
        if cookie:
            if whoami(cookie):
                print("[*] 复用已保存的会话。")
                return load_headers(None, cookie)
            print("[!] 保存的会话已失效（Cookie 过期或被踢），重新跑一次 login --headers。",
                  file=sys.stderr)

    email = getattr(args, "email", None) or os.environ.get("PTA_EMAIL")
    if email and not getattr(args, "no_auto_login", False):
        pwd = os.environ.get("PTA_PASSWORD") or getpass.getpass(f"{email} 的密码（不回显）：")
        cookie = login(email, pwd)
        if cookie:
            return load_headers(None, cookie)

    print("[!] 没有可用的鉴权信息，二选一：\n"
          "    1) 保存会话：python tools/pta/pta_crawl.py login --headers headers.txt\n"
          "    2) 临时指定：--headers headers.txt 或 --cookie \"PTASession=...\"",
          file=sys.stderr)
    return load_headers(None, None)


# --------------------------------------------------------------------------- #
# JSON 取值：字段名不完全确定，按候选名深度优先找
# --------------------------------------------------------------------------- #
def deep_find(obj, names: tuple[str, ...], max_depth: int = 8):
    """按 key 名（忽略大小写）深度优先找第一个值。"""
    target = {n.lower() for n in names}

    def walk(node, depth):
        if depth > max_depth:
            return None
        if isinstance(node, dict):
            for k, v in node.items():
                if k.lower() in target and isinstance(v, (str, int, float)):
                    return v
            for v in node.values():
                got = walk(v, depth + 1)
                if got is not None:
                    return got
        elif isinstance(node, list):
            for item in node:
                got = walk(item, depth + 1)
                if got is not None:
                    return got
        return None

    return walk(obj, 0)


def walk_keys(obj, prefix: str = "", depth: int = 0, max_depth: int = 4, out=None):
    """打印 JSON 的 key 结构，用于排查字段映射。"""
    out = out if out is not None else []
    if depth > max_depth:
        return out
    if isinstance(obj, dict):
        for k, v in obj.items():
            kind = type(v).__name__
            preview = ""
            if isinstance(v, str):
                preview = " = " + (v[:60].replace("\n", " ") + ("..." if len(v) > 60 else ""))
            out.append(f"{'  ' * depth}{k} ({kind}){preview}")
            walk_keys(v, prefix + k + ".", depth + 1, max_depth, out)
    elif isinstance(obj, list):
        if obj:
            out.append(f"{'  ' * depth}[{len(obj)} items]")
            walk_keys(obj[0], prefix, depth + 1, max_depth, out)
    return out


def looks_like_code(s: str) -> bool:
    if not isinstance(s, str) or len(s) < 20:
        return False
    hits = ("#include", "int main", "scanf(", "printf(", "void ", "return ")
    return ("\n" in s) and sum(k in s for k in hits) >= 1


def extract_code(obj) -> str | None:
    """在提交 JSON 里找源码。常见字段：code / source / programContent / content。"""
    cand = deep_find(obj, ("code", "source", "programContent", "content", "program"))
    if isinstance(cand, str) and looks_like_code(cand):
        return cand
    # 兜底：任意一个像源码的长字符串
    def scan(node, depth=0):
        if depth > 8:
            return None
        if isinstance(node, str) and looks_like_code(node):
            return node
        if isinstance(node, dict):
            for v in node.values():
                got = scan(v, depth + 1)
                if got:
                    return got
        if isinstance(node, list):
            for v in node:
                got = scan(v, depth + 1)
                if got:
                    return got
        return None
    return scan(obj)


# --------------------------------------------------------------------------- #
# HTML -> Markdown
# --------------------------------------------------------------------------- #
BLOCK_TAGS = {"p", "div", "section", "article", "h1", "h2", "h3", "h4", "h5", "h6", "pre", "ul", "ol", "table"}
HEADING_TAGS = {"h1", "h2", "h3", "h4", "h5", "h6"}


class HtmlToMd(HTMLParser):
    """够用的子集：段落、加粗、行内代码、代码块、列表、图片、链接、换行。"""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.buf: list[str] = []
        self.pre_buf: list[str] = []
        self.in_pre = False
        self.list_depth = 0
        self.table_rows: list[list[str]] | None = None
        self.row: list[str] | None = None
        self.cell: list[str] | None = None

    # --- 输出 ---
    def out(self, s: str):
        self.buf.append(s)

    def flush_breaks(self):
        text = "".join(self.buf)
        if text and not text.endswith("\n\n"):
            self.buf.append("\n\n" if not text.endswith("\n") else "\n")

    # --- 标签 ---
    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag == "pre":
            self.in_pre = True
            self.pre_buf = []
        elif tag == "br":
            self.out("\n" if self.in_pre else "  \n")
        elif tag in ("strong", "b"):
            self.out("**")
        elif tag in ("em", "i"):
            self.out("*")
        elif tag == "code" and not self.in_pre:
            self.out("`")
        elif tag in BLOCK_TAGS:
            if tag in HEADING_TAGS:
                self.flush_breaks()
            if tag in ("ul", "ol"):
                self.list_depth += 1
                self.flush_breaks()
            elif tag == "table":
                self.table_rows = []
                self.flush_breaks()
        elif tag == "tr":
            self.row = []
        elif tag in ("td", "th"):
            self.cell = []
        elif tag == "img":
            alt = a.get("alt", "")
            src = a.get("src", "")
            if src:
                self.out(f"![{alt}]({src})")
        elif tag == "a":
            href = a.get("href", "")
            if href.startswith("http"):
                self.out("[")

    def handle_endtag(self, tag):
        if tag == "pre":
            self.in_pre = False
            code = "".join(self.pre_buf).strip("\n")
            self.pre_buf = []
            self.flush_breaks()
            self.out("```c\n" + code + "\n```\n\n")
        elif tag in ("strong", "b"):
            self.out("**")
        elif tag in ("em", "i"):
            self.out("*")
        elif tag == "code" and not self.in_pre:
            self.out("`")
        elif tag in ("ul", "ol"):
            self.list_depth = max(0, self.list_depth - 1)
            self.out("\n")
        elif tag == "li":
            self.out("\n")
        elif tag == "tr" and self.table_rows is not None and self.row is not None:
            self.table_rows.append(self.row)
            self.row = None
        elif tag in ("td", "th") and self.cell is not None and self.row is not None:
            self.row.append(" ".join("".join(self.cell).split()))
            self.cell = None
        elif tag == "table" and self.table_rows is not None:
            self.out(self.render_table(self.table_rows))
            self.table_rows = None
        elif tag in BLOCK_TAGS:
            self.flush_breaks()

    def handle_data(self, data):
        if self.in_pre:
            self.pre_buf.append(data)
            return
        if self.cell is not None:
            self.cell.append(data)
            return
        text = data.replace("\u00a0", " ")
        if self.list_depth and text.strip():
            # 列表项：li 内文本前面加 "- "
            tail = "".join(self.buf)
            if tail.endswith("\n") or tail == "":
                self.out("- ")
        if text.strip() or " " in text:
            self.out(re.sub(r"\s+", " ", text) if not self.list_depth else text.strip("\n"))

    @staticmethod
    def render_table(rows: list[list[str]]) -> str:
        if not rows:
            return ""
        # PTA 的样例框常被渲染成"行号 + 内容"的两列表格，还有 [ in ] / [ out ] 表头，
        # 这种直接还原成代码块，才符合本站"样例统一用 ```c"的规范
        cleaned = [r for r in rows
                   if not (len(r) == 1 and re.fullmatch(r"\[\s*(in|out|样例)\s*\]", r[0], re.I))]
        if cleaned and all(len(r) == 2 and r[0].strip().isdigit() for r in cleaned):
            body = "\n".join(r[1].rstrip() for r in cleaned).strip("\n")
            return "```c\n" + body + "\n```\n\n"
        # 只有一列的多半是"输出格式模板"，也放进代码块
        if cleaned and all(len(r) == 1 for r in cleaned):
            body = "\n".join(r[0].rstrip() for r in cleaned if r[0].strip())
            if body.strip():
                return "```c\n" + body.strip("\n") + "\n```\n\n"
        rows = cleaned or rows
        width = max(len(r) for r in rows)
        rows = [r + [""] * (width - len(r)) for r in rows]
        lines = ["| " + " | ".join(rows[0]) + " |",
                 "| " + " | ".join(["---"] * width) + " |"]
        for r in rows[1:]:
            lines.append("| " + " | ".join(r) + " |")
        return "\n".join(lines) + "\n\n"


HTML_BLOCK_RE = re.compile(
    r"<(p|div|pre|h[1-6]|ul|ol|table|br|strong|em|td|tr)\b", re.I)


def html_to_md(raw: str) -> str:
    if not raw:
        return ""
    # 新版 PTA 的 content 本身就是 Markdown，里面除了 #include <stdio.h>
    # 这类尖括号外没有真 HTML 标签，直接透传（否则 <stdio.h> 会被当标签吃掉）。
    if not HTML_BLOCK_RE.search(raw):
        return normalize_content(raw.strip())
    p = HtmlToMd()
    p.feed(raw)
    md = "".join(p.buf)
    md = html.unescape(md)
    md = re.sub(r"[ \t]+\n", lambda m: "\n" if m.group(0).strip() else m.group(0), md)
    md = re.sub(r"\n{3,}", "\n\n", md)
    return normalize_content(md.strip())


def normalize_content(md: str) -> str:
    """把 PTA 自带的 Markdown 题面规范成仓库格式：
    ### 小标题 → **粗体**：；代码围栏统一 ```c；裁判测试程序样例整段不保留（同 8-2 页面）。"""
    lines = md.splitlines()
    out: list[str] = []
    in_code = False
    swallow_blanks = False     # 粗体小标题后不留空行，直接接代码块/正文
    dropping = False           # 正在丢弃裁判测试程序样例小节
    for ln in lines:
        s = ln.strip()
        if in_code:
            if dropping:
                if s == "```":
                    in_code = False
                continue
            out.append(ln)
            if s == "```":
                in_code = False
            continue
        if s.startswith("```"):
            in_code = True
            swallow_blanks = False
            if dropping:
                continue
            out.append("```c")
            continue
        # PTA 把行内数学也写成 $$...$$，嵌在正文里会被渲染成块级公式；
        # 站内行内公式的写法是 \(...\)（markup.toml 的 passthrough 只配了这对）。
        # 整行只有公式时才保留 $$（真正的块级公式），否则转成 \(...\)。
        if not in_code and "$$" in s and s.count("$$") % 2 == 0 \
           and s.replace("$$", "").strip():
            ln = re.sub(r"\$\$([^$]+?)\$\$", lambda x: "\\(" + x.group(1) + "\\)", ln)
        m = re.match(r"^#{1,6}\s*(.+?)\s*[：:]?\s*$", s)
        if m:
            label = m.group(1).rstrip("：:")
            if label.startswith("裁判测试程序样例"):
                dropping = True
                swallow_blanks = False
                continue
            dropping = False
            out.append(f"**{label}**：  " if label in BOLD_2SP else f"**{label}**：")
            swallow_blanks = True
            continue
        if dropping and not s:
            continue
        if s:
            dropping = False
        if not s:
            if swallow_blanks:
                continue
            out.append(ln)
            continue
        swallow_blanks = False
        out.append(space_inline_code(ln))
    # 代码块开着到结尾（残缺输入）：兜底补闭合
    if in_code and not dropping:
        out.append("```")
    return "\n".join(out).strip()


# **格式类标题**：  后面两个空格（正文紧跟）；样例类标题后面直接接代码块，不加空格
BOLD_2SP = frozenset({"函数接口定义", "输入格式", "输出格式"})

_CJK = r"[\u4e00-\u9fff]"
_CJK_PUNCT = "。，；：！？、）】》”"


def space_inline_code(ln: str) -> str:
    """行内代码两侧若是汉字，补一个空格（对齐站内行文风格）。"""
    if ln.strip().startswith("```"):
        return ln
    seg = ln.split("`")
    if len(seg) < 3 or len(seg) % 2 == 0:
        return ln
    out = ""
    for i, s in enumerate(seg):
        if i % 2 == 1:                       # 行内代码本身
            out += "`" + s + "`"
            nxt = seg[i + 1] if i + 1 < len(seg) else ""
            if nxt and re.match(_CJK, nxt) and not nxt[0].isspace():
                out += " "
        else:                                # 普通文本段
            out += s
            if i + 1 < len(seg) and s and re.search(_CJK + r"$", s) \
               and not s.endswith(" "):
                out += " "                   # 汉字后接代码
    return out


SECTION_LABELS = (
    "输入格式", "输出格式", "输入样例", "输出样例", "输入样例1", "输出样例1",
    "输入样例2", "输出样例2", "函数接口定义", "裁判测试程序样例", "输入格式:", "输出格式:",
)


def polish(md: str) -> str:
    """按站点规范修整：小标题加粗 + 两个空格换行，压掉多余空行。"""
    lines, out = md.split("\n"), []
    for line in lines:
        s = line.strip()
        bare = s.replace("*", "").rstrip("：:").strip()
        if bare in SECTION_LABELS or re.fullmatch(r"(输入|输出)(格式|样例)\s*\d*", bare):
            out.append(f"**{bare}**：  ")
            continue
        out.append(line.rstrip())
    text = "\n".join(out)
    text = re.sub(r"\n{3,}", "\n\n", text)
    # 代码块前后补空行
    text = re.sub(r"(?<!\n)\n```", "\n\n```", text)
    text = re.sub(r"```\n(?!\n)", "```\n\n", text)
    # 小标题紧跟正文/代码块，不留空行（**输入格式**：  + 内容），必须在补空行之后做
    text = re.sub(r"(\*\*[^\n*]{1,12}\*\*：  )\n\n+", r"\1\n", text)
    # 代码块内部去掉结尾多余空行
    text = re.sub(r"```c\n([\s\S]*?)\n+```", lambda m: "```c\n" + m.group(1).rstrip() + "\n```", text)
    return text.strip()


# --------------------------------------------------------------------------- #
# 抓取
# --------------------------------------------------------------------------- #
def resolve_exam_id(ps: str, headers: dict[str, str], given: str | None) -> str | None:
    """exam-problem-list 需要 examId；先看题目集详情，再退到 exams 列表，最后交给 --exam-id。"""
    if given:
        return given
    detail = get_json(BASE + API_PS.format(ps=ps), headers, quiet=True)
    if detail:
        found = deep_find(detail, ("examId", "exam_id"))
        if found:
            return str(found)
    data = get_json(BASE + API_EXAMS.format(ps=ps), headers, quiet=True)
    if not data:
        return None
    exams = data if isinstance(data, list) else data.get("exams") or data.get("exam") or []
    if isinstance(exams, dict):     # 单对象 {"exam": {...}}，或 {"exams": {"content": [...]}}
        exams = exams.get("content") or [exams]
    for e in exams:
        if isinstance(e, dict) and e.get("id"):
            return str(e["id"])
    return None


def list_problems(ps: str, headers: dict[str, str], types: list[str],
                  exam_id: str | None) -> list[dict]:
    found: list[dict] = []
    for t in types:
        names = [TYPE_NAMES.get(t, t), t]
        if TYPE_NAMES.get(t) == "CODE_COMPLETION":
            names.append("FUNCTION")    # 兼容旧题目集里函数题的旧类型名
        for ptype in names:
            items = []
            page = 0
            while True:
                data = get_json(BASE + API_LIST.format(ps=ps), headers, {
                    "examId": exam_id or "", "problemType": ptype,
                    "page": page, "limit": 50,
                })
                if not data:
                    break
                batch = data.get("problemSetProblems") or data.get("problems") or data.get("content") or []
                if not batch:
                    break
                items.extend(batch)
                total = data.get("total")
                page += 1
                if not total or len(items) >= int(total) or page > 10:
                    break
                time.sleep(0.4)
            if items:
                found.extend(items)
                break
        time.sleep(0.4)
    # 去重（同一题可能被两种写法各查一次）
    seen, uniq = set(), []
    for it in found:
        pid = str(it.get("id") or it.get("problemSetProblemId") or "")
        if pid and pid not in seen:
            seen.add(pid)
            uniq.append(it)
    if uniq:
        return uniq
    # 兜底：有些题目集（type=EXERCISE 的考试卷）exam-problem-list 恒为空，
    # 全量列表要退到 exam-problem-types（一次返回所有题型，带 label/title/type/id）。
    data = get_json(BASE + API_TYPES.format(ps=ps), headers)
    if not data:
        return []
    out = [it for it in (data.get("labels") or data.get("problemTypes") or [])
           if isinstance(it, dict)]
    if types and out:
        want = {TYPE_NAMES.get(x, x) for x in types} | set(types)
        matched = [it for it in out if str(it.get("type") or it.get("problemType") or "") in want]
        if matched:
            return matched
        kinds = ", ".join(sorted({str(it.get("type") or it.get("problemType") or "") for it in out}))
        print(f"[*] 指定的题型 {types} 在兜底列表里没有匹配（这套题的题型：{kinds}），返回全部题目。",
              file=sys.stderr)
    return out


def dump(ps: str, headers: dict[str, str], types: list[str], raw_dir: str,
         exam_id: str | None, with_code: bool) -> list[dict]:
    os.makedirs(raw_dir, exist_ok=True)
    items = list_problems(ps, headers, types, exam_id)
    if not items:
        print("[!] 没拿到题目列表。检查 --types、--exam-id，或 headers 是否失效。", file=sys.stderr)
        return []
    print(f"共 {len(items)} 题，开始抓取……")
    meta = []
    for idx, it in enumerate(items, 1):
        psp = str(it.get("id") or it.get("problemSetProblemId"))
        label = it.get("label") or it.get("problemSetProblemLabel") or ""
        title = it.get("title") or (it.get("problem") or {}).get("title") or ""
        ptype = it.get("problemType") or it.get("type") or ""
        print(f"  [{idx}/{len(items)}] {label} {title}")

        detail = get_json(BASE + API_DETAIL.format(ps=ps, psp=psp), headers)
        if detail:
            _write_json(os.path.join(raw_dir, f"{psp}-detail.json"), detail)
        time.sleep(0.35)

        code = None
        if with_code:
            sub = get_json(BASE + API_LAST.format(ps=ps), headers, {
                "problemSetProblemId": psp, "problemType": ptype,
            })
            if sub:
                _write_json(os.path.join(raw_dir, f"{psp}-submission.json"), sub)
                code = extract_code(sub)
                if code is None:
                    sid = deep_find(sub, ("submissionId", "id"))
                    if sid:
                        code = fetch_submission_file(str(sid), headers)
                        if code:
                            _write_json(os.path.join(raw_dir, f"{psp}-submission.json"),
                                        {"code": code})
            time.sleep(0.35)
            # 考试进行中的题目集：last-submissions 为空、源码文件 403，
            # 但编辑器草稿随时可读，用它兜底。
            if not code:
                code = fetch_draft_code(psp, ptype, headers)
                if code:
                    _write_json(os.path.join(raw_dir, f"{psp}-submission.json"),
                                {"code": code, "source": "exam-draft"})
                    print(f"      用编辑器草稿补上了代码")

        meta.append({"psp": psp, "label": label, "title": title,
                     "problemType": ptype, "hasDetail": bool(detail), "hasCode": bool(code)})
    _write_json(os.path.join(raw_dir, "_index.json"), meta)
    return meta


def fetch_draft_code(psp: str, ptype: str, headers: dict[str, str]) -> str | None:
    """读编辑器草稿：answer.detail.<题型>SubmissionDetail.program 就是当前代码。"""
    data = get_json(BASE + API_DRAFT.format(psp=psp), headers, quiet=True)
    if not data:
        return None
    detail = (data.get("answer") or {}).get("detail") or {}
    # 先按题型精确取，再兜底通用查找
    if ptype:
        node = detail.get(f"{ptype.lower()}SubmissionDetail") or {}
        prog = node.get("program") or node.get("content") or node.get("code")
        if isinstance(prog, str) and prog.strip():
            return prog
    return extract_code(data)


def fetch_submission_file(sid: str, headers: dict[str, str]) -> str | None:
    code, body = http_get(BASE + API_SUB_FILE.format(sid=sid), headers, quiet=True)
    if code != 200:
        return None
    try:
        data = json.loads(body)
        got = extract_code(data)
        return got or (data.get("code") if isinstance(data, dict) else None)
    except json.JSONDecodeError:
        return body if looks_like_code(body) or body.strip() else None


def _write_json(path: str, obj):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(obj, f, ensure_ascii=False, indent=2)


# --------------------------------------------------------------------------- #
# 渲染
# --------------------------------------------------------------------------- #
FRONT_MATTER = """---
title: "{title}"
description: 
date: {date}
slug: {slug}
categories:
    - pta
tags:
# comments: true
# draft: true
math: true
build:
    list: always    # Change to "never" to hide the page from the list
---
"""


def load_raw(raw_dir: str) -> list[dict]:
    index_path = os.path.join(raw_dir, "_index.json")
    if os.path.exists(index_path):
        entries = json.load(open(index_path, encoding="utf-8"))
    else:  # 没有索引就按文件名推
        entries = []
        for name in sorted(os.listdir(raw_dir)):
            m = re.match(r"(.+)-detail\.json$", name)
            if m:
                entries.append({"psp": m.group(1), "label": "", "title": ""})
    problems = []
    for e in entries:
        psp = e["psp"]
        dpath = os.path.join(raw_dir, f"{psp}-detail.json")
        spath = os.path.join(raw_dir, f"{psp}-submission.json")
        detail = json.load(open(dpath, encoding="utf-8")) if os.path.exists(dpath) else None
        sub = json.load(open(spath, encoding="utf-8")) if os.path.exists(spath) else None
        problems.append({
            "psp": psp,
            "label": e.get("label") or _pick(detail, ("label", "problemSetProblemLabel")) or "",
            "title": e.get("title") or _pick(detail, ("title", "name")) or "",
            "description": _pick(detail, ("description", "content", "problemDescription")) or "",
            "code": extract_code(sub) if sub else None,
        })
    problems.sort(key=lambda p: _label_key(p["label"]))
    return problems


def _pick(detail, names) -> str:
    if not detail:
        return ""
    v = deep_find(detail, names)
    return v if isinstance(v, str) else ""


def _label_key(label: str):
    m = re.match(r"(\d+)\D+(\d+)", label or "")
    return (int(m.group(1)), int(m.group(2))) if m else (99, 99)


def render(ps: str, raw_dir: str, out_dir: str, title: str, slug: str,
           date: str | None, force: bool) -> None:
    problems = load_raw(raw_dir)
    if not problems:
        print(f"[!] {raw_dir} 里没有可用的 JSON，先跑 dump。", file=sys.stderr)
        return
    index_path = os.path.join(out_dir, "index.md")
    if os.path.exists(index_path) and not force:
        print(f"[!] {index_path} 已存在，加 --force 覆盖。", file=sys.stderr)
        return

    now = date or _dt.datetime.now().astimezone().strftime("%Y-%m-%dT%H:%M:%S%z")
    now = re.sub(r"([+-]\d{2})(\d{2})$", r"\1:\2", now)
    parts = [FRONT_MATTER.format(title=title, date=now, slug=slug).rstrip("\n")]
    todo = []
    for p in problems:
        body = polish(html_to_md(p["description"]))
        code = (p["code"] or "").strip("\n")
        block = [f"## {p['label']} {p['title']}".strip(), "", body, "",
                 "**解析**：  ", "", "<!-- 待补写解析（见 docs/pta-write-spec.md） -->", ""]
        if code:
            block += ["**完整代码**：", "```c", code, "```", ""]
        else:
            block += ["**完整代码**：", "```c", "/* 没抓到提交代码，粘贴到这里 */", "```", ""]
            todo.append(f"{p['label']} {p['title']}：缺代码")
        if "<!--" in body or not body:
            todo.append(f"{p['label']} {p['title']}：题面为空，检查 detail.json 字段")
        parts.append("\n".join(block))
    os.makedirs(out_dir, exist_ok=True)
    with open(index_path, "w", encoding="utf-8") as f:
        f.write("\n".join(parts).rstrip() + "\n")
    print(f"已写入 {index_path}（{len(problems)} 题）")
    if todo:
        print("待处理：")
        for t in todo:
            print("  - " + t)


# --------------------------------------------------------------------------- #
# CLI
# --------------------------------------------------------------------------- #
def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="PTA 题目抓取 / Hugo 题解页生成")
    sub = ap.add_subparsers(dest="cmd", required=True)

    def common(p):
        p.add_argument("--ps", required=True, help="题目集 id，URL 里 problem-sets/ 后面那串")
        p.add_argument("--headers", help="从浏览器复制的请求头文件（Key: Value 每行一个）")
        p.add_argument("--cookie", help="也可直接传 Cookie 字符串")
        p.add_argument("--email", help="账号；配合 PTA_PASSWORD 或交互输入尝试密码登录")
        p.add_argument("--session", help=f"会话文件，默认 {SESSION_DEFAULT}")
        p.add_argument("--no-auto-login", action="store_true", help="不使用保存的会话")
        p.add_argument("--raw-dir", help="JSON 目录，默认 tools/pta/raw/<ps>")

    p_list = sub.add_parser("list", help="只列题目")
    common(p_list)
    p_list.add_argument("--types", default="6,7", help="题目类型，逗号分隔，默认 6,7")
    p_list.add_argument("--exam-id", help="考试 id，一般不用填，脚本会自己取")

    p_dump = sub.add_parser("dump", help="抓取 JSON 和提交代码")
    common(p_dump)
    p_dump.add_argument("--types", default="6,7")
    p_dump.add_argument("--exam-id")
    p_dump.add_argument("--no-code", action="store_true", help="不抓提交代码")

    p_render = sub.add_parser("render", help="离线渲染成 md")
    p_render.add_argument("--ps", required=True)
    p_render.add_argument("--raw-dir")
    p_render.add_argument("--out", required=True, help="输出目录，如 content/post/pta/8-2")
    p_render.add_argument("--title", required=True)
    p_render.add_argument("--slug", required=True)
    p_render.add_argument("--date", help="默认当前时间")
    p_render.add_argument("--force", action="store_true")

    p_ins = sub.add_parser("inspect", help="看 JSON 字段结构")
    p_ins.add_argument("--file", required=True)

    p_login = sub.add_parser("login", help="登录/保存会话（之后 dump 自动复用）")
    p_login.add_argument("--headers", help="从浏览器复制的请求头文件（推荐）")
    p_login.add_argument("--cookie", help="直接给 Cookie，如 \"PTASession=xxx\"")
    p_login.add_argument("--email", help="账号；没给 headers/cookie 时走密码登录（多半被验证码挡）")
    p_login.add_argument("--session", help=f"会话文件，默认 {SESSION_DEFAULT}")

    args = ap.parse_args(argv)

    if args.cmd == "inspect":
        data = json.load(open(args.file, encoding="utf-8"))
        print("\n".join(walk_keys(data)[:80]))
        return 0

    if args.cmd == "login":
        cookie = None
        if args.headers:
            cookie = load_headers(args.headers, None).get("Cookie")
        elif args.cookie:
            cookie = args.cookie.strip()
        else:
            email = args.email or input("账号（邮箱 / 手机号）：").strip()
            pwd = os.environ.get("PTA_PASSWORD") or getpass.getpass("密码（不回显）：")
            cookie = login(email, pwd)
        if not cookie:
            return 1

        me = whoami(cookie)
        if not me:
            print("[!] 校验接口没返回用户信息，无法确认这个 Cookie 是否有效；仍然保存。\n"
                  "    接着跑一次 list，如果报 401/403 就说明过期了，回浏览器重新复制。",
                  file=sys.stderr)
        path = save_session(cookie, args.session or SESSION_DEFAULT,
                            str(deep_find(me, ("nickname", "email", "id"))) if me else "")
        who = deep_find(me, ("nickname", "email", "id")) if me else ""
        print(f"[+] 会话已保存：{path}" + (f"（{who}）" if who else ""))
        print("    之后跑 dump / list 会自动复用；失效时再 login 一次即可。")
        return 0

    raw_dir = args.raw_dir or os.path.join("tools", "pta", "raw", args.ps)

    if args.cmd == "list":
        headers = resolve_auth(args)
        exam_id = resolve_exam_id(args.ps, headers, args.exam_id)
        items = list_problems(args.ps, headers, args.types.split(","), exam_id)
        for it in items:
            print(f"{it.get('label', ''):>6}  {it.get('title', ''):<30}  "
                  f"{it.get('problemType') or it.get('type') or ''}  score={it.get('score', '')}")
        print(f"共 {len(items)} 题")
        return 0

    if args.cmd == "dump":
        headers = resolve_auth(args)
        exam_id = resolve_exam_id(args.ps, headers, args.exam_id)
        dump(args.ps, headers, args.types.split(","), raw_dir, exam_id, not args.no_code)
        return 0

    if args.cmd == "render":
        render(args.ps, raw_dir, args.out, args.title, args.slug, args.date, args.force)
        return 0
    return 1


if __name__ == "__main__":
    sys.exit(main())
