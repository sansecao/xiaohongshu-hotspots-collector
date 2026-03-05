# 小红书热点采集器

> 自动采集全网热点，智能缓存去重，为内容创作提供源源不断的灵感素材

## ✨ 这是什么

一个专注于**热点采集**的自动化工具，每天定时从5大平台抓取热点话题，自动去重、归档，为你的内容创作提供源源不断的素材库。

**设计理念：单一职责**
- ✅ 只做热点采集，专注做好一件事
- ✅ 输出标准JSON，方便其他工具调用
- ✅ 自动化运行，无需人工干预

## 🎯 核心功能

- **多平台采集** - 一键聚合5大平台热点
- **智能去重** - 自动识别重复话题
- **定时抓取** - 支持crontab/launchd定时任务
- **自动归档** - 按日期归档历史数据
- **实时统计** - 查看热点池状态和来源分布
- **标准输出** - JSON格式，方便集成到其他工具

## 📡 支持渠道

| 平台 | 特点 | 推荐场景 |
|------|------|----------|
| 🔴 **知乎热榜** | 热度高，质量好 | 职场、知识类内容 |
| 🔵 **微博热搜** | 时效性强 | 热点事件追踪 |
| 🎵 **抖音热榜** | 视频热点 | 短视频选题 |
| 💬 **微信热文** | 深度内容 | 长文创作参考 |
| 📕 **小红书热点** | 同平台热点 | 小红书创作 |

## 🚀 快速开始

### 安装

```bash
git clone <repository>
cd xiaohongshu-hotspots-collector
pip install -r requirements.txt
```

### 基本使用

```bash
# 抓取热点（默认50个，聚合所有平台）
python3 main.py

# 指定平台
python3 main.py --source=zhihu

# 指定数量
python3 main.py --count=100

# 查看热点池状态
python3 main.py --status
```

### 定时自动采集（推荐）

**macOS/Linux (crontab):**

```bash
crontab -e

# 每天4次抓取：8点、12点、16点、20点
0 8,12,16,20 * * * cd /path/to/project && python3 main.py --count=50 >> logs/cron.log 2>&1
```

**macOS (launchd):**

```bash
# 创建 ~/Library/LaunchAgents/com.xhs.hotspots.plist
# 参考 docs/launchd-setup.md
```

## 📦 输出格式

热点数据保存在 `cache/hot_topics.json`：

```json
{
  "date": "20260305",
  "updated_at": "2026-03-05T08:15:23",
  "total": 147,
  "new_added": 45,
  "sources": ["知乎热榜", "微博热搜", "抖音热榜", "微信热文", "小红书热点"],
  "topics": [
    {
      "title": "职场新人如何快速适应",
      "source": "知乎热榜",
      "platform": "zhihu",
      "category": "职场",
      "hot": "2000万热度",
      "rank": 5
    }
  ]
}
```

## 💡 使用场景

### 场景1：配合AI工具生成内容

```
热点采集器（自动后台运行）
         ↓
    hot_topics.json
         ↓
     AI工具读取
         ↓
      生成文案
```

在AI对话中：
```
你: "读取热点池，生成4篇职场类小红书文案"
AI会自动读取 cache/hot_topics.json 并生成内容
```

### 场景2：人工筛选创作

```bash
# 查看今日热点
python3 main.py --status

# 打开JSON文件筛选
cat cache/hot_topics.json | jq '.topics[] | select(.category=="职场")'
```

## 📊 数据管理

### 查看状态

```bash
python3 main.py --status
```

输出：
```
📊 热点池状态
日期: 20260305
总计: 185 个话题

来源分布:
  - 知乎热榜: 50 个
  - 微博热搜: 45 个
  - 抖音热榜: 40 个
  - 微信热文: 30 个
  - 小红书热点: 20 个
```

### 自动归档

```
cache/
├── hot_topics.json          # 今日热点池
└── archive/
    ├── 20260303.json        # 历史数据自动归档
    └── 20260304.json
```

## 🔧 故障排除

<details>
<summary>定时任务没执行？</summary>

```bash
# 检查cron任务
crontab -l

# 查看日志
tail -f logs/cron.log

# 测试Python路径
which python3
```
</details>

<details>
<summary>抓取失败？</summary>

```bash
# 查看错误日志
tail -f logs/collector.log

# 手动测试
python3 main.py --count=10
```
</details>

---

**版本**: v3.0.0 | **许可**: MIT | [更新日志](CHANGELOG.md)
