#!/bin/bash
# 快速配置小红书热点采集器定时任务

echo "🚀 配置小红书热点采集器定时任务..."
echo ""

# 获取当前目录（Agent目录）
AGENT_DIR="$( cd "$( dirname "${BASH_SOURCE[0]}" )" && pwd )"
echo "Agent目录: $AGENT_DIR"
echo ""

# 检查Python
PYTHON_PATH=$(which python3)
if [ -z "$PYTHON_PATH" ]; then
    echo "❌ 错误: 找不到python3"
    exit 1
fi
echo "Python路径: $PYTHON_PATH"
echo ""

# 确认是否继续
echo "将配置以下定时任务（每天4次）:"
echo "  08:00 - 抓取50个热点"
echo "  12:00 - 抓取50个热点"
echo "  16:00 - 抓取50个热点"
echo "  20:00 - 抓取50个热点"
echo ""
read -p "是否继续? (y/n) " -n 1 -r
echo
if [[ ! $REPLY =~ ^[Yy]$ ]]; then
    echo "❌ 取消配置"
    exit 1
fi

# 添加到crontab
(crontab -l 2>/dev/null | grep -v "xhs-publisher"; cat <<EOF
# 小红书热点采集器 - 每天4次
0 8 * * * cd $AGENT_DIR && $PYTHON_PATH main.py --count=50 >> logs/cron.log 2>&1
0 12 * * * cd $AGENT_DIR && $PYTHON_PATH main.py --count=50 >> logs/cron.log 2>&1
0 16 * * * cd $AGENT_DIR && $PYTHON_PATH main.py --count=50 >> logs/cron.log 2>&1
0 20 * * * cd $AGENT_DIR && $PYTHON_PATH main.py --count=50 >> logs/cron.log 2>&1
EOF
) | crontab -

echo ""
echo "✅ 定时任务已配置！"
echo ""
echo "📋 当前Cron配置:"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
crontab -l | grep -A 4 "小红书热点采集器"
echo "━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━"
echo ""
echo "🧪 测试运行:"
echo "cd $AGENT_DIR && python3 main.py --count=10"
echo ""
echo "📊 查看状态:"
echo "python3 main.py --status"
echo ""
echo "📝 查看日志:"
echo "tail -f $AGENT_DIR/logs/cron.log"
echo ""
echo "🎉 完成！定时任务将在每天 8:00、12:00、16:00、20:00 自动执行"
