# 定时任务配置指南

## 方案A: 使用系统 Cron（推荐，最简单）

### 1. 编辑 crontab

```bash
crontab -e
```

### 2. 添加定时任务

在打开的编辑器中添加以下内容：

```bash
# 小红书热点采集器 - 每天4次（8点、12点、16点、20点）
# 每次抓取50个热点

0 8 * * * cd /Users/houxueping/.openclaw/workspace/agents/xhs-publisher && /usr/bin/python3 main.py --count=50 >> logs/cron.log 2>&1

0 12 * * * cd /Users/houxueping/.openclaw/workspace/agents/xhs-publisher && /usr/bin/python3 main.py --count=50 >> logs/cron.log 2>&1

0 16 * * * cd /Users/houxueping/.openclaw/workspace/agents/xhs-publisher && /usr/bin/python3 main.py --count=50 >> logs/cron.log 2>&1

0 20 * * * cd /Users/houxueping/.openclaw/workspace/agents/xhs-publisher && /usr/bin/python3 main.py --count=50 >> logs/cron.log 2>&1
```

### 3. 保存退出

- vim: 按 `ESC`，输入 `:wq`，回车
- nano: 按 `Ctrl+X`，输入 `Y`，回车

### 4. 验证配置

```bash
# 查看已配置的定时任务
crontab -l

# 查看cron服务状态（macOS可能不需要）
# Linux: systemctl status cron
```

### 5. 测试运行

不用等到定时时间，可以手动测试：

```bash
cd /Users/houxueping/.openclaw/workspace/agents/xhs-publisher
python3 main.py --count=50
```

### 6. 查看日志

```bash
# 查看cron执行日志
tail -f /Users/houxueping/.openclaw/workspace/agents/xhs-publisher/logs/cron.log

# 查看采集器日志
tail -f /Users/houxueping/.openclaw/workspace/agents/xhs-publisher/logs/collector.log
```

---

## 方案B: 使用 launchd（macOS原生，更可靠）

### 1. 创建配置文件

```bash
nano ~/Library/LaunchAgents/com.xhs.hotspots.plist
```

### 2. 粘贴以下内容

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
    <key>Label</key>
    <string>com.xhs.hotspots</string>

    <key>ProgramArguments</key>
    <array>
        <string>/usr/bin/python3</string>
        <string>/Users/houxueping/.openclaw/workspace/agents/xhs-publisher/main.py</string>
        <string>--count=50</string>
    </array>

    <key>WorkingDirectory</key>
    <string>/Users/houxueping/.openclaw/workspace/agents/xhs-publisher</string>

    <key>StandardOutPath</key>
    <string>/Users/houxueping/.openclaw/workspace/agents/xhs-publisher/logs/cron.log</string>

    <key>StandardErrorPath</key>
    <string>/Users/houxueping/.openclaw/workspace/agents/xhs-publisher/logs/cron.log</string>

    <key>StartCalendarInterval</key>
    <array>
        <dict>
            <key>Hour</key>
            <integer>8</integer>
            <key>Minute</key>
            <integer>0</integer>
        </dict>
        <dict>
            <key>Hour</key>
            <integer>12</integer>
            <key>Minute</key>
            <integer>0</integer>
        </dict>
        <dict>
            <key>Hour</key>
            <integer>16</integer>
            <key>Minute</key>
            <integer>0</integer>
        </dict>
        <dict>
            <key>Hour</key>
            <integer>20</integer>
            <key>Minute</key>
            <integer>0</integer>
        </dict>
    </array>

    <key>RunAtLoad</key>
    <false/>
</dict>
</plist>
```

### 3. 加载定时任务

```bash
launchctl load ~/Library/LaunchAgents/com.xhs.hotspots.plist
```

### 4. 验证状态

```bash
launchctl list | grep xhs
```

### 5. 手动触发测试

```bash
launchctl start com.xhs.hotspots
```

### 6. 查看日志

```bash
tail -f /Users/houxueping/.openclaw/workspace/agents/xhs-publisher/logs/cron.log
```

### 7. 停止/卸载（如需要）

```bash
# 停止
launchctl stop com.xhs.hotspots

# 卸载
launchctl unload ~/Library/LaunchAgents/com.xhs.hotspots.plist

# 删除配置文件
rm ~/Library/LaunchAgents/com.xhs.hotspots.plist
```

---

## 时间表说明

### 建议的抓取时间

```
08:00 - 早上第一批（获取前一晚到早上的热点）
12:00 - 中午第二批（获取上午的热点）
16:00 - 下午第三批（获取下午的热点）
20:00 - 晚上第四批（获取傍晚的热点）
```

### 预期数据量

```
每次抓取: 50个热点
每天4次: 200个热点（去重后约150-180个）
使用量: 16篇文案
余量: 10倍以上
```

---

## 故障排除

### 问题1: Cron任务不执行

**检查1: 确认Python路径**
```bash
which python3
# 输出应该是: /usr/bin/python3
# 如果不是，修改crontab中的路径
```

**检查2: 确认工作目录**
```bash
ls -la /Users/houxueping/.openclaw/workspace/agents/xhs-publisher/
# 确认main.py存在
```

**检查3: 查看cron日志**
```bash
tail -100 logs/cron.log
# 查看是否有错误信息
```

**检查4: 权限问题**
```bash
chmod +x main.py
chmod 755 /Users/houxueping/.openclaw/workspace/agents/xhs-publisher
```

### 问题2: macOS Cron权限问题

macOS可能需要给Cron完整磁盘访问权限：

1. 打开"系统偏好设置" → "安全性与隐私" → "隐私"
2. 选择"完整磁盘访问权限"
3. 点击"+"添加 `/usr/sbin/cron`

### 问题3: launchd任务不执行

```bash
# 查看系统日志
log show --predicate 'eventMessage contains "xhs"' --last 1h

# 重新加载
launchctl unload ~/Library/LaunchAgents/com.xhs.hotspots.plist
launchctl load ~/Library/LaunchAgents/com.xhs.hotspots.plist
```

---

## 验证定时任务是否生效

### 方法1: 修改时间测试

临时修改定时任务为5分钟后执行：

```bash
# 假设现在是14:35，设置14:40执行
# 在crontab中添加：
40 14 * * * cd /Users/houxueping/.openclaw/workspace/agents/xhs-publisher && /usr/bin/python3 main.py --count=10 >> logs/test.log 2>&1
```

5分钟后检查：
```bash
cat logs/test.log
python3 main.py --status
```

### 方法2: 查看下次执行时间

```bash
# Linux
crontab -l | grep xhs

# macOS launchd
launchctl list | grep xhs
```

---

## 推荐配置

**新手推荐：方案A (Cron)**
- 简单易懂
- 一行配置
- 容易调试

**进阶推荐：方案B (launchd)**
- macOS原生
- 更稳定可靠
- 开机自动加载
- 日志管理更好

---

## 快速启动脚本

创建一个快速配置脚本：

```bash
# setup-cron.sh
#!/bin/bash

echo "配置小红书热点采集器定时任务..."

# 添加到crontab
(crontab -l 2>/dev/null; cat <<'EOF'
# 小红书热点采集器 - 每天4次
0 8 * * * cd /Users/houxueping/.openclaw/workspace/agents/xhs-publisher && /usr/bin/python3 main.py --count=50 >> logs/cron.log 2>&1
0 12 * * * cd /Users/houxueping/.openclaw/workspace/agents/xhs-publisher && /usr/bin/python3 main.py --count=50 >> logs/cron.log 2>&1
0 16 * * * cd /Users/houxueping/.openclaw/workspace/agents/xhs-publisher && /usr/bin/python3 main.py --count=50 >> logs/cron.log 2>&1
0 20 * * * cd /Users/houxueping/.openclaw/workspace/agents/xhs-publisher && /usr/bin/python3 main.py --count=50 >> logs/cron.log 2>&1
EOF
) | crontab -

echo "✅ 定时任务已配置！"
echo ""
echo "验证配置："
crontab -l | grep xhs
echo ""
echo "手动测试："
echo "cd /Users/houxueping/.openclaw/workspace/agents/xhs-publisher && python3 main.py"
```

使用：
```bash
chmod +x setup-cron.sh
./setup-cron.sh
```
