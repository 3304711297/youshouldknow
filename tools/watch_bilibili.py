#!/usr/bin/env python3
"""
Bilibili UP主视频更新看门检测脚本 (watch_bilibili.py)

功能：
1. 依据 tools/watch_sources.json 配置的 UP 主与合集列表，获取最新视频；
2. 扫描 docs/ 目录与 GitHub Issues，自动跳过已收录或已开单的 BVID；
3. 发现上游新视频后自动创建 Issue，打上 upstream-watch / bilibili 标签并附带收录清单。
"""

import argparse
import datetime
import hashlib
import http.cookiejar
import json
import os
import re
import subprocess
import sys
import time
import urllib.parse
import urllib.request
from pathlib import Path
from typing import Any, Dict, List, Optional, Set


# wbi 签名的 64 位重排表（B 站前端固定常量，与具体 UP 主无关）
_WBI_MIXIN_KEY_ENC_TAB = [
    46, 47, 18, 2, 53, 8, 23, 32, 15, 50, 10, 31, 58, 3, 45, 35,
    27, 43, 5, 49, 33, 9, 42, 19, 29, 28, 14, 39, 12, 38, 41, 13,
    37, 48, 7, 16, 24, 55, 40, 61, 26, 17, 0, 1, 60, 51, 30, 4,
    22, 25, 54, 21, 56, 59, 6, 63, 57, 62, 11, 36, 20, 34, 44, 12,
]


class BilibiliClient:
    """轻量稳定 B 站 API 客户端（无第三方依赖，支持合集、系列归档与 UP 投稿列表接口）"""

    # 风控在签名正确的前提下仍会命中：412 随机触发，-352 由短时间高频请求触发。
    # 两者都只能靠退避重试吸收，故重试预算给足（看门任务 6 小时一轮，偶发多等几十秒无成本）。
    MAX_RETRIES = 4
    RETRY_BACKOFF_SECONDS = 20

    def __init__(self, timeout: int = 15):
        self.timeout = timeout
        self.headers = {
            "User-Agent": (
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            ),
            "Accept": "application/json, text/plain, */*",
            "Accept-Language": "zh-CN,zh;q=0.9",
            # 不声明 gzip/br：保持纯文本响应，避免额外解压分支
            "Referer": "https://www.bilibili.com/",
            # 匿名 buvid3 可显著降低被判定为机器请求的概率
            "Cookie": "buvid3=00000000-0000-0000-0000-000000000000infoc",
        }
        self._mixin_key: Optional[str] = None

    def _open_text(self, url: str, headers: Optional[Dict[str, str]] = None) -> str:
        """带退避重试地取回文本响应。

        B 站的 412 风控在签名、Cookie、Referer 全部正确时仍会随机命中，
        因此这里对 HTTP 错误与非 JSON 响应统一重试，避免看门在随机风控下静默失效。
        """
        last_err: Optional[Exception] = None
        for attempt in range(1, self.MAX_RETRIES + 1):
            try:
                req = urllib.request.Request(url, headers=headers or self.headers)
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    return resp.read().decode("utf-8")
            except Exception as e:  # noqa: BLE001 - 需要对 HTTPError/超时统一退避
                last_err = e
                if attempt < self.MAX_RETRIES:
                    time.sleep(self.RETRY_BACKOFF_SECONDS * attempt)
        raise RuntimeError(f"请求失败（已重试 {self.MAX_RETRIES} 次）：{url} -> {last_err}")

    def _fetch_mixin_key(self) -> str:
        """取得 wbi 签名用的 mixin key；未登录时 nav 仍会下发 wbi_img"""
        if self._mixin_key:
            return self._mixin_key
        url = "https://api.bilibili.com/x/web-interface/nav"
        data = json.loads(self._open_text(url))
        wbi = (data.get("data") or {}).get("wbi_img") or {}
        img_url = wbi.get("img_url", "")
        sub_url = wbi.get("sub_url", "")
        if not img_url or not sub_url:
            raise RuntimeError("nav 接口未返回 wbi_img，无法进行 wbi 签名")
        raw = img_url.rsplit("/", 1)[-1].split(".")[0] + sub_url.rsplit("/", 1)[-1].split(".")[0]
        self._mixin_key = "".join(raw[i] for i in _WBI_MIXIN_KEY_ENC_TAB)[:32]
        return self._mixin_key

    def _wbi_sign(self, params: Dict[str, Any]) -> str:
        """对参数做 wbi 签名并返回 query string"""
        signed = dict(params)
        signed["wts"] = int(time.time())
        query = urllib.parse.urlencode(sorted(signed.items()))
        signed["w_rid"] = hashlib.md5(
            (query + self._fetch_mixin_key()).encode("utf-8")
        ).hexdigest()
        return urllib.parse.urlencode(sorted(signed.items()))

    def search_user_videos(self, mid: int, keyword: str, pages: int = 3) -> List[Dict[str, Any]]:
        """经搜索接口获取 UP 主最新投稿（零签名、风控宽松）。

        为什么不用 space/wbi/arc/search：
          该接口需要 wbi 签名，且对数据中心 IP（GitHub Actions 的 Azure 段）命中
          code=-352「风控校验失败」——社区共识是这类风控解不掉，只能换出口 IP（见
          bilibili-api-python 文档「可使用代理，绕过 b 站风控策略」）。
        搜索接口无需签名，实测在 arc/search 被 -352 拦住时仍稳定返回 code 0。

        代价：搜索按页返回，每页 20 条且结果里含其他 UP 主，按 mid 过滤后
        **只覆盖最新若干条**。对每 6 小时轮询、命中已知 BVID 即停的看门场景足够。
        """
        found: Dict[str, Dict[str, Any]] = {}
        for page in range(1, pages + 1):
            params = {
                "search_type": "video",
                "keyword": keyword,
                "order": "pubdate",
                "page": page,
            }
            url = "https://api.bilibili.com/x/web-interface/search/type?" + urllib.parse.urlencode(params)
            headers = dict(self.headers)
            headers["Referer"] = "https://search.bilibili.com/"
            raw = self._open_text(url, headers)
            if not raw.lstrip().startswith("{"):
                raise RuntimeError("搜索接口返回非 JSON（疑似风控）")
            data = json.loads(raw)
            if data.get("code") != 0:
                raise RuntimeError(
                    f"Failed to search videos: code={data.get('code')}, msg={data.get('message')}"
                )
            results = (data.get("data") or {}).get("result") or []
            mine = [v for v in results if v.get("mid") == mid]
            for v in mine:
                bvid = v.get("bvid")
                if not bvid or bvid in found:
                    continue
                # 搜索结果标题带 <em class="keyword"> 高亮标签，且时长字段是 "mm:ss" 字符串
                v = dict(v)
                v["title"] = re.sub(r"</?em[^>]*>", "", str(v.get("title", "")))
                v["duration"] = _parse_search_duration(v.get("duration"))
                v["pubdate"] = v.get("pubdate") or v.get("senddate") or 0
                found[bvid] = v
            if not results or page >= int((data.get("data") or {}).get("numPages") or 0):
                break
            time.sleep(self.RETRY_BACKOFF_SECONDS / 4)
        return list(found.values())

    def get_user_videos(self, mid: int, page: int = 1, page_size: int = 50) -> List[Dict[str, Any]]:
        """获取 UP 主投稿列表（覆盖全部历史，但需要 wbi 签名）。

        ⚠️ 备用路径：该接口对数据中心 IP 稳定返回 code=-352 风控校验失败
        （GitHub Actions runner 属 Azure 段，必然命中），仅在配置了出口代理时可用。
        常规看门请用 search_user_videos。
        """
        params = {
            "mid": mid,
            "ps": page_size,
            "pn": page,
            "order": "pubdate",
            "platform": "web",
            "web_location": 1550101,
        }
        url = f"https://api.bilibili.com/x/space/wbi/arc/search?{self._wbi_sign(params)}"
        headers = dict(self.headers)
        headers["Referer"] = f"https://space.bilibili.com/{mid}"
        # 风控会在「HTTP 200 + code != 0」这一层出现，因此整个请求-判定过程都要可重试
        last_detail = ""
        for attempt in range(1, self.MAX_RETRIES + 1):
            raw = self._open_text(url, headers)
            if not raw.lstrip().startswith("{"):
                last_detail = "非 JSON 响应（HTML 错误页）"
            else:
                data = json.loads(raw)
                if data.get("code") == 0:
                    return data.get("data", {}).get("list", {}).get("vlist", []) or []
                last_detail = f"code={data.get('code')}, msg={data.get('message')}"
            if attempt < self.MAX_RETRIES:
                time.sleep(self.RETRY_BACKOFF_SECONDS * attempt)
        raise RuntimeError(f"Failed to fetch user videos: {last_detail}")

    def get_seasons_list(self, mid: int) -> List[Dict[str, Any]]:
        """获取 UP 主公开的合集列表 (B站该接口 page_size 最大为 20)"""
        url = f"https://api.bilibili.com/x/polymer/web-space/seasons_series_list?mid={mid}&page_num=1&page_size=20"
        headers = dict(self.headers)
        headers["Referer"] = f"https://space.bilibili.com/{mid}"
        req = urllib.request.Request(url, headers=headers)
        with urllib.request.urlopen(req, timeout=self.timeout) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            if data.get("code") == 0:
                return data.get("data", {}).get("items_lists", {}).get("seasons_list", [])
            raise RuntimeError(f"Failed to fetch seasons: code={data.get('code')}, msg={data.get('message')}")

    def get_season_archives(
        self, mid: int, season_id: int, page_size: int = 30, max_pages: int = 20
    ) -> List[Dict[str, Any]]:
        """获取指定合集下的视频列表（自动翻页取全）。

        合集归档按「加入合集顺序」升序返回，最新视频落在**最后一页**。这里曾固定
        page_num=1&page_size=30，合集一旦超过 30 条，新视频就全部落在第 2 页之后，
        看门每轮都报 0 条并成功退出（实测 season 8897657 共 42 条，后 12 条不可见）。
        因此必须翻页，且翻页上限内没取全时要显式失败，而不是返回残缺列表。
        """
        archives: List[Dict[str, Any]] = []
        seen: Set[str] = set()
        total = 0
        page_num = 1
        while page_num <= max_pages:
            url = (
                f"https://api.bilibili.com/x/polymer/web-space/seasons_archives_list?"
                f"mid={mid}&season_id={season_id}&page_num={page_num}&page_size={page_size}"
            )
            headers = dict(self.headers)
            headers["Referer"] = f"https://space.bilibili.com/{mid}/channel/collectiondetail?sid={season_id}"
            req = urllib.request.Request(url, headers=headers)
            with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            if data.get("code") != 0:
                raise RuntimeError(
                    f"Failed to fetch season {season_id} archives: code={data.get('code')}, msg={data.get('message')}"
                )
            payload = data.get("data") or {}
            page = payload.get("page") or {}
            if page.get("total") is not None:
                total = int(page["total"])
            items = payload.get("archives") or []
            for v in items:
                bvid = v.get("bvid")
                if bvid and bvid in seen:
                    continue
                if bvid:
                    seen.add(bvid)
                archives.append(v)
            if not items:
                break
            if total and len(archives) >= total:
                break
            page_num += 1
            if page_num <= max_pages:
                time.sleep(self.RETRY_BACKOFF_SECONDS / 4)

        if total:
            if len(archives) < total:
                raise RuntimeError(
                    f"season {season_id} 归档只取到 {len(archives)}/{total} 条"
                    f"（翻页上限 {max_pages} 页），会漏掉最新视频"
                )
        elif len(archives) >= max_pages * page_size:
            raise RuntimeError(
                f"season {season_id} 归档未返回 total 且已取满 {max_pages} 页，无法确认完整性"
            )
        return archives


def _parse_search_duration(value: Any) -> int:
    """把搜索接口的 "mm:ss" / "hh:mm:ss" 时长转成秒；已是数字则原样返回"""
    if isinstance(value, (int, float)):
        return int(value)
    if not isinstance(value, str) or not value.strip():
        return 0
    parts = value.strip().split(":")
    try:
        numbers = [int(p) for p in parts]
    except ValueError:
        return 0
    if len(numbers) == 2:
        return numbers[0] * 60 + numbers[1]
    if len(numbers) == 3:
        return numbers[0] * 3600 + numbers[1] * 60 + numbers[2]
    return 0


def extract_bvids_from_text(text: str, bvids_set: Set[str]) -> None:
    """提取文本中的所有 BV 编号"""
    matches = re.findall(r"BV[0-9a-zA-Z]{10}", text)
    for m in matches:
        bvids_set.add(m)


def collect_documented_bvids(docs_dir: Path) -> Set[str]:
    """扫描本地 docs/ 目录，提取已写入文档的 BVID"""
    documented = set()
    if not docs_dir.exists():
        return documented

    for p in docs_dir.rglob("*.md"):
        try:
            content = p.read_text(encoding="utf-8", errors="ignore")
            extract_bvids_from_text(content, documented)
        except Exception:
            pass
    return documented


def get_existing_issue_bvids(repo: str, token: Optional[str] = None) -> Set[str]:
    """获取 GitHub Issues 中已存在的 BVID"""
    bvids = set()

    # 优先使用 gh CLI
    try:
        cmd = ["gh", "issue", "list", "--repo", repo, "--state", "all", "--limit", "200", "--json", "title,body"]
        res = subprocess.run(cmd, capture_output=True, text=True, check=True)
        issues = json.loads(res.stdout)
        for issue in issues:
            text = f"{issue.get('title', '')} {issue.get('body', '')}"
            extract_bvids_from_text(text, bvids)
        return bvids
    except Exception:
        # 退回直接请求 GitHub REST API
        if token:
            url = f"https://api.github.com/repos/{repo}/issues?state=all&per_page=100"
            headers = {
                "Authorization": f"Bearer {token}",
                "Accept": "application/vnd.github+json",
                "User-Agent": "youshouldknow-bilibili-watch",
            }
            req = urllib.request.Request(url, headers=headers)
            try:
                with urllib.request.urlopen(req, timeout=15) as resp:
                    issues = json.loads(resp.read().decode("utf-8"))
                    for issue in issues:
                        text = f"{issue.get('title', '')} {issue.get('body', '')}"
                        extract_bvids_from_text(text, bvids)
            except Exception as api_err:
                print(f"[WARN] Failed to fetch issues via REST API: {api_err}", file=sys.stderr)

    return bvids


def format_duration(seconds: int) -> str:
    """将秒数格式化为 mm:ss 或 hh:mm:ss"""
    if not seconds:
        return "未知"
    m, s = divmod(seconds, 60)
    h, m = divmod(m, 60)
    if h > 0:
        return f"{h:02d}:{m:02d}:{s:02d}"
    return f"{m:02d}:{s:02d}"


def build_issue_content(
    video: Dict[str, Any],
    up_name: str,
    category: str,
    season_name: str = "",
    season_id: Optional[int] = None
) -> tuple[str, str]:
    """构造 Issue 标题与规范 Markdown 正文"""
    bvid = video.get("bvid", "")
    v_title = video.get("title", "")
    title = f"[Upstream Watch] {up_name} 发布新视频：《{v_title}》（{bvid}）"

    pubdate = video.get("pubdate", 0)
    if pubdate:
        pub_str = datetime.datetime.fromtimestamp(pubdate, tz=datetime.timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")
    else:
        pub_str = "未知"

    duration_str = format_duration(video.get("duration", 0))

    collection_line = ""
    if season_name:
        if season_id:
            collection_line = f"- **所属合集**：[{season_name}](https://space.bilibili.com/{video.get('mid', 589200735)}/channel/collectiondetail?sid={season_id})"
        else:
            collection_line = f"- **所属合集**：{season_name}"
    else:
        collection_line = "- **来源**：UP 主投稿列表（该账号无合集，按投稿时间跟踪）"

    body_lines = [
        "### 📺 上游视频更新通知",
        "",
        f"- **UP 主**：[{up_name}](https://space.bilibili.com/{video.get('mid', 589200735)})",
        f"- **视频标题**：{v_title}",
        f"- **BV 号**：`{bvid}`",
        f"- **视频链接**：https://www.bilibili.com/video/{bvid}",
        f"- **发布时间**：{pub_str}",
        f"- **视频时长**：{duration_str}",
    ]
    if collection_line:
        body_lines.append(collection_line)
    body_lines.extend([
        f"- **建议归档分类**：`docs/{category}/`",
        "",
        "---",
        "",
        "### 📋 知识库收录待办 (Checklist)",
        "- [ ] 视频内容初审与价值评估（是否需要收录进知识库）",
        "- [ ] 视频技术提取与视听校验（默认拉取 B 站 `720P`〔`qn=64`，无登录态 HTML5 最高画质、禁默认 `360P`；如需 `1080P` 须用户提供登录态/本地文件，勿擅自取 Cookie/登录〕；**若文件大小超过端点限制〔如 `agy` 单请求 `24 MiB`，建议原始文件 `≤ 18 MiB`〕，逐档降一档画质重新拉取〔`720P qn=64` → `480P qn=32` → `360P qn=16`〕直到大小合适**；走本机 Magpie `agy-cli` 原生视听链路〔不固定具体 Gemini 模型〕：直接 `POST <magpie>/v1/messages` 传 Anthropic `type: \"video\"` base64 或 `/v1/chat/completions` 传 `video_url`；**模型支持音频输入时跳过字幕提取与 Whisper（仅音频与字幕不对应时提取字幕，如无声视频却有字幕介绍内容）**；因 Hermes 的 `video_analyze` 在 `magpie-anthropic` 下漏做协议转换会报 400，暂不直调 `video_analyze` 且勿将主会话强切 `magpie` OpenAI 协议；**禁止未经用户明确允许自行使用 `vision_analyze`（如 `ffmpeg` 抽 `2x2` 接触表）替代原生 `video` 分析**——遇超限先降画质，仍失败或非 Gemini 须停下说明并征求用户允许后再切换路线）",
        "- [ ] 硬件术语校对与文章整理",
        f"- [ ] 补充 YAML Front Matter 并加入 `docs/{category}/`",
        "- [ ] 运行 `python tools/check_front_matter.py` 与 `python scripts/gen-matrix.py` 验证",
        "- [ ] PR 合并上线后自动/手动关闭此 Issue",
        "",
        "> 🤖 *本 Issue 由 GitHub Actions `bilibili-watch` 定时看门任务自动生成。*",
    ])

    return title, "\n".join(body_lines)


def create_github_issue(
    repo: str,
    title: str,
    body: str,
    labels: List[str],
    token: Optional[str] = None,
    dry_run: bool = False
) -> bool:
    """创建 GitHub Issue（支持 gh CLI 与 REST API 双通道）"""
    if dry_run:
        print(f"[DRY-RUN] Would create issue in {repo}:")
        print(f"Title: {title}")
        print(f"Labels: {labels}")
        print(f"Body preview:\n{body}\n")
        return True

    # 1. 尝试 gh CLI
    try:
        cmd = ["gh", "issue", "create", "--repo", repo, "--title", title, "--body", body]
        for l in labels:
            cmd.extend(["--label", l])
        res = subprocess.run(cmd, capture_output=True, text=True, check=True)
        print(f"[SUCCESS] Created issue via gh CLI: {res.stdout.strip()}")
        return True
    except Exception as gh_err:
        print(f"[WARN] Failed to create issue via gh CLI: {gh_err}", file=sys.stderr)
        gh_stderr = (getattr(gh_err, "stderr", "") or "").strip()
        if gh_stderr:
            print(f"[WARN] gh CLI stderr: {gh_stderr}", file=sys.stderr)

    # 2. 尝试 REST API
    if token:
        url = f"https://api.github.com/repos/{repo}/issues"
        headers = {
            "Authorization": f"Bearer {token}",
            "Accept": "application/vnd.github+json",
            "User-Agent": "youshouldknow-bilibili-watch",
            "Content-Type": "application/json",
        }
        payload = json.dumps({"title": title, "body": body, "labels": labels}).encode("utf-8")
        req = urllib.request.Request(url, data=payload, headers=headers)
        try:
            with urllib.request.urlopen(req, timeout=15) as resp:
                data = json.loads(resp.read().decode("utf-8"))
                print(f"[SUCCESS] Created issue via REST API: {data.get('html_url')}")
                return True
        except Exception as api_err:
            print(f"[ERROR] Failed to create issue via REST API: {api_err}", file=sys.stderr)

    print(f"[ERROR] Could not create issue: no gh CLI or valid GH_TOKEN", file=sys.stderr)
    return False


def main() -> int:
    parser = argparse.ArgumentParser(description="Monitor Bilibili UP updates and open GitHub issues.")
    parser.add_argument("--config", default="tools/watch_sources.json", help="Path to sources config JSON")
    parser.add_argument("--docs-dir", default="docs", help="Path to docs directory")
    parser.add_argument("--repo", default=os.getenv("GITHUB_REPOSITORY", "3304711297/youshouldknow"), help="GitHub repo")
    parser.add_argument("--dry-run", action="store_true", help="Dry run without creating issues")
    args = parser.parse_args()

    config_path = Path(args.config)
    if not config_path.exists():
        print(f"[ERROR] Config not found: {config_path}", file=sys.stderr)
        return 1

    with open(config_path, "r", encoding="utf-8") as f:
        config_data = json.load(f)

    channels = config_data.get("channels", [])
    if not channels:
        print("[INFO] No channels configured.")
        return 0

    token = os.getenv("GH_TOKEN") or os.getenv("GITHUB_TOKEN")

    # 1. 扫描文档中已收录的 BVID
    docs_dir = Path(args.docs_dir)
    doc_bvids = collect_documented_bvids(docs_dir)
    print(f"[INFO] Found {len(doc_bvids)} documented BVIDs in {docs_dir}")

    # 1b. 配置里的 baseline_bvids：接入看门时的既有视频，视为已跟踪，避免一次性开历史单
    baseline_bvids = set()
    for ch in config_data.get("channels", []):
        for b in ch.get("baseline_bvids", []) or []:
            if isinstance(b, str) and b.startswith("BV"):
                baseline_bvids.add(b)
    doc_bvids |= baseline_bvids
    if baseline_bvids:
        print(f"[INFO] Found {len(baseline_bvids)} baseline BVIDs in config (skipped as already known)")

    # 2. 查询已建 Issue 中的 BVID
    issue_bvids = get_existing_issue_bvids(args.repo, token)
    print(f"[INFO] Found {len(issue_bvids)} existing BVIDs in GitHub issues")

    tracked_bvids = doc_bvids | issue_bvids
    print(f"[INFO] Total tracked BVIDs (docs + issues): {len(tracked_bvids)}")

    client = BilibiliClient()
    new_video_count = 0
    failed_count = 0

    for ch in channels:
        if not ch.get("enabled", True):
            continue

        mid = ch["mid"]
        up_name = ch.get("name", f"UID:{mid}")
        category = ch.get("target_category", "BIOS与固件")
        target_season_ids = ch.get("season_ids")
        watch_all = ch.get("watch_all_seasons", True)
        watch_mode = ch.get("watch_mode", "seasons")

        print(f"\n[INFO] Checking UP: {up_name} (mid={mid})...")

        # 投稿列表模式：适用于没有合集的账号（合集接口对这类账号返回空列表）
        if watch_mode == "uploads":
            keyword = ch.get("search_keyword") or up_name
            try:
                uploads = client.search_user_videos(mid=mid, keyword=keyword, pages=3)
            except Exception as e:
                print(f"[ERROR] Failed to fetch uploads for {up_name}: {e}", file=sys.stderr)
                failed_count += 1
                continue

            if not uploads:
                # 按 mid 过滤后不该一条都没有；空结果说明看门实际失效，必须让 workflow 变红
                print(f"[ERROR] Search returned 0 videos for {up_name}; watch is ineffective.", file=sys.stderr)
                failed_count += 1
                continue

            print(f"  [INFO] Fetched {len(uploads)} upload(s) for {up_name} via search API (keyword={keyword!r}, fetcher=search).")
            for v in uploads:
                v["mid"] = mid
                bvid = v.get("bvid")
                if not bvid or bvid in tracked_bvids:
                    continue
                print(f"  + [NEW] Found unrecorded video: {v.get('title')} ({bvid})")
                title, body = build_issue_content(
                    video=v,
                    up_name=up_name,
                    category=category,
                )
                success = create_github_issue(
                    repo=args.repo,
                    title=title,
                    body=body,
                    labels=["upstream-watch", "bilibili"],
                    token=token,
                    dry_run=args.dry_run,
                )
                if success:
                    tracked_bvids.add(bvid)
                    new_video_count += 1
                else:
                    failed_count += 1
            continue

        try:
            seasons = client.get_seasons_list(mid)
        except Exception as e:
            print(f"[ERROR] Failed to fetch seasons for {up_name}: {e}", file=sys.stderr)
            continue

        for season in seasons:
            meta = season.get("meta", {})
            sid = meta.get("season_id")
            stitle = meta.get("title", "")

            # 若配置了指定合集且非 watch_all，则过滤
            if target_season_ids and (sid not in target_season_ids) and not watch_all:
                continue

            try:
                archives = client.get_season_archives(mid=mid, season_id=sid, page_size=30)
            except Exception as e:
                print(f"  [ERROR] Failed to fetch archives for season {stitle} ({sid}): {e}", file=sys.stderr)
                continue

            for v in archives:
                v["mid"] = mid
                bvid = v.get("bvid")
                if not bvid:
                    continue

                if bvid in tracked_bvids:
                    continue

                print(f"  + [NEW] Found unrecorded video: {v.get('title')} ({bvid}) in [{stitle}]")
                title, body = build_issue_content(
                    video=v,
                    up_name=up_name,
                    category=category,
                    season_name=stitle,
                    season_id=sid,
                )
                labels = ["upstream-watch", "bilibili"]

                success = create_github_issue(
                    repo=args.repo,
                    title=title,
                    body=body,
                    labels=labels,
                    token=token,
                    dry_run=args.dry_run,
                )
                if success:
                    tracked_bvids.add(bvid)
                    new_video_count += 1
                else:
                    failed_count += 1

    if failed_count:
        # 有新视频但 Issue 创建失败：看门失效，必须让 workflow 变红（区别于"无新视频"的正常 0）
        print(f"\n[ERROR] Failed to create {failed_count} new video issue(s).", file=sys.stderr)
        print(f"\n[SUMMARY] Inspection completed. Newly tracked videos: {new_video_count}")
        return 1

    print(f"\n[SUMMARY] Inspection completed. Newly tracked videos: {new_video_count}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
