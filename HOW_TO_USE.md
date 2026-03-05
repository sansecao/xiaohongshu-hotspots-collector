# 如何在OpenClaw中使用

## 🎯 一句话说明

**直接对OpenClaw说话，它会自动调用agent抓取热点并生成文案。**

---

## 📝 使用方法

### 方法1: 最简单（推荐）

对OpenClaw说：
```
生成4篇小红书文案
```

OpenClaw会自动：
1. 检查热点池状态（`~/.openclaw/workspace/agents/xhs-publisher/cache/hot_topics.json`）
2. 如果热点不够或过时，自动调用agent抓取：`python3 main.py --source=all --count=50`
3. 读取热点数据并选择4个最佳话题
4. 生成4篇小红书风格文案
5. 输出markdown格式，便于复制

### 方法2: 指定需求

```
生成6篇小红书文案，emoji风格
```

```
生成3篇职场类小红书文案
```

```
重新抓取热点，生成4篇小红书文案
```

---

## 📋 完整示例

**你说：**
```
生成4篇小红书文案
```

**OpenClaw会输出：**
```markdown
# 小红书文案生成结果

## 📊 选题分析
从热点池（共40个）选择了以下4个话题：
1. 腾讯中学生职场体验 - 480万热度
2. 班主任退群 - 150万热度
...

---

## 📝 文案1: 中学生也能去大厂实习了？

姐妹们！我刚看到一个消息...

**标签**：#职场体验 #中学生实习
**来源**：知乎热榜

---

## 📝 文案2: ...
...
```

**你做的：**
1. 复制文案
2. 制作封面
3. 发布到小红书

---

## ⚙️ 后台配置（一次性）

### 配置定时任务（让agent自动抓取热点）

```bash
cd ~/.openclaw/workspace/agents/xhs-publisher
./setup-cron.sh
```

配置后，agent会每天自动抓取4次热点（8点、12点、16点、20点），你只需要对OpenClaw说话即可。

---

## 🔍 检查状态

如果想查看热点池状态：
```bash
cd ~/.openclaw/workspace/agents/xhs-publisher
python3 main.py --status
```

输出：
```
总计: 107 个话题
来源: 知乎、微博、抖音、微信、小红书
```

---

## ❓ 常见问题

**Q: 每次都需要手动抓取热点吗？**
A: 不需要。配置定时任务后，agent自动在后台抓取。OpenClaw会自动检查并使用。

**Q: 我说"生成小红书文案"，OpenClaw不执行怎么办？**
A: OpenClaw会理解你的意图并执行。你也可以更详细地说：
```
帮我从热点池生成4篇小红书文案
热点数据：~/.openclaw/workspace/agents/xhs-publisher/cache/hot_topics.json
```

**Q: 如何避免重复话题？**
A: OpenClaw会自动分析并选择不同的话题。你也可以参考`已发布标题索引.txt`手动排除。

---

## 🎯 总结

**3步使用：**
1. 配置定时任务（一次性）：`./setup-cron.sh`
2. 对OpenClaw说："生成小红书文案"
3. 复制文案，发布

**就这么简单！** 🎉
