#!/usr/bin/env python3
"""Friend Skill 网站后端：FastAPI + sqlite3，单服务同时提供 API 和前端静态页面。

数据：data/skill_hunter.db（month_* 表为抓取数据；month_categories / month_project_taxonomy 为分类打标结果）。
- 若 month_project_taxonomy 尚未写入，自动用内置关键词规则 + 前 50 样品做兜底分类和初评；
- 数据库文件变化（例如分类任务写入/替换了 db）时自动重新加载，无需重启。
站内数据（投票 / 评论 / 推荐帖）写入同一 db 的 site_votes / site_comments / site_submissions 表。
"""
from __future__ import annotations

import base64
import hashlib
import hmac
import json
import os
import re
import secrets
import sqlite3
import threading
import time
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Optional

from fastapi import FastAPI, HTTPException, Query, Request, Response
from fastapi.responses import FileResponse, JSONResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

BASE = Path(__file__).resolve().parent
DB_PATH = Path(os.environ.get("SKILL_HUNTER_DB", BASE / "data" / "skill_hunter.db"))
STATIC = BASE / "static"
TAXONOMY_DIR = Path(os.environ.get("SKILL_HUNTER_TAXONOMY", BASE.parent / "taxonomy"))
GH_META = BASE.parent / "x-github-ai-2026-11-18_2026-12-18" / "month" / "gh-meta.json"

TIERS = ["夯", "顶级", "人上人", "NPC", "拉完了"]
TIER_RANK = {t: i for i, t in enumerate(TIERS)}
BOTTOM = {"NPC", "拉完了"}
# 社区票达到这个数量后，当前档位才改由社区票决定（避免一两票就把「夯」项目投成 NPC 而折叠）
COMMUNITY_MIN_VOTES = int(os.environ.get("SKILL_HUNTER_COMMUNITY_MIN_VOTES", "5"))

# OAuth & 超级管理员配置（通过环境变量 / /opt/skill-hunter/.env 注入）
BASE_URL = os.environ.get("FRIEND_SKILL_BASE_URL", "https://skill.richlife.top").rstrip("/")
SESSION_SECRET = os.environ.get("FRIEND_SKILL_SESSION_SECRET", "") or secrets.token_urlsafe(32)
SESSION_COOKIE = "fs_session"
SESSION_TTL_DAYS = 30
OAUTH_STATE_TTL_SECONDS = 900  # 15 分钟

GOOGLE_CLIENT_ID = os.environ.get("GOOGLE_CLIENT_ID", "").strip()
GOOGLE_CLIENT_SECRET = os.environ.get("GOOGLE_CLIENT_SECRET", "").strip()
X_CLIENT_ID = os.environ.get("X_CLIENT_ID", "").strip()
X_CLIENT_SECRET = os.environ.get("X_CLIENT_SECRET", "").strip()

ADMIN_EMAILS = {e.strip().lower() for e in os.environ.get("ADMIN_EMAILS", "").split(",") if e.strip()}
ADMIN_X_HANDLES = {h.strip().lstrip("@").lower() for h in os.environ.get("ADMIN_X_HANDLES", "").split(",") if h.strip()}

COMMENT_COOLDOWN_SECONDS = int(os.environ.get("COMMENT_COOLDOWN_SECONDS", "30"))
COMMENT_DAILY_LIMIT = int(os.environ.get("COMMENT_DAILY_LIMIT", "20"))

DEFAULT_CATEGORIES = [
    {"id": "creator-media", "zh": "自媒体与视频创作", "en": "Creator & Video", "ja": "メディア・動画制作", "ko": "미디어·영상 제작"},
    {"id": "design-visual", "zh": "设计与视觉", "en": "Design & Visual", "ja": "デザイン・ビジュアル", "ko": "디자인·비주얼"},
    {"id": "coding-dev", "zh": "编程与开发提效", "en": "Coding & Dev", "ja": "開発・コーディング", "ko": "개발·코딩"},
    {"id": "research-info", "zh": "调研与信息搜集", "en": "Research & Info", "ja": "リサーチ・情報収集", "ko": "리서치·정보 수집"},
    {"id": "money-business", "zh": "赚钱与商业变现", "en": "Money & Business", "ja": "収益化・ビジネス", "ko": "수익화·비즈니스"},
    {"id": "security-testing", "zh": "安全与测试", "en": "Security & Testing", "ja": "セキュリティ・テスト", "ko": "보안·테스트"},
    {"id": "productivity-knowledge", "zh": "效率与知识管理", "en": "Productivity & Knowledge", "ja": "生産性・ナレッジ管理", "ko": "생산성·지식 관리"},
    {"id": "automation-tools", "zh": "自动化与工具", "en": "Automation & Tools", "ja": "自動化・ツール", "ko": "자동화·도구"},
    {"id": "models-local-ai", "zh": "模型与本地 AI", "en": "Models & Local AI", "ja": "モデル・ローカルAI", "ko": "모델·로컬 AI"},
    {"id": "agent-skills-hub", "zh": "Agent 框架与通用技能", "en": "Agent Frameworks & General Skills", "ja": "エージェント基盤・汎用スキル", "ko": "에이전트 프레임워크·범용 스킬"},
]
CAT_ORDER = ["creator-media", "design-visual", "coding-dev", "agent-skills-hub", "research-info",
             "automation-tools", "productivity-knowledge", "money-business", "security-testing", "models-local-ai"]

# 兜底分类用的平台标签关键词（taxonomy 表存在时不用）
PLATFORM_KW = {
    "Claude Code": [r"claude[\s\-_]?code"], "Claude": [r"\bclaude\b"], "Codex": [r"\bcodex\b"],
    "Cursor": [r"\bcursor\b"], "Gemini": [r"\bgemini\b"], "Antigravity": [r"antigravity"],
    "OpenCode": [r"opencode"], "OpenClaw": [r"openclaw", r"clawdbot", r"moltbot"], "Muse": [r"\bmuse\b"],
    "ChatGPT": [r"chatgpt", r"\bgpts?\b", r"\bopenai\b"], "GitHub Copilot": [r"copilot"],
    "DeepSeek": [r"deepseek"], "Grok": [r"\bgrok\b"], "Hermes": [r"\bhermes\b"], "Kimi": [r"\bkimi\b"],
    "Qwen": [r"\bqwen\b"], "MiniMax": [r"minimax"], "Kiro": [r"\bkiro\b"],
    "MCP": [r"\bmcp\b", r"model context protocol"], "n8n": [r"\bn8n\b"], "Playwright": [r"playwright"],
    "Chrome": [r"\bchrome\b"], "YouTube": [r"youtube"], "TikTok": [r"tiktok"], "抖音": [r"抖音", r"douyin"],
    "小红书": [r"小红书", r"xiaohongshu", r"\bxhs\b", r"rednote"], "X/Twitter": [r"twitter", r"\bx\.com\b", r"\btweet"],
    "Reddit": [r"reddit"], "Instagram": [r"instagram"], "B站": [r"bilibili", r"b站"],
    "微信/公众号": [r"wechat", r"weixin", r"微信", r"公众号"], "Telegram": [r"telegram"], "Discord": [r"discord"],
    "LinkedIn": [r"linkedin"], "Hacker News": [r"hacker[\s\-]?news", r"\bhn\b"], "闲鱼": [r"闲鱼", r"xianyu", r"goofish"],
    "Polymarket": [r"polymarket"], "Obsidian": [r"obsidian"], "Notion": [r"\bnotion\b"], "飞书": [r"飞书", r"feishu", r"lark"],
    "PPT/PowerPoint": [r"\bpptx?\b", r"powerpoint", r"slides?\b"], "PDF": [r"\bpdf\b"], "Markdown": [r"markdown"],
    "FFmpeg": [r"ffmpeg"], "Remotion": [r"remotion"], "HyperFrames": [r"hyperframes"], "GSAP": [r"\bgsap\b"],
    "Blender": [r"blender"], "ComfyUI": [r"comfyui"], "Figma": [r"figma"], "Three.js": [r"three\.?js"],
    "Unity": [r"\bunity\b"], "Godot": [r"godot"], "Mermaid": [r"mermaid"], "ElevenLabs": [r"elevenlabs"],
    "Whisper": [r"whisper"], "Ollama": [r"ollama"], "llama.cpp": [r"llama\.cpp"], "macOS": [r"macos", r"mac os"],
    "Windows": [r"windows"], "Linux": [r"\blinux\b"], "Android": [r"android"], "iOS": [r"\bios\b"],
}
CAT_KW = [
    ("security-testing", r"secur|vulnerab|pentest|penetration|red[\s\-]?team|audit|\bctf\b|exploit|malware|privacy|安全|漏洞"),
    ("creator-media", r"video|剪辑|视频|youtube|tiktok|抖音|小红书|short[\s\-]?form|subtitle|caption|voice|tts|podcast|animation|motion|remotion|ffmpeg|reels|content creat"),
    ("design-visual", r"\bdesign|ui/ux|\bui\b|\bux\b|figma|image|图片|drawing|diagram|chart|3d|blender|illustrat|logo|poster|slide|ppt|frontend|front-end|css|tailwind|aesthetic|taste"),
    ("money-business", r"money|赚钱|income|business|marketing|营销|seo|growth|e-?commerce|电商|shop|trading|trade|stock|crypto|polymarket|invest|sales|闲鱼|淘宝|affiliate|startup"),
    ("research-info", r"research|调研|search|scrap|crawl|monitor|情报|osint|news|academic|paper|arxiv|情报|trend|competitor"),
    ("models-local-ai", r"\bllm\b|local model|ollama|llama\.cpp|inference|fine-?tun|training|model gateway|free api|quantiz|本地模型|大模型"),
    ("productivity-knowledge", r"note|obsidian|notion|knowledge|知识|笔记|document|\bpdf\b|markdown|translat|翻译|writ|写作|study|learn|education|office|excel|calendar|email|productivity"),
    ("automation-tools", r"automat|n8n|workflow|browser|computer use|desktop|automation|自动化|rpa|home assistant|device|zapier"),
    ("coding-dev", r"code|coding|develop|programm|debug|refactor|test|git\b|github|review|engineer|devops|deploy|api|sdk|rust|python|typescript|game dev|unity|godot"),
]
FORM_KW = [
    ("MCP Server", r"mcp server|mcp-server|\bmcp\b"), ("Skill 合集/清单", r"awesome|collection|curated|list of|skills\b.*\bcollection|合集"),
    ("CLI/终端工具", r"\bcli\b|command[\s\-]line|terminal"), ("Plugin/插件", r"plugin|插件|extension"),
    ("Framework/框架", r"framework|框架"), ("Agent", r"\bagent\b|智能体"), ("Skill", r"\bskills?\b"),
]


def now_iso() -> str:
    return datetime.now(timezone.utc).astimezone().isoformat(timespec="seconds")


def jload(s, default):
    if not s:
        return default
    try:
        v = json.loads(s)
        return v if isinstance(v, list) else default
    except Exception:
        return default


def connect(write: bool = False) -> sqlite3.Connection:
    if write:
        con = sqlite3.connect(DB_PATH, timeout=15)
    else:
        con = sqlite3.connect(f"file:{DB_PATH}?mode=ro", uri=True, timeout=15)
    con.row_factory = sqlite3.Row
    return con


SITE_SCHEMA = """
CREATE TABLE IF NOT EXISTS site_votes(
  vote_id INTEGER PRIMARY KEY AUTOINCREMENT,
  project_key TEXT NOT NULL,          -- 'p:<project_id>' 或 's:<submission_id>'
  voter_id TEXT NOT NULL,
  tier TEXT NOT NULL,
  ip TEXT,
  created_at TEXT NOT NULL,
  updated_at TEXT NOT NULL,
  UNIQUE(project_key, voter_id)
);
CREATE INDEX IF NOT EXISTS idx_site_votes_key ON site_votes(project_key);
CREATE TABLE IF NOT EXISTS site_comments(
  comment_id INTEGER PRIMARY KEY AUTOINCREMENT,
  project_key TEXT NOT NULL,
  nickname TEXT,
  tag TEXT,
  text TEXT NOT NULL,
  lang TEXT,
  ip TEXT,
  status TEXT NOT NULL DEFAULT 'visible',
  created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_site_comments_key ON site_comments(project_key);
CREATE TABLE IF NOT EXISTS site_submissions(
  submission_id INTEGER PRIMARY KEY AUTOINCREMENT,
  title TEXT NOT NULL,
  repo_url TEXT,
  category_id TEXT,
  tags_json TEXT,
  initial_tier TEXT,
  review TEXT,
  nickname TEXT,
  lang TEXT,
  ip TEXT,
  status TEXT NOT NULL DEFAULT 'visible',
  created_at TEXT NOT NULL
);
CREATE TABLE IF NOT EXISTS site_users(
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  provider TEXT NOT NULL,
  provider_user_id TEXT NOT NULL,
  handle TEXT,
  display_name TEXT,
  avatar_url TEXT,
  email TEXT,
  is_banned INTEGER NOT NULL DEFAULT 0,
  created_at TEXT NOT NULL,
  last_login_at TEXT NOT NULL,
  UNIQUE(provider, provider_user_id)
);
CREATE TABLE IF NOT EXISTS site_sessions(
  token_hash TEXT PRIMARY KEY,
  user_id INTEGER NOT NULL,
  created_at TEXT NOT NULL,
  expires_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_site_sessions_user ON site_sessions(user_id);
CREATE TABLE IF NOT EXISTS oauth_states(
  state TEXT PRIMARY KEY,
  provider TEXT NOT NULL,
  code_verifier TEXT NOT NULL,
  next_url TEXT,
  created_at TEXT NOT NULL
);
"""

MIGRATE_COLS = {
    "site_users": [("is_banned", "INTEGER NOT NULL DEFAULT 0")],
    "site_comments": [
        ("user_id", "INTEGER"), ("user_provider", "TEXT"),
        ("user_handle", "TEXT"), ("user_avatar", "TEXT"),
    ],
    "site_votes": [
        ("user_id", "INTEGER"), ("user_provider", "TEXT"),
        ("user_handle", "TEXT"), ("user_avatar", "TEXT"),
    ],
    "site_submissions": [
        ("user_id", "INTEGER"), ("user_provider", "TEXT"),
        ("user_handle", "TEXT"), ("user_avatar", "TEXT"),
    ],
}


def ensure_site_tables() -> None:
    con = sqlite3.connect(DB_PATH, timeout=15)
    try:
        con.execute("PRAGMA journal_mode=WAL")
        con.executescript(SITE_SCHEMA)
        for tbl, cols in MIGRATE_COLS.items():
            existing = {r[1] for r in con.execute(f"PRAGMA table_info({tbl})")}
            for col, typ in cols:
                if col not in existing:
                    con.execute(f"ALTER TABLE {tbl} ADD COLUMN {col} {typ}")
        con.commit()
    finally:
        con.close()


# ---------------------------------------------------------------- 数据加载 / 兜底分类
class Store:
    def __init__(self) -> None:
        self.lock = threading.RLock()
        self.sig = None
        self.projects: dict[int, dict] = {}
        self.order: list[int] = []
        self.categories: list[dict] = []
        self.taxonomy_source = "fallback"
        self.loaded_at = ""

    def signature(self):
        sig = []
        for suffix in ("", "-wal"):
            p = Path(str(DB_PATH) + suffix)
            try:
                st = p.stat()
                sig.append((st.st_mtime_ns, st.st_size))
            except FileNotFoundError:
                sig.append(None)
        return tuple(sig)

    def refresh(self) -> None:
        sig = self.signature()
        if sig == self.sig:
            return
        with self.lock:
            if self.signature() == self.sig:
                return
            ensure_site_tables()  # 数据库被整体替换后，站内表可能不存在，自动补建
            self._load()
            self.sig = self.signature()

    def _load(self) -> None:
        ensure_site_tables()
        con = connect()
        try:
            tables = {r[0] for r in con.execute("SELECT name FROM sqlite_master WHERE type='table'")}
            rows = [dict(r) for r in con.execute("SELECT * FROM month_projects")]
            cats = []
            if "month_categories" in tables:
                cols = {r[1] for r in con.execute("PRAGMA table_info(month_categories)")}
                for r in con.execute("SELECT * FROM month_categories"):
                    d = dict(r)
                    cats.append({"id": d.get("category_id"), "zh": d.get("name_zh"), "en": d.get("name_en"),
                                 "ja": d.get("name_ja") if "name_ja" in cols else None,
                                 "ko": d.get("name_ko") if "name_ko" in cols else None,
                                 "sort": d.get("sort_order")})
            tax = {}
            if "month_project_taxonomy" in tables:
                n = con.execute("SELECT COUNT(*) FROM month_project_taxonomy").fetchone()[0]
                if n:
                    tax = {r["project_id"]: dict(r) for r in con.execute("SELECT * FROM month_project_taxonomy")}
        finally:
            con.close()

        base_cats = {c["id"]: c for c in DEFAULT_CATEGORIES}
        merged = []
        seen = set()
        for c in cats:
            if not c["id"]:
                continue
            b = base_cats.get(c["id"], {})
            merged.append({"id": c["id"], "zh": c["zh"] or b.get("zh") or c["id"], "en": c["en"] or b.get("en") or c["zh"],
                           "ja": c["ja"] or b.get("ja") or c["en"] or c["zh"], "ko": c["ko"] or b.get("ko") or c["en"] or c["zh"],
                           "sort": c["sort"]})
            seen.add(c["id"])
        if not merged:
            merged = [dict(c, sort=None) for c in DEFAULT_CATEGORIES]

        projects: dict[int, dict] = {}
        if tax:
            source = "month_project_taxonomy"
        else:
            source = "fallback"
        sample = {} if tax else load_sample()
        topics = {} if tax else load_topics()
        for r in rows:
            pid = r["project_id"]
            p = {
                "id": pid, "key": f"p:{pid}", "repo": r["repo"], "name": (r["repo"] or "").split("/")[-1],
                "owner": (r["repo"] or "").split("/")[0], "github_url": r["github_url"] or f"https://github.com/{r['repo']}",
                "description": r["description"] or "", "stars": r["stars"] or 0,
                "created": r["repo_created_date_sgt"] or (r["repo_created_at_utc"] or "")[:10],
                "updated": r["repo_pushed_date_sgt"] or (r["repo_pushed_at_utc"] or "")[:10],
                "rec_posts": r["recommendation_post_count"] or 0, "valuable_comments": r["valuable_comment_count"] or 0,
                "pushed_at": r.get("pushed_at") or r.get("repo_pushed_at_utc"),
                "is_archived": int(r.get("is_archived") or 0),
                "commits_90d": r.get("commits_90d"),
                "days_since_push": r.get("days_since_push"),
                "issues_total": r.get("issues_total"),
                "issues_open": r.get("issues_open"),
                "issues_closed": r.get("issues_closed"),
                "issue_response_median_hours": r.get("issue_response_median_hours"),
                "issue_response_rate": r.get("issue_response_rate"),
                "last_issue_response_at": r.get("last_issue_response_at"),
                "maintenance_score": r.get("maintenance_score"),
                "hang_veto_reason": r.get("hang_veto_reason") or "",
            }
            t = tax.get(pid)
            if t:
                p["category"] = t.get("primary_category_id") or "agent-skills-hub"
                p["tags_platform"] = jload(t.get("platform_tags_json"), [])
                p["tags_form"] = jload(t.get("form_tags_json"), [])
                p["tags_scene"] = jload(t.get("scenario_tags_json"), [])
                allt = jload(t.get("tags_json"), [])
                p["tags"] = list(dict.fromkeys(allt + p["tags_platform"] + p["tags_form"] + p["tags_scene"]))
                tier = t.get("rating_tier") if t.get("rating_tier") in TIER_RANK else "NPC"
                p["base_tier"] = tier
                p["rating_reason"] = t.get("rating_reason") or ""
                p["collapsed_flag"] = t.get("is_collapsed_default")
                if p["category"] not in seen and p["category"] not in base_cats:
                    merged.append({"id": p["category"], "zh": t.get("primary_category_zh") or p["category"],
                                   "en": t.get("primary_category_en") or p["category"], "ja": None, "ko": None, "sort": 999})
                    seen.add(p["category"])
            else:
                fb = sample.get(pid) or fallback_classify(p, topics.get((p["repo"] or "").lower(), []))
                p.update(fb)
                p["collapsed_flag"] = None
            p["_search"] = " ".join([p["repo"] or "", p["description"], " ".join(p["tags"])]).lower()
            projects[pid] = p

        def cat_key(c):
            if c.get("sort") is not None:
                try:
                    return (0, int(c["sort"]))
                except Exception:
                    pass
            return (1, CAT_ORDER.index(c["id"]) if c["id"] in CAT_ORDER else 99)

        merged.sort(key=cat_key)
        for c in merged:
            b = base_cats.get(c["id"], {})
            c["ja"] = c.get("ja") or b.get("ja") or c["en"]
            c["ko"] = c.get("ko") or b.get("ko") or c["en"]
            c.pop("sort", None)
        self.projects = projects
        self.order = sorted(projects, key=lambda i: (-projects[i]["rec_posts"], -projects[i]["stars"]))
        self.categories = merged
        self.taxonomy_source = source
        self.loaded_at = now_iso()


def load_sample() -> dict[int, dict]:
    f = TAXONOMY_DIR / "top50_taxonomy_sample.json"
    out = {}
    try:
        d = json.loads(f.read_text("utf-8"))
        for s in d.get("projects", []):
            out[s["project_id"]] = {
                "category": s.get("primary_category_id") or "agent-skills-hub",
                "tags_platform": s.get("tags_platform", []), "tags_form": s.get("tags_form", []),
                "tags_scene": s.get("tags_scene", []),
                "tags": s.get("tags_all") or (s.get("tags_platform", []) + s.get("tags_form", []) + s.get("tags_scene", [])),
                "base_tier": s.get("rating_tier") if s.get("rating_tier") in TIER_RANK else "NPC",
                "rating_reason": s.get("rating_reason", ""),
            }
    except Exception:
        pass
    return out


def load_topics() -> dict[str, list[str]]:
    out = {}
    try:
        d = json.loads(GH_META.read_text("utf-8"))
        for k, v in d.items():
            repo = (v or {}).get("repo") or {}
            name = (repo.get("nameWithOwner") or k).lower()
            out[name] = [n["topic"]["name"] for n in ((repo.get("repositoryTopics") or {}).get("nodes") or [])]
    except Exception:
        pass
    return out


def fallback_classify(p: dict, topics: list[str]) -> dict:
    text = f"{p['repo']} {p['description']} {' '.join(topics)}".lower()
    platform = [tag for tag, pats in PLATFORM_KW.items() if any(re.search(pt, text) for pt in pats)]
    if "Claude Code" in platform and "Claude" in platform:
        platform.remove("Claude")
    cat = "agent-skills-hub"
    for cid, pat in CAT_KW:
        if re.search(pat, text):
            cat = cid
            break
    if re.search(r"awesome|collection|marketplace|curated", text) and cat in ("coding-dev",):
        cat = "agent-skills-hub"
    form = [f for f, pat in FORM_KW if re.search(pat, text)][:2]
    rec, stars, pushed = p["rec_posts"], p["stars"], p["updated"] or ""
    if rec >= 50 and stars >= 80000 and pushed >= "2026-11-18":
        tier = "夯"
    elif pushed >= "2026-10-19" and ((rec >= 20 and stars >= 15000) or rec >= 45 or (stars >= 100000 and rec >= 10)):
        tier = "顶级"
    elif pushed >= "2026-06-18" and (rec >= 5 or stars >= 10000):
        tier = "人上人"
    elif pushed < "2026-06-18" and stars < 2000 and rec <= 2:
        tier = "拉完了"
    else:
        tier = "NPC"
    return {"category": cat, "tags_platform": platform[:6], "tags_form": form, "tags_scene": [],
            "tags": list(dict.fromkeys(platform[:6] + form)), "base_tier": tier,
            "rating_reason": "兜底初评（按推荐帖数、星数、最近更新规则计算）"}


store = Store()

# ---------------------------------------------------------------- 站内数据
def vote_summary(con: sqlite3.Connection) -> dict[str, dict[str, int]]:
    out: dict[str, dict[str, int]] = {}
    for r in con.execute("SELECT project_key, tier, COUNT(*) n FROM site_votes GROUP BY project_key, tier"):
        out.setdefault(r["project_key"], {})[r["tier"]] = r["n"]
    return out


def my_votes(con: sqlite3.Connection, voter: Optional[str]) -> dict[str, str]:
    if not voter:
        return {}
    return {r["project_key"]: r["tier"] for r in con.execute("SELECT project_key, tier FROM site_votes WHERE voter_id=?", (voter,))}


def comment_counts(con: sqlite3.Connection) -> dict[str, int]:
    return {r["project_key"]: r["n"] for r in con.execute(
        "SELECT project_key, COUNT(*) n FROM site_comments WHERE status='visible' GROUP BY project_key")}


def apply_hang_veto_cap(tier: str, veto_reason: str) -> str:
    """硬门槛铁律：已归档、久不更新、不响应 Issue 的项目永远不可能评为「夯」。"""
    if not veto_reason:
        return tier
    cap = "顶级"
    if veto_reason == "archived":
        cap = "NPC"
    elif veto_reason == "stale_90d":
        cap = "人上人"
    if TIER_RANK.get(tier, 99) < TIER_RANK[cap]:
        return cap
    return tier


def current_tier(base: str, votes: dict[str, int], veto_reason: str = "") -> tuple[str, str]:
    """社区票决定当前档位：票数最多的档；平票时取其中与初评一致的，否则取更高的一档。没有票时用初评。"""
    if not votes or sum(votes.values()) < COMMUNITY_MIN_VOTES:
        return apply_hang_veto_cap(base, veto_reason), "initial"
    top = max(votes.values())
    tied = [t for t in TIERS if votes.get(t, 0) == top]
    chosen = base if base in tied else tied[0]
    return apply_hang_veto_cap(chosen, veto_reason), "community"


def decorate(p: dict, votes_all, mine, ccounts) -> dict:
    votes = {t: votes_all.get(p["key"], {}).get(t, 0) for t in TIERS}
    tier, src = current_tier(p["base_tier"], votes_all.get(p["key"], {}), p.get("hang_veto_reason", ""))
    collapsed = tier in BOTTOM
    return {
        "id": p["id"], "key": p["key"], "repo": p["repo"], "name": p["name"], "owner": p["owner"],
        "github_url": p["github_url"], "description": p["description"], "stars": p["stars"],
        "created": p["created"], "updated": p["updated"], "rec_posts": p["rec_posts"],
        "valuable_comments": p["valuable_comments"], "category": p["category"], "tags": p["tags"],
        "tags_platform": p["tags_platform"], "tags_form": p["tags_form"], "tags_scene": p["tags_scene"],
        "pushed_at": p.get("pushed_at"), "is_archived": p.get("is_archived", 0),
        "commits_90d": p.get("commits_90d"), "days_since_push": p.get("days_since_push"),
        "issues_total": p.get("issues_total"), "issues_open": p.get("issues_open"),
        "issues_closed": p.get("issues_closed"),
        "issue_response_median_hours": p.get("issue_response_median_hours"),
        "issue_response_rate": p.get("issue_response_rate"),
        "last_issue_response_at": p.get("last_issue_response_at"),
        "maintenance_score": p.get("maintenance_score"),
        "hang_veto_reason": p.get("hang_veto_reason", ""),
        "base_tier": p["base_tier"], "tier": tier, "tier_source": src, "rating_reason": p.get("rating_reason", ""),
        "votes": votes, "vote_total": sum(votes.values()), "my_vote": mine.get(p["key"]),
        "collapsed": collapsed, "site_comments": ccounts.get(p["key"], 0),
    }


def submission_item(r: sqlite3.Row, votes_all, mine, ccounts) -> dict:
    key = f"s:{r['submission_id']}"
    votes = {t: votes_all.get(key, {}).get(t, 0) for t in TIERS}
    base = r["initial_tier"] if r["initial_tier"] in TIER_RANK else "人上人"
    tier, src = current_tier(base, votes_all.get(key, {}))
    rk = r.keys()
    return {
        "submission_id": r["submission_id"], "key": key, "title": r["title"], "repo_url": r["repo_url"],
        "category": r["category_id"], "tags": jload(r["tags_json"], []), "review": r["review"],
        "nickname": r["nickname"] or "",
        "user_id": r["user_id"] if "user_id" in rk else None,
        "user_provider": r["user_provider"] if "user_provider" in rk else None,
        "user_handle": r["user_handle"] if "user_handle" in rk else None,
        "user_avatar": r["user_avatar"] if "user_avatar" in rk else None,
        "initial_tier": base, "base_tier": base, "tier": tier, "tier_source": src,
        "votes": votes, "vote_total": sum(votes.values()), "my_vote": mine.get(key),
        "site_comments": ccounts.get(key, 0), "created_at": r["created_at"],
    }


# ---------------------------------------------------------------- 访客识别（cookie）
COOKIE = "sh_voter"


def voter_from(request: Request) -> Optional[str]:
    v = request.cookies.get(COOKIE)
    if v and re.fullmatch(r"[A-Za-z0-9_\-]{16,64}", v):
        return v
    return None


def client_ip(request: Request) -> str:
    xff = request.headers.get("x-forwarded-for")
    ip = xff.split(",")[0].strip() if xff else (request.client.host if request.client else "")
    return hashlib.sha256(ip.encode()).hexdigest()[:16] if ip else ""


def ensure_voter(request: Request, response: Response) -> str:
    v = voter_from(request)
    if not v:
        v = secrets.token_urlsafe(18)
        response.set_cookie(COOKIE, v, max_age=365 * 86400, httponly=True, samesite="lax", path="/")
    return v


# 简单限流：同一 IP 每分钟最多写入次数
_rate: dict[str, list[float]] = {}


def rate_limit(ip: str, limit: int = 30) -> None:
    t = time.time()
    arr = [x for x in _rate.get(ip, []) if t - x < 60]
    if len(arr) >= limit:
        raise HTTPException(429, "too many requests")
    arr.append(t)
    _rate[ip] = arr


# ---------------------------------------------------------------- OAuth & 用户会话
def oauth_providers_status() -> dict[str, bool]:
    return {
        "google": bool(GOOGLE_CLIENT_ID and GOOGLE_CLIENT_SECRET),
        "x": bool(X_CLIENT_ID and X_CLIENT_SECRET),
    }


def any_oauth_configured() -> bool:
    st = oauth_providers_status()
    return st["google"] or st["x"]


def is_admin_user(u: dict) -> bool:
    prov = (u.get("provider") or "").lower()
    if prov == "google":
        email = (u.get("email") or "").strip().lower()
        return bool(email and email in ADMIN_EMAILS)
    if prov == "x":
        handle = (u.get("handle") or "").strip().lstrip("@").lower()
        return bool(handle and handle in ADMIN_X_HANDLES)
    return False


def hash_session_token(raw: str) -> str:
    return hmac.new(SESSION_SECRET.encode("utf-8"), raw.encode("utf-8"), hashlib.sha256).hexdigest()


def is_https_request(request: Request) -> bool:
    proto = (request.headers.get("x-forwarded-proto") or "").split(",")[0].strip().lower()
    return proto == "https" or request.url.scheme == "https"


def safe_next_url(next_url: Optional[str]) -> str:
    if not next_url:
        return "/"
    next_url = next_url.strip()
    if next_url.startswith("/") and not next_url.startswith("//") and "\n" not in next_url and "\r" not in next_url:
        return next_url[:200]
    return "/"


def format_user_public(row: sqlite3.Row, include_email: bool = False) -> dict:
    d = {
        "id": row["id"],
        "provider": row["provider"],
        "handle": row["handle"] or "",
        "display_name": row["display_name"] or row["handle"] or "",
        "avatar_url": row["avatar_url"] or "",
        "is_banned": bool(row["is_banned"]),
    }
    raw_for_admin = dict(d, email=row["email"])
    d["is_admin"] = is_admin_user(raw_for_admin)
    if include_email and row["email"]:
        d["email"] = row["email"]
    return d


def get_current_user(request: Request, con: Optional[sqlite3.Connection] = None) -> Optional[dict]:
    raw = request.cookies.get(SESSION_COOKIE)
    if not raw or len(raw) < 20 or len(raw) > 128:
        return None
    th = hash_session_token(raw)
    own = con is None
    if own:
        con = connect()
    try:
        row = con.execute(
            """SELECT u.id, u.provider, u.handle, u.display_name, u.avatar_url, u.email, u.is_banned, s.expires_at
               FROM site_sessions s JOIN site_users u ON u.id = s.user_id
               WHERE s.token_hash = ?""",
            (th,),
        ).fetchone()
    finally:
        if own:
            con.close()
    if not row:
        return None
    try:
        exp = datetime.fromisoformat(row["expires_at"])
        if exp <= datetime.now(timezone.utc):
            return None
    except Exception:
        return None
    return format_user_public(row, include_email=True)


def effective_voter(request: Request, con: Optional[sqlite3.Connection] = None) -> Optional[str]:
    u = get_current_user(request, con)
    if u:
        return f"u:{u['id']}"
    return voter_from(request)


def create_session_cookie(con: sqlite3.Connection, user_id: int, request: Request, response: Response) -> None:
    raw = secrets.token_urlsafe(32)
    th = hash_session_token(raw)
    now_utc = datetime.now(timezone.utc)
    exp_utc = now_utc + timedelta(days=SESSION_TTL_DAYS)
    con.execute(
        "INSERT INTO site_sessions(token_hash, user_id, created_at, expires_at) VALUES (?,?,?,?)",
        (th, user_id, now_utc.isoformat(timespec="seconds"), exp_utc.isoformat(timespec="seconds")),
    )
    con.commit()
    response.set_cookie(
        SESSION_COOKIE,
        raw,
        max_age=SESSION_TTL_DAYS * 86400,
        httponly=True,
        secure=is_https_request(request),
        samesite="lax",
        path="/",
    )


def pkce_challenge(verifier: str) -> str:
    return base64.urlsafe_b64encode(hashlib.sha256(verifier.encode("ascii")).digest()).rstrip(b"=").decode("ascii")


def http_json(url: str, data: Optional[dict] = None, headers: Optional[dict] = None, timeout: int = 15) -> dict:
    hdrs = {"User-Agent": "FriendSkill/1.0", "Accept": "application/json"}
    if headers:
        hdrs.update(headers)
    body = None
    if data is not None:
        body = urllib.parse.urlencode(data).encode("utf-8")
        hdrs.setdefault("Content-Type", "application/x-www-form-urlencoded")
    req = urllib.request.Request(url, data=body, headers=hdrs, method="POST" if data is not None else "GET")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def upsert_oauth_user(con: sqlite3.Connection, provider: str, provider_user_id: str,
                      handle: Optional[str], display_name: Optional[str],
                      avatar_url: Optional[str], email: Optional[str]) -> int:
    ts = now_iso()
    row = con.execute(
        "SELECT id FROM site_users WHERE provider=? AND provider_user_id=?",
        (provider, provider_user_id),
    ).fetchone()
    if row:
        con.execute(
            """UPDATE site_users SET handle=?, display_name=?, avatar_url=?, email=COALESCE(?, email), last_login_at=?
               WHERE id=?""",
            (handle, display_name, avatar_url, email, ts, row["id"]),
        )
        con.commit()
        return int(row["id"])
    cur = con.execute(
        """INSERT INTO site_users(provider, provider_user_id, handle, display_name, avatar_url, email, is_banned, created_at, last_login_at)
           VALUES (?,?,?,?,?,?,0,?,?)""",
        (provider, provider_user_id, handle, display_name, avatar_url, email, ts, ts),
    )
    con.commit()
    return int(cur.lastrowid)


def cleanup_expired_states(con: sqlite3.Connection) -> None:
    cutoff = (datetime.now(timezone.utc) - timedelta(seconds=OAUTH_STATE_TTL_SECONDS)).isoformat(timespec="seconds")
    con.execute("DELETE FROM oauth_states WHERE created_at < ?", (cutoff,))


def pop_oauth_state(con: sqlite3.Connection, state: str, provider: str) -> Optional[dict]:
    cleanup_expired_states(con)
    row = con.execute("SELECT * FROM oauth_states WHERE state=? AND provider=?", (state, provider)).fetchone()
    if not row:
        con.commit()
        return None
    con.execute("DELETE FROM oauth_states WHERE state=?", (state,))
    con.commit()
    return dict(row)


def require_admin(request: Request, con: Optional[sqlite3.Connection] = None) -> dict:
    u = get_current_user(request, con)
    if not u:
        raise HTTPException(401, "login_required")
    if not u.get("is_admin"):
        raise HTTPException(403, "admin_required")
    return u


def display_nick_for(u: dict) -> str:
    if u.get("provider") == "x" and u.get("handle"):
        return "@" + u["handle"].lstrip("@")
    return u.get("display_name") or u.get("handle") or "User"


COMMENT_SELECT = "SELECT comment_id, nickname, tag, text, created_at, user_id, user_provider, user_handle, user_avatar FROM site_comments"


# ---------------------------------------------------------------- API
app = FastAPI(title="Friend Skill", docs_url="/api/docs", redoc_url=None, openapi_url="/api/openapi.json")


@app.middleware("http")
async def no_cache_api(request: Request, call_next):
    resp = await call_next(request)
    if request.url.path.startswith("/api/"):
        resp.headers["Cache-Control"] = "no-store"
    return resp


class VoteIn(BaseModel):
    tier: str


class CommentIn(BaseModel):
    text: str = Field(..., min_length=1, max_length=2000)
    nickname: Optional[str] = Field(None, max_length=40)
    tag: Optional[str] = Field(None, max_length=20)
    lang: Optional[str] = Field(None, max_length=5)


class SubmissionIn(BaseModel):
    title: str = Field(..., min_length=1, max_length=120)
    repo_url: Optional[str] = Field(None, max_length=300)
    category: Optional[str] = Field(None, max_length=60)
    tags: list[str] = Field(default_factory=list)
    initial_tier: Optional[str] = None
    review: Optional[str] = Field(None, max_length=3000)
    nickname: Optional[str] = Field(None, max_length=40)
    lang: Optional[str] = Field(None, max_length=5)


class BanIn(BaseModel):
    delete_comments: bool = False


@app.get("/api/auth/me")
def auth_me(request: Request):
    store.refresh()
    u = get_current_user(request)
    return {"user": u, "providers": oauth_providers_status()}


@app.get("/api/auth/google/login")
def auth_google_login(request: Request, next: Optional[str] = None):
    if not oauth_providers_status()["google"]:
        return RedirectResponse("/?auth_error=not_configured", status_code=302)
    nxt = safe_next_url(next)
    state = secrets.token_urlsafe(24)
    verifier = secrets.token_urlsafe(48)
    challenge = pkce_challenge(verifier)
    con = connect(write=True)
    try:
        cleanup_expired_states(con)
        con.execute(
            "INSERT INTO oauth_states(state, provider, code_verifier, next_url, created_at) VALUES (?,?,?,?,?)",
            (state, "google", verifier, nxt, datetime.now(timezone.utc).isoformat(timespec="seconds")),
        )
        con.commit()
    finally:
        con.close()
    params = urllib.parse.urlencode({
        "client_id": GOOGLE_CLIENT_ID,
        "redirect_uri": f"{BASE_URL}/api/auth/google/callback",
        "response_type": "code",
        "scope": "openid email profile",
        "state": state,
        "code_challenge": challenge,
        "code_challenge_method": "S256",
        "prompt": "select_account",
    })
    return RedirectResponse(f"https://accounts.google.com/o/oauth2/v2/auth?{params}", status_code=302)


@app.get("/api/auth/google/callback")
def auth_google_callback(request: Request, code: Optional[str] = None, state: Optional[str] = None, error: Optional[str] = None):
    if error or not code or not state or not oauth_providers_status()["google"]:
        return RedirectResponse("/?auth_error=google_failed", status_code=302)
    con = connect(write=True)
    try:
        st = pop_oauth_state(con, state, "google")
        if not st:
            return RedirectResponse("/?auth_error=state_invalid", status_code=302)
        try:
            tok = http_json("https://oauth2.googleapis.com/token", data={
                "code": code,
                "client_id": GOOGLE_CLIENT_ID,
                "client_secret": GOOGLE_CLIENT_SECRET,
                "redirect_uri": f"{BASE_URL}/api/auth/google/callback",
                "grant_type": "authorization_code",
                "code_verifier": st["code_verifier"],
            })
            access_token = tok.get("access_token")
            if not access_token:
                return RedirectResponse("/?auth_error=google_failed", status_code=302)
            info = http_json("https://openidconnect.googleapis.com/v1/userinfo",
                             headers={"Authorization": f"Bearer {access_token}"})
        except Exception:
            return RedirectResponse("/?auth_error=google_failed", status_code=302)
        sub = str(info.get("sub") or "").strip()
        if not sub:
            return RedirectResponse("/?auth_error=google_failed", status_code=302)
        email = (info.get("email") or "").strip() or None
        name = (info.get("name") or "").strip() or (email.split("@")[0] if email else "Google User")
        handle = email.split("@")[0] if email else name
        avatar = (info.get("picture") or "").strip() or None
        uid = upsert_oauth_user(con, "google", sub, handle, name, avatar, email)
        resp = RedirectResponse(safe_next_url(st.get("next_url")), status_code=302)
        create_session_cookie(con, uid, request, resp)
        return resp
    finally:
        con.close()


@app.get("/api/auth/x/login")
def auth_x_login(request: Request, next: Optional[str] = None):
    if not oauth_providers_status()["x"]:
        return RedirectResponse("/?auth_error=not_configured", status_code=302)
    nxt = safe_next_url(next)
    state = secrets.token_urlsafe(24)
    verifier = secrets.token_urlsafe(48)
    challenge = pkce_challenge(verifier)
    con = connect(write=True)
    try:
        cleanup_expired_states(con)
        con.execute(
            "INSERT INTO oauth_states(state, provider, code_verifier, next_url, created_at) VALUES (?,?,?,?,?)",
            (state, "x", verifier, nxt, datetime.now(timezone.utc).isoformat(timespec="seconds")),
        )
        con.commit()
    finally:
        con.close()
    params = urllib.parse.urlencode({
        "response_type": "code",
        "client_id": X_CLIENT_ID,
        "redirect_uri": f"{BASE_URL}/api/auth/x/callback",
        "scope": "tweet.read users.read",
        "state": state,
        "code_challenge": challenge,
        "code_challenge_method": "S256",
    })
    return RedirectResponse(f"https://x.com/i/oauth2/authorize?{params}", status_code=302)


@app.get("/api/auth/x/callback")
def auth_x_callback(request: Request, code: Optional[str] = None, state: Optional[str] = None, error: Optional[str] = None):
    if error or not code or not state or not oauth_providers_status()["x"]:
        return RedirectResponse("/?auth_error=x_failed", status_code=302)
    con = connect(write=True)
    try:
        st = pop_oauth_state(con, state, "x")
        if not st:
            return RedirectResponse("/?auth_error=state_invalid", status_code=302)
        basic = base64.b64encode(f"{X_CLIENT_ID}:{X_CLIENT_SECRET}".encode("utf-8")).decode("ascii")
        try:
            tok = http_json(
                "https://api.x.com/2/oauth2/token",
                data={
                    "code": code,
                    "grant_type": "authorization_code",
                    "client_id": X_CLIENT_ID,
                    "redirect_uri": f"{BASE_URL}/api/auth/x/callback",
                    "code_verifier": st["code_verifier"],
                },
                headers={"Authorization": f"Basic {basic}"},
            )
            access_token = tok.get("access_token")
            if not access_token:
                return RedirectResponse("/?auth_error=x_failed", status_code=302)
            me = http_json(
                "https://api.x.com/2/users/me?user.fields=profile_image_url,name,username",
                headers={"Authorization": f"Bearer {access_token}"},
            )
        except Exception:
            return RedirectResponse("/?auth_error=x_failed", status_code=302)
        data = me.get("data") or {}
        xid = str(data.get("id") or "").strip()
        if not xid:
            return RedirectResponse("/?auth_error=x_failed", status_code=302)
        username = (data.get("username") or "").strip()
        name = (data.get("name") or "").strip() or username or "X User"
        avatar = (data.get("profile_image_url") or "").strip() or None
        uid = upsert_oauth_user(con, "x", xid, username, name, avatar, None)
        resp = RedirectResponse(safe_next_url(st.get("next_url")), status_code=302)
        create_session_cookie(con, uid, request, resp)
        return resp
    finally:
        con.close()


@app.post("/api/auth/logout")
def auth_logout(request: Request, response: Response):
    raw = request.cookies.get(SESSION_COOKIE)
    if raw:
        th = hash_session_token(raw)
        con = connect(write=True)
        try:
            con.execute("DELETE FROM site_sessions WHERE token_hash=?", (th,))
            con.commit()
        finally:
            con.close()
    response.delete_cookie(SESSION_COOKIE, path="/")
    return {"ok": True}


@app.delete("/api/comments/{comment_id}")
def delete_comment(comment_id: int, request: Request):
    store.refresh()
    con = connect(write=True)
    try:
        u = get_current_user(request, con)
        if not u:
            raise HTTPException(401, "login_required")
        row = con.execute("SELECT comment_id, project_key, user_id FROM site_comments WHERE comment_id=?", (comment_id,)).fetchone()
        if not row:
            raise HTTPException(404, "not found")
        if not u["is_admin"] and (row["user_id"] is None or row["user_id"] != u["id"]):
            raise HTTPException(403, "forbidden")
        con.execute("DELETE FROM site_comments WHERE comment_id=?", (comment_id,))
        con.commit()
        n = con.execute("SELECT COUNT(*) FROM site_comments WHERE project_key=? AND status='visible'", (row["project_key"],)).fetchone()[0]
        return {"ok": True, "comment_id": comment_id, "project_key": row["project_key"], "site_comments": n}
    finally:
        con.close()


@app.delete("/api/admin/comments/{comment_id}")
def admin_delete_comment(comment_id: int, request: Request):
    store.refresh()
    con = connect(write=True)
    try:
        require_admin(request, con)
        row = con.execute("SELECT comment_id, project_key FROM site_comments WHERE comment_id=?", (comment_id,)).fetchone()
        if not row:
            raise HTTPException(404, "not found")
        con.execute("DELETE FROM site_comments WHERE comment_id=?", (comment_id,))
        con.commit()
        n = con.execute("SELECT COUNT(*) FROM site_comments WHERE project_key=? AND status='visible'", (row["project_key"],)).fetchone()[0]
        return {"ok": True, "comment_id": comment_id, "project_key": row["project_key"], "site_comments": n}
    finally:
        con.close()


@app.delete("/api/admin/submissions/{submission_id}")
def admin_delete_submission(submission_id: int, request: Request):
    store.refresh()
    con = connect(write=True)
    try:
        require_admin(request, con)
        row = con.execute("SELECT submission_id FROM site_submissions WHERE submission_id=?", (submission_id,)).fetchone()
        if not row:
            raise HTTPException(404, "not found")
        key = f"s:{submission_id}"
        con.execute("DELETE FROM site_submissions WHERE submission_id=?", (submission_id,))
        con.execute("DELETE FROM site_comments WHERE project_key=?", (key,))
        con.execute("DELETE FROM site_votes WHERE project_key=?", (key,))
        con.commit()
        return {"ok": True, "submission_id": submission_id}
    finally:
        con.close()


@app.post("/api/admin/users/{user_id}/ban")
def admin_ban_user(user_id: int, request: Request, body: Optional[BanIn] = None):
    store.refresh()
    con = connect(write=True)
    try:
        admin = require_admin(request, con)
        if user_id == admin["id"]:
            raise HTTPException(400, "cannot_ban_self")
        target = con.execute("SELECT id FROM site_users WHERE id=?", (user_id,)).fetchone()
        if not target:
            raise HTTPException(404, "user_not_found")
        con.execute("UPDATE site_users SET is_banned=1 WHERE id=?", (user_id,))
        con.execute("DELETE FROM site_sessions WHERE user_id=?", (user_id,))
        deleted_comments = 0
        if body and body.delete_comments:
            cur = con.execute("DELETE FROM site_comments WHERE user_id=?", (user_id,))
            deleted_comments = cur.rowcount
        con.commit()
        return {"ok": True, "user_id": user_id, "is_banned": True, "deleted_comments": deleted_comments}
    finally:
        con.close()


@app.post("/api/admin/users/{user_id}/unban")
def admin_unban_user(user_id: int, request: Request):
    store.refresh()
    con = connect(write=True)
    try:
        require_admin(request, con)
        target = con.execute("SELECT id FROM site_users WHERE id=?", (user_id,)).fetchone()
        if not target:
            raise HTTPException(404, "user_not_found")
        con.execute("UPDATE site_users SET is_banned=0 WHERE id=?", (user_id,))
        con.commit()
        return {"ok": True, "user_id": user_id, "is_banned": False}
    finally:
        con.close()


@app.get("/api/health")
def health():
    store.refresh()
    con = connect()
    try:
        counts = {t: con.execute(f"SELECT COUNT(*) FROM {t}").fetchone()[0] for t in ("site_votes", "site_comments", "site_submissions")}
    finally:
        con.close()
    return {"ok": True, "projects": len(store.projects), "taxonomy_source": store.taxonomy_source,
            "categories": len(store.categories), "loaded_at": store.loaded_at, "site": counts, "db": str(DB_PATH)}


@app.get("/api/meta")
def meta():
    store.refresh()
    return {"tiers": TIERS, "bottom_tiers": sorted(BOTTOM, key=TIER_RANK.get), "taxonomy_source": store.taxonomy_source,
            "categories": store.categories}


def parse_tags(tags: Optional[str]) -> list[str]:
    if not tags:
        return []
    return [t.strip() for t in tags.split(",") if t.strip()]


def filtered(category: Optional[str], tags: list[str], q: Optional[str], tag_mode: str = "and") -> list[dict]:
    items = [store.projects[i] for i in store.order]
    if category and category != "all":
        items = [p for p in items if p["category"] == category]
    if tags:
        tl = [t.lower() for t in tags]
        if tag_mode == "or":
            items = [p for p in items if any(t in [x.lower() for x in p["tags"]] for t in tl)]
        else:
            items = [p for p in items if all(t in [x.lower() for x in p["tags"]] for t in tl)]
    if q:
        words = [w for w in re.split(r"\s+", q.strip().lower()) if w]
        items = [p for p in items if all(w in p["_search"] for w in words)]
    return items


@app.get("/api/categories")
def categories(tags: Optional[str] = None, q: Optional[str] = None, tag_mode: str = "and"):
    store.refresh()
    tl = parse_tags(tags)
    base = filtered(None, tl, q, tag_mode)
    con = connect()
    try:
        votes_all = vote_summary(con)
    finally:
        con.close()
    counts: dict[str, int] = {}
    tier_counts = {t: 0 for t in TIERS}
    for p in base:
        counts[p["category"]] = counts.get(p["category"], 0) + 1
        tier_counts[current_tier(p["base_tier"], votes_all.get(p["key"], {}))[0]] += 1
    return {"total": len(base), "taxonomy_source": store.taxonomy_source,
            "categories": [dict(c, count=counts.get(c["id"], 0)) for c in store.categories],
            "tier_counts": tier_counts}


@app.get("/api/tags")
def tags_api(category: Optional[str] = None, tags: Optional[str] = None, q: Optional[str] = None,
             tier: Optional[str] = None, limit: int = Query(60, ge=1, le=500), tag_mode: str = "and"):
    store.refresh()
    tl = parse_tags(tags)
    base = filtered(category, tl, q, tag_mode)
    if tier and tier in TIER_RANK:
        con = connect()
        try:
            votes_all = vote_summary(con)
        finally:
            con.close()
        base = [p for p in base if current_tier(p["base_tier"], votes_all.get(p["key"], {}))[0] == tier]
    counts: dict[str, int] = {}
    groups: dict[str, str] = {}
    for p in base:
        for t in p["tags"]:
            counts[t] = counts.get(t, 0) + 1
        for t in p["tags_platform"]:
            groups.setdefault(t, "platform")
        for t in p["tags_form"]:
            groups.setdefault(t, "form")
        for t in p["tags_scene"]:
            groups.setdefault(t, "scene")
    sel = set(x.lower() for x in tl)
    out = [{"tag": t, "count": n, "group": groups.get(t, "other"), "selected": t.lower() in sel}
           for t, n in counts.items()]
    out.sort(key=lambda x: (x["group"] != "platform", -x["count"], x["tag"]))
    # 已选标签始终返回
    picked = [x for x in out if x["selected"]]
    rest = [x for x in out if not x["selected"]][:limit]
    return {"total_tags": len(out), "tags": picked + rest}


SORTS = {"heat", "stars", "updated", "rating"}


@app.get("/api/projects")
def projects(request: Request, category: Optional[str] = None, tags: Optional[str] = None, q: Optional[str] = None,
             sort: str = "heat", tier: Optional[str] = None, page: int = Query(1, ge=1),
             page_size: int = Query(20, ge=1, le=100), tag_mode: str = "and"):
    store.refresh()
    if sort not in SORTS:
        raise HTTPException(400, "sort must be one of heat|stars|updated|rating")
    items = filtered(category, parse_tags(tags), q, tag_mode)
    con = connect()
    try:
        votes_all = vote_summary(con)
        mine = my_votes(con, effective_voter(request, con))
        ccounts = comment_counts(con)
    finally:
        con.close()
    dec = [decorate(p, votes_all, mine, ccounts) for p in items]
    if tier and tier in TIER_RANK:
        dec = [d for d in dec if d["tier"] == tier]
    if sort == "heat":
        dec.sort(key=lambda d: (-d["rec_posts"], -d["stars"]))
    elif sort == "stars":
        dec.sort(key=lambda d: (-d["stars"], -d["rec_posts"]))
    elif sort == "updated":
        dec.sort(key=lambda d: (d["updated"] or "", d["stars"]), reverse=True)
    elif sort == "rating":
        dec.sort(key=lambda d: (TIER_RANK[d["tier"]], -d["rec_posts"], -d["stars"]))
    total = len(dec)
    start = (page - 1) * page_size
    page_items = dec[start:start + page_size]
    return {"total": total, "page": page, "page_size": page_size, "has_more": start + page_size < total,
            "sort": sort, "collapsed_in_page": sum(1 for d in page_items if d["collapsed"]),
            "taxonomy_source": store.taxonomy_source, "items": page_items}


def resolve_key(pid: str) -> tuple[str, Optional[dict], Optional[int]]:
    """返回 (project_key, project or None, submission_id or None)"""
    if pid.startswith("s:") or pid.startswith("s-"):
        try:
            return f"s:{int(pid[2:])}", None, int(pid[2:])
        except ValueError:
            raise HTTPException(404, "not found")
    try:
        i = int(pid)
    except ValueError:
        raise HTTPException(404, "not found")
    p = store.projects.get(i)
    if not p:
        raise HTTPException(404, "not found")
    return p["key"], p, None


@app.get("/api/projects/{pid}")
def project_detail(pid: str, request: Request):
    store.refresh()
    key, p, sid = resolve_key(pid)
    con = connect()
    try:
        votes_all = vote_summary(con)
        mine = my_votes(con, effective_voter(request, con))
        ccounts = comment_counts(con)
        site_comments = [dict(r) for r in con.execute(
            COMMENT_SELECT + " WHERE project_key=? AND status='visible' ORDER BY comment_id DESC LIMIT 200",
            (key,))]
        if sid is not None:
            r = con.execute("SELECT * FROM site_submissions WHERE submission_id=? AND status='visible'", (sid,)).fetchone()
            if not r:
                raise HTTPException(404, "not found")
            d = submission_item(r, votes_all, mine, ccounts)
            d["site_comment_list"] = site_comments
            return d
        posts = [dict(r) for r in con.execute(
            """SELECT rp.post_id, rp.url, rp.author_handle, rp.created_at_sgt, rp.text, rp.reply_count_reported
               FROM month_post_projects pp JOIN month_recommendation_posts rp ON rp.post_id = pp.post_id
               WHERE pp.project_id = ? ORDER BY rp.created_at_utc DESC LIMIT 30""", (p["id"],))]
        xcomments = [dict(r) for r in con.execute(
            """SELECT comment_id, url, author_handle, created_at_sgt, text, value_type, note
               FROM month_comments WHERE project_id = ? ORDER BY created_at_utc DESC LIMIT 50""", (p["id"],))]
    finally:
        con.close()
    d = decorate(p, votes_all, mine, ccounts)
    cat = next((c for c in store.categories if c["id"] == p["category"]), None)
    d["category_names"] = cat
    d["x_posts"] = posts
    d["x_comments"] = xcomments
    d["site_comment_list"] = site_comments
    related = [store.projects[i] for i in store.order if store.projects[i]["category"] == p["category"] and i != p["id"]][:6]
    d["related"] = [{"id": r["id"], "repo": r["repo"], "stars": r["stars"]} for r in related]
    return d


@app.post("/api/projects/{pid}/vote")
def vote(pid: str, body: VoteIn, request: Request, response: Response):
    store.refresh()
    if body.tier not in TIER_RANK:
        raise HTTPException(400, "tier must be one of " + "/".join(TIERS))
    key, p, sid = resolve_key(pid)
    ip = client_ip(request)
    rate_limit(ip)
    con = connect(write=True)
    try:
        u = get_current_user(request, con)
        if u and u["is_banned"]:
            raise HTTPException(403, "account_banned")
        voter = f"u:{u['id']}" if u else ensure_voter(request, response)
        if sid is not None and not con.execute("SELECT 1 FROM site_submissions WHERE submission_id=?", (sid,)).fetchone():
            raise HTTPException(404, "not found")
        prev = con.execute("SELECT tier FROM site_votes WHERE project_key=? AND voter_id=?", (key, voter)).fetchone()
        ts = now_iso()
        action = "created"
        uid = u["id"] if u else None
        uprov = u["provider"] if u else None
        uhandle = u["handle"] if u else None
        uavatar = u["avatar_url"] if u else None
        if prev and prev["tier"] == body.tier:
            con.execute("DELETE FROM site_votes WHERE project_key=? AND voter_id=?", (key, voter))
            action = "removed"
            my = None
        elif prev:
            con.execute(
                "UPDATE site_votes SET tier=?, updated_at=?, ip=?, user_id=?, user_provider=?, user_handle=?, user_avatar=? WHERE project_key=? AND voter_id=?",
                (body.tier, ts, ip, uid, uprov, uhandle, uavatar, key, voter),
            )
            action = "switched"
            my = body.tier
        else:
            con.execute(
                "INSERT INTO site_votes(project_key, voter_id, tier, ip, created_at, updated_at, user_id, user_provider, user_handle, user_avatar) VALUES (?,?,?,?,?,?,?,?,?,?)",
                (key, voter, body.tier, ip, ts, ts, uid, uprov, uhandle, uavatar),
            )
            my = body.tier
        con.commit()
        votes_all = vote_summary(con)
    finally:
        con.close()
    votes = {t: votes_all.get(key, {}).get(t, 0) for t in TIERS}
    if p is not None:
        base = p["base_tier"]
    else:
        con = connect()
        try:
            r = con.execute("SELECT initial_tier FROM site_submissions WHERE submission_id=?", (sid,)).fetchone()
        finally:
            con.close()
        base = r["initial_tier"] if r and r["initial_tier"] in TIER_RANK else "人上人"
    tier, src = current_tier(base, votes_all.get(key, {}))
    return {"ok": True, "key": key, "action": action, "my_vote": my, "votes": votes, "vote_total": sum(votes.values()),
            "base_tier": base, "tier": tier, "tier_source": src, "collapsed": tier in BOTTOM}


@app.get("/api/projects/{pid}/comments")
def list_comments(pid: str):
    store.refresh()
    key, _, _ = resolve_key(pid)
    con = connect()
    try:
        rows = [dict(r) for r in con.execute(
            COMMENT_SELECT + " WHERE project_key=? AND status='visible' ORDER BY comment_id DESC LIMIT 200",
            (key,))]
    finally:
        con.close()
    return {"key": key, "total": len(rows), "items": rows}


@app.post("/api/projects/{pid}/comments")
def add_comment(pid: str, body: CommentIn, request: Request, response: Response):
    store.refresh()
    key, _, sid = resolve_key(pid)
    text = body.text.strip()
    if not text:
        raise HTTPException(400, "empty comment")
    ip = client_ip(request)
    rate_limit(ip, 15)
    con = connect(write=True)
    try:
        u = get_current_user(request, con)
        if u and u["is_banned"]:
            raise HTTPException(403, "account_banned")
        if any_oauth_configured() and not u:
            raise HTTPException(401, "login_required")
        if sid is not None and not con.execute("SELECT 1 FROM site_submissions WHERE submission_id=?", (sid,)).fetchone():
            raise HTTPException(404, "not found")
        # 防刷屏限流（管理员豁免冷却，仍保留重复检查）
        if not (u and u["is_admin"]):
            who_col, who_val = ("user_id", u["id"]) if u else ("ip", ip)
            if who_val:
                last_row = con.execute(
                    f"SELECT created_at FROM site_comments WHERE {who_col}=? ORDER BY comment_id DESC LIMIT 1",
                    (who_val,),
                ).fetchone()
                if last_row and last_row["created_at"]:
                    try:
                        dt = datetime.now(timezone.utc) - datetime.fromisoformat(last_row["created_at"]).astimezone(timezone.utc)
                        if dt.total_seconds() < COMMENT_COOLDOWN_SECONDS:
                            raise HTTPException(429, "comment_cooldown")
                    except HTTPException:
                        raise
                    except Exception:
                        pass
                day_cutoff = (datetime.now(timezone.utc) - timedelta(days=1)).astimezone().isoformat(timespec="seconds")
                day_cnt = con.execute(
                    f"SELECT COUNT(*) FROM site_comments WHERE {who_col}=? AND created_at >= ?",
                    (who_val, day_cutoff),
                ).fetchone()[0]
                if day_cnt >= COMMENT_DAILY_LIMIT:
                    raise HTTPException(429, "comment_daily_limit")
        # 拒绝连续重复评论
        who_col, who_val = ("user_id", u["id"]) if u else ("ip", ip)
        if who_val:
            dup = con.execute(
                f"SELECT text FROM site_comments WHERE project_key=? AND {who_col}=? ORDER BY comment_id DESC LIMIT 1",
                (key, who_val),
            ).fetchone()
            if dup and (dup["text"] or "").strip() == text:
                raise HTTPException(400, "duplicate_comment")
        if not u:
            ensure_voter(request, response)
        nick = (body.nickname or "").strip() or (display_nick_for(u) if u else None)
        cur = con.execute(
            """INSERT INTO site_comments(project_key, nickname, tag, text, lang, ip, created_at, user_id, user_provider, user_handle, user_avatar)
               VALUES (?,?,?,?,?,?,?,?,?,?,?)""",
            (key, nick, (body.tag or "").strip() or None, text, body.lang, ip, now_iso(),
             u["id"] if u else None, u["provider"] if u else None, u["handle"] if u else None, u["avatar_url"] if u else None),
        )
        con.commit()
        row = dict(con.execute(COMMENT_SELECT + " WHERE comment_id=?", (cur.lastrowid,)).fetchone())
        n = con.execute("SELECT COUNT(*) FROM site_comments WHERE project_key=? AND status='visible'", (key,)).fetchone()[0]
    finally:
        con.close()
    return {"ok": True, "key": key, "comment": row, "site_comments": n}


@app.get("/api/submissions")
def list_submissions(request: Request, page: int = Query(1, ge=1), page_size: int = Query(20, ge=1, le=100)):
    store.refresh()
    con = connect()
    try:
        votes_all = vote_summary(con)
        mine = my_votes(con, effective_voter(request, con))
        ccounts = comment_counts(con)
        total = con.execute("SELECT COUNT(*) FROM site_submissions WHERE status='visible'").fetchone()[0]
        rows = con.execute("SELECT * FROM site_submissions WHERE status='visible' ORDER BY submission_id DESC LIMIT ? OFFSET ?",
                           (page_size, (page - 1) * page_size)).fetchall()
        items = []
        for r in rows:
            it = submission_item(r, votes_all, mine, ccounts)
            it["comment_list"] = [dict(c) for c in con.execute(
                COMMENT_SELECT + " WHERE project_key=? AND status='visible' ORDER BY comment_id DESC LIMIT 20",
                (it["key"],))]
            items.append(it)
    finally:
        con.close()
    return {"total": total, "page": page, "page_size": page_size, "has_more": page * page_size < total, "items": items}


@app.post("/api/submissions")
def add_submission(body: SubmissionIn, request: Request, response: Response):
    store.refresh()
    title = body.title.strip()
    if not title:
        raise HTTPException(400, "empty title")
    url = (body.repo_url or "").strip()
    if url and not re.match(r"^https?://", url):
        url = "https://" + url
    if url and not re.match(r"^https?://[^\s/]+\.[^\s/]+", url):
        raise HTTPException(400, "invalid url")
    if body.initial_tier and body.initial_tier not in TIER_RANK:
        raise HTTPException(400, "initial_tier must be one of " + "/".join(TIERS))
    if body.category and body.category not in {c["id"] for c in store.categories}:
        raise HTTPException(400, "unknown category")
    tags = [t.strip()[:30] for t in body.tags if t and t.strip()][:10]
    ip = client_ip(request)
    rate_limit(ip, 10)
    con = connect(write=True)
    try:
        u = get_current_user(request, con)
        if u and u["is_banned"]:
            raise HTTPException(403, "account_banned")
        if any_oauth_configured() and not u:
            raise HTTPException(401, "login_required")
        if not u:
            ensure_voter(request, response)
        nick = (body.nickname or "").strip() or (display_nick_for(u) if u else None)
        cur = con.execute(
            """INSERT INTO site_submissions(title, repo_url, category_id, tags_json, initial_tier, review, nickname, lang, ip, created_at, user_id, user_provider, user_handle, user_avatar)
               VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?)""",
            (title, url or None, body.category or None, json.dumps(tags, ensure_ascii=False), body.initial_tier or "人上人",
             (body.review or "").strip() or None, nick, body.lang, ip, now_iso(),
             u["id"] if u else None, u["provider"] if u else None, u["handle"] if u else None, u["avatar_url"] if u else None))
        con.commit()
        r = con.execute("SELECT * FROM site_submissions WHERE submission_id=?", (cur.lastrowid,)).fetchone()
        item = submission_item(r, {}, {}, {})
    finally:
        con.close()
    return {"ok": True, "submission": item}


# ---------------------------------------------------------------- 前端
@app.get("/")
def index():
    return FileResponse(STATIC / "index.html", headers={"Cache-Control": "no-cache"})


@app.get("/p/{pid}")
def project_page(pid: str):
    return FileResponse(STATIC / "index.html", headers={"Cache-Control": "no-cache"})


app.mount("/static", StaticFiles(directory=STATIC), name="static")


@app.on_event("startup")
def _startup():
    ensure_site_tables()
    store.refresh()
