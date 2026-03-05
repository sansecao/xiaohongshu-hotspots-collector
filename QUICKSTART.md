# 快速开始

## 🎯 改造完成

Agent已简化为**纯粹的热点采集器**，职责单一：**抓取热点 → 缓存到JSON**

## 📦 工作流程

```
┌─────────────────┐         ┌─────────────────┐
│  Agent          │         │  OpenClaw       │
│  (自动抓取)      │  JSON   │  (生成文案)      │
│  每天4次         │  ──→   │  手动触发        │
└─────────────────┘         └─────────────────┘
```

---

## 🚀 立即开始

### 步骤1: 配置定时任务（5分钟）

**自动配置（推荐）:**
```bash
./setup-cron.sh
```

**手动配置:**
```bash
crontab -e
# 添加以下内容：
0 8,12,16,20 * * * cd ~/.openclaw/workspace/agents/xhs-publisher && python3 main.py --count=50 >> logs/cron.log 2>&1
```

### 步骤2: 测试运行

```bash
# 手动抓取一次测试
python3 main.py --count=10

# 查看热点池状态
python3 main.py --status

# 查看缓存文件
cat cache/hot_topics.json
```

### 步骤3: 等待定时抓取（或立即开始）

```bash
# 如果不想等，立即抓取50个
python3 main.py --count=50
```

### 步骤4: 使用OpenClaw生成文案

在OpenClaw对话中：

```
你: "生成4篇小红书文案"

OpenClaw会：
1. 读取 cache/hot_topics.json
2. 选择4个最佳话题
3. 生成4篇高质量文案
4. 输出markdown格式
```

### 步骤5: 复制发布

- 从OpenClaw输出中复制文案
- 手动发布到小红书

---

## 📁 核心文件

```
cache/hot_topics.json  ← OpenClaw读取此文件
logs/cron.log          ← 定时任务日志
logs/collector.log     ← 采集器日志
```

---

## 🔍 常用命令

```bash
# 手动抓取
python3 main.py --count=50

# 查看状态
python3 main.py --status

# 查看热点池
cat cache/hot_topics.json | jq '.total'

# 查看日志
tail -f logs/cron.log

# 验证定时任务
crontab -l | grep xhs
```

---

## 📊 每日数据流

```
时间  | 操作            | 热点池  | 说明
------|----------------|---------|------------------
08:00 | 自动抓取        | 50个    | 第一批
10:00 | 你生成文案(4篇) | 46个    | 已用4个
12:00 | 自动抓取        | 96个    | 追加第二批
14:00 | 你生成文案(4篇) | 92个    | 已用8个
16:00 | 自动抓取        | 142个   | 追加第三批
18:00 | 你生成文案(4篇) | 138个   | 已用12个
20:00 | 自动抓取        | 188个   | 追加第四批
22:00 | 你生成文案(4篇) | 184个   | 已用16个
```

---

## ⚡ 优势

✅ **自动化** - 定时任务后台运行，无需关心
✅ **充足** - 每天200个热点，只用16个（12倍余量）
✅ **新鲜** - 每天4次更新，保证时效性
✅ **灵活** - OpenClaw生成，质量可控
✅ **简单** - 职责单一，易于维护

---

## 🐛 遇到问题？

1. **定时任务没执行**
   ```bash
   # 查看日志
   tail logs/cron.log

   # 手动测试
   python3 main.py
   ```

2. **热点池为空**
   ```bash
   # 立即抓取
   python3 main.py --count=50
   ```

3. **OpenClaw读取失败**
   ```bash
   # 检查文件是否存在
   ls -la cache/hot_topics.json
   ```

---

## 📚 详细文档

- `README.md` - 完整说明
- `docs/cron-setup.md` - 定时任务配置详解
- `CHANGELOG.md` - 版本历史

---

## 🎉 完成！

现在Agent会自动在后台抓取热点，你只需：
1. 每天告诉OpenClaw："生成4篇小红书文案"
2. 复制文案，手动发布

**简单、可靠、高效！**
