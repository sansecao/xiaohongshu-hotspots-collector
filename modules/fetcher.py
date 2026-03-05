#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
热点获取模块 - tophub.today 统一抓取版

所有平台统一走 tophub.today，格式一致，无需登录，解析稳定。

平台 URL：
  知乎热榜    https://tophub.today/n/mproPpoq6O  (40条)
  微博热搜    https://tophub.today/n/KqndgxeLl9  (20条)
  抖音热榜    https://tophub.today/n/DpQvNABoNE  (20条)
  微信热文榜  https://tophub.today/n/WnBe01o371  (20条)
  小红书热点  https://tophub.today/n/6Jop2oQRLo  (20条)
  B站热榜     https://tophub.today/n/74KvxwokxM  (15条)
  知乎日报    https://tophub.today/n/KMZd7VOvrO  (40条)
  少数派      https://tophub.today/n/Y2KeDGQdNP  (15条)

fallback：抓取失败时读取本地缓存。

外部热点文件（可选）：
  cache/external_topics.json 由 Cursor agent 预先写入，优先读取，读后自动归档。
"""

import re
import json
import subprocess
from pathlib import Path


class HotTopicFetcher:

    PLATFORMS = {
        'zhihu':       {'name': '知乎热榜',      'url': 'https://tophub.today/n/mproPpoq6O', 'limit': 40, 'enabled': True},
        'weibo':       {'name': '微博热搜',      'url': 'https://tophub.today/n/KqndgxeLl9', 'limit': 20, 'enabled': True},
        'douyin':      {'name': '抖音热榜',      'url': 'https://tophub.today/n/DpQvNABoNE', 'limit': 20, 'enabled': True},
        'weixin':      {'name': '微信24h热文榜', 'url': 'https://tophub.today/n/WnBe01o371', 'limit': 20, 'enabled': True},
        'xiaohongshu': {'name': '小红书热点榜',  'url': 'https://tophub.today/n/6Jop2oQRLo', 'limit': 20, 'enabled': True},
        'bilibili':    {'name': 'B站热榜',       'url': 'https://tophub.today/n/74KvxwokxM', 'limit': 15, 'enabled': True},
        'zhihudaily':  {'name': '知乎日报',      'url': 'https://tophub.today/n/KMZd7VOvrO', 'limit': 40, 'enabled': True},
        'sspai':       {'name': '少数派',        'url': 'https://tophub.today/n/Y2KeDGQdNP', 'limit': 15, 'enabled': True},
    }

    EXCLUDE_KEYWORDS = [
        '伊朗', '美国', '战争', '军事', '导弹', '战机', '阵亡', '遇难',
        '普京', '特朗普', '拜登', '核武器', '空袭', '轰炸',
        '死亡', '尸体', '自杀', '他杀', '谋杀', '强奸', '性侵',
        '政治', '政府', '官员', '腐败', '贪污',
        '股市', '涨停', '跌停', '大盘', '指数',
    ]

    def __init__(self):
        self.cache_dir = Path(__file__).parent.parent / "cache"
        self.cache_dir.mkdir(exist_ok=True)

    # ── 公共入口 ──────────────────────────────────────────────────

    def fetch(self, source='all', count=60):
        # 优先读外部预抓取文件
        external = self._load_external_topics()
        if external:
            print(f"   读取外部预抓取热点：{len(external)} 条")
            return self._deduplicate(external)

        all_topics = []

        if source in ('auto', 'all'):
            for platform_id, cfg in self.PLATFORMS.items():
                if cfg.get('enabled', True):
                    topics = self._fetch_platform(platform_id, cfg.get('limit', 20))
                    all_topics.extend(topics)
                    print(f"   {cfg['name']}: 获取到 {len(topics)} 个话题")
            return self._deduplicate(all_topics)

        elif source in self.PLATFORMS:
            return self._fetch_platform(source, self.PLATFORMS[source].get('limit', count))

        return self._fetch_platform('zhihu', count)

    # ── 平台抓取 ──────────────────────────────────────────────────

    def _fetch_platform(self, platform, count):
        cfg = self.PLATFORMS.get(platform)
        if not cfg:
            return []

        print(f"   正在获取{cfg['name']}...")
        url = cfg['url']
        name = cfg['name']

        html = self._curl_fetch(url)
        if html:
            topics = self._parse_tophub(html, platform, name, count)
            if topics:
                self._save_cache(platform, topics)
                return topics

        # fallback：读缓存
        cached = self._load_cache(platform)
        if cached:
            print(f"   使用{name}缓存数据（{len(cached)}条）")
            return cached[:count]

        return []

    # ── tophub HTML 抓取 ─────────────────────────────────────────

    def _curl_fetch(self, url):
        try:
            result = subprocess.run(
                ['curl', '-s', '-L', '--max-time', '15',
                 '-H', 'User-Agent: Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                 '-H', 'Accept-Language: zh-CN,zh;q=0.9',
                 '-H', 'Accept: text/html,application/xhtml+xml',
                 url],
                capture_output=True, text=True, timeout=20
            )
            if result.returncode == 0 and len(result.stdout) > 500:
                return result.stdout
        except Exception as e:
            print(f"   curl 失败: {e}")
        return None

    # ── tophub 统一解析 ───────────────────────────────────────────

    def _parse_tophub(self, html, platform, name, count):
        """
        tophub.today 页面统一解析。

        页面文本结构（去标签后）：
            1.
            话题标题
            xxx 万热度  /  xxx万  /  xxx次播放
            2.
            ...
        """
        # 去掉 script / style 块，再去标签
        html = re.sub(r'<script[^>]*>.*?</script>', '', html, flags=re.DOTALL)
        html = re.sub(r'<style[^>]*>.*?</style>',  '', html, flags=re.DOTALL)
        text = re.sub(r'<[^>]+>', '\n', html)

        # 解码 HTML 实体（保留中文，去掉图标字符）
        text = re.sub(r'&#x[0-9a-fA-F]+;', '', text)   # 十六进制实体（图标）
        text = re.sub(r'&[a-z]+;', ' ', text)            # 命名实体
        text = re.sub(r'&#\d+;', '', text)               # 十进制实体

        lines = [l.strip() for l in text.split('\n') if l.strip()]

        topics = []
        i = 0
        # 找到热榜正文开始位置（跳过导航区）
        start_i = 0
        for idx, line in enumerate(lines):
            if re.match(r'^1\.$', line):
                start_i = idx
                break

        i = start_i
        while i < len(lines) and len(topics) < count:
            line = lines[i]

            if re.match(r'^\d+\.$', line):
                rank = int(line[:-1])
                title = ''
                hot = ''

                # 下一个非空行就是标题
                j = i + 1
                while j < len(lines):
                    candidate = lines[j]
                    # 跳过纯数字序号、广告、导航词
                    if (candidate and
                            not re.match(r'^\d+\.$', candidate) and
                            not re.match(r'^[\d.]+\s*(万热度|万|次播放|亿)?$', candidate) and
                            len(candidate) > 4 and
                            not any(x in candidate for x in ['登录', '注册', '首页', '订阅', '历史快照', '分钟前'])):
                        title = candidate
                        j += 1
                        break
                    j += 1

                # 标题后找热度（最多往后看3行）
                for k in range(j, min(j + 3, len(lines))):
                    candidate = lines[k]
                    if re.search(r'\d+[\s]*(万热度|万|次播放|亿)', candidate):
                        hot = candidate.strip()
                        break

                if title and not self._should_exclude(title):
                    topics.append({
                        'rank': rank,
                        'title': title,
                        'hot': hot or '未知',
                        'source': name,
                        'platform': platform,
                    })

                i = j
            else:
                i += 1

        return topics

    # ── 外部预抓取文件 ────────────────────────────────────────────

    def _load_external_topics(self):
        ext_file = self.cache_dir / "external_topics.json"
        if not ext_file.exists():
            return None
        try:
            with open(ext_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            ext_file.rename(self.cache_dir / "external_topics_used.json")
            return [t for t in data if not self._should_exclude(t.get('title', ''))]
        except Exception as e:
            print(f"   读取外部热点文件失败: {e}")
            return None

    # ── 工具方法 ─────────────────────────────────────────────────

    def _deduplicate(self, topics):
        seen = set()
        result = []
        for t in topics:
            key = t.get('title', '')[:20]
            if key and key not in seen:
                seen.add(key)
                result.append(t)
        return result

    def _should_exclude(self, title):
        return any(kw in title for kw in self.EXCLUDE_KEYWORDS)

    def _save_cache(self, platform, topics):
        try:
            with open(self.cache_dir / f"{platform}_topics.json", 'w', encoding='utf-8') as f:
                json.dump(topics, f, ensure_ascii=False, indent=2)
        except Exception:
            pass

    def _load_cache(self, platform):
        cache_file = self.cache_dir / f"{platform}_topics.json"
        if cache_file.exists():
            try:
                with open(cache_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
            except Exception:
                pass
        return None
