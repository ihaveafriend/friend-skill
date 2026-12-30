# Friend Skill

**在线站点：https://skill.richlife.top/**

Friend Skill 是一个手机优先的 Agent Skill 发现与评级网站：收录 GitHub 上的 Skill / Agent 项目，按 10 个大类和细粒度标签浏览、搜索，并由社区用五个档位投票评级：**夯 / 顶级 / 人上人 / NPC / 拉完了**。界面支持四种语言：中文 / EN / 日本語 / 한국어。

## 功能
- 首页分类栏第一项为 **🔥 夯**，默认展示「夯」档项目，其后是「全部」和各大类。
- 项目按热度（推荐帖数）、Stars、最近更新、评级排序；档位为 NPC / 拉完了 的项目默认折叠。
- 评级规则：社区票少于阈值（默认 5 票）时使用初评；达到阈值后取票数最多的档位。
- 站内评论、用户推荐新 Skill（社区新帖）。
- Google 与 X（Twitter）OAuth 2.0 登录（X 使用 PKCE）；未配置凭据时登录入口会提示「未配置」。
- 超级管理员：删除评论 / 推荐、拉黑 / 解封用户；评论防刷：冷却时间、每日上限、重复内容拦截。

## 技术栈
单服务：FastAPI + Uvicorn + SQLite（Python 标准库 `sqlite3`），同时提供 API 与前端静态页面。默认监听 `127.0.0.1:8810`。

## 本地运行
```bash
git clone https://github.com/ihaveafriend/friend-skill.git
cd friend-skill
cp .env.example .env      # 按需填写
./start.sh                # 首次自动创建 .venv 并安装 requirements.txt
```
打开 http://127.0.0.1:8810/ ；API 文档 http://127.0.0.1:8810/api/docs

## 数据
- `data/skill_hunter.db`（不包含在仓库中）：项目抓取数据与分类打标（`month_projects`、`month_categories`、`month_project_taxonomy`）。
- 站内数据写在同一个 db：`site_votes`（投票）、`site_comments`（评论）、`site_submissions`（用户推荐）、`site_users` / `site_sessions` / `oauth_states`（登录）。启动时自动补建缺失的站内表。
- 若 `month_project_taxonomy` 不存在或为空，自动使用内置关键词规则兜底分类与初评。

## 环境变量
见 [`.env.example`](.env.example)。服务可通过 `EnvironmentFile` 读取 `.env`。

| 变量 | 说明 |
|---|---|
| `FRIEND_SKILL_BASE_URL` | 站点公开地址，用于拼接 OAuth 回调 |
| `FRIEND_SKILL_SESSION_SECRET` | 会话签名密钥 |
| `GOOGLE_CLIENT_ID` / `GOOGLE_CLIENT_SECRET` | Google OAuth 凭据 |
| `X_CLIENT_ID` / `X_CLIENT_SECRET` | X OAuth 2.0 凭据 |
| `ADMIN_EMAILS` / `ADMIN_X_HANDLES` | 超级管理员（逗号分隔） |
| `SKILL_HUNTER_DB` | SQLite 数据库路径 |
| `SKILL_HUNTER_COMMUNITY_MIN_VOTES` | 社区票接管档位的票数阈值 |
| `COMMENT_COOLDOWN_SECONDS` / `COMMENT_DAILY_LIMIT` | 评论防刷参数 |

OAuth 回调地址：
- Google：`https://skill.richlife.top/api/auth/google/callback`
- X：`https://skill.richlife.top/api/auth/x/callback`

## API
| 方法 | 路径 | 说明 |
|---|---|---|
| GET | /api/health | 状态、项目数、分类来源、站内数据量 |
| GET | /api/meta | 评级档位、大类（zh/en/ja/ko） |
| GET | /api/categories?tags=&q= | 大类及实时数量、各档数量 |
| GET | /api/tags?category=&tier=&tags=&q=&limit= | 标签及数量 |
| GET | /api/projects?category=&tags=&q=&sort=&tier=&page=&page_size= | 项目列表 |
| GET | /api/projects/{id} | 项目详情 |
| POST | /api/projects/{id}/vote | 投票，body `{"tier":"夯"}` |
| GET/POST | /api/projects/{id}/comments | 站内评论 |
| GET/POST | /api/submissions | 用户推荐 |
| GET | /api/auth/me | 当前登录用户与登录方式可用状态 |
| GET | /api/auth/google/login · /api/auth/google/callback | Google 登录 |
| GET | /api/auth/x/login · /api/auth/x/callback | X 登录 |
| POST | /api/auth/logout | 退出登录 |
| DELETE | /api/comments/{id} | 删除评论（本人或超管） |

## 部署（Ubuntu + nginx + systemd）
`deploy/` 内含 systemd 服务与 nginx 反向代理示例：
1. 将代码放到 `/opt/skill-hunter`，执行 `python3 -m venv .venv && .venv/bin/pip install -r requirements.txt`。
2. 复制 `.env.example` 为 `/opt/skill-hunter/.env` 并填写，`chmod 600 .env`。
3. `data/` 目录需对运行用户（如 www-data）可写。
4. `sudo cp deploy/skill-hunter.service /etc/systemd/system/ && sudo systemctl enable --now skill-hunter`
5. `sudo cp deploy/nginx-skill.richlife.top.conf /etc/nginx/sites-available/`，启用后 `sudo nginx -t && sudo systemctl reload nginx`；HTTPS 可用 `sudo certbot --nginx -d <域名>`。
6. 备份：`sqlite3 data/skill_hunter.db ".backup /path/backup.db"`。

## Maintenance Facts & Hard Rating Rule

Every GitHub project displays objective maintenance facts synced via GitHub GraphQL API (localized in 中文 / EN / 日本語 / 한국어):

- **Update recency (pushed_at / is_archived)**:
  - 🟢 Green: updated within 30 days
  - 🟡 Amber: updated 31–90 days ago
  - 🔴 Red: stale (>90 days) or archived
- **Issue responsiveness (last_issue_response_at / issues_total)**:
  - 🟢 Green: maintainer / non-author replied within 7 days
  - 🟡 Amber: replied 8–30 days ago
  - 🔴 Red: >30 days since last reply or no replies on open issues
  - ⚪ Gray: no issues yet (neutral, no penalty)
- **Strict Hard Veto Rule**: Archived repositories, stale repositories (>30d since last push or <3 commits in 90 days), and unresponsive repositories (>=3 issues with <50% recent response rate or >7d median first response) can **never** be rated 夯 (S-tier), enforced both at scoring time and on live community votes.
