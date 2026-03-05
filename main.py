#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
小红书热点采集器 - 专注于抓取和缓存热点
"""

import sys
import json
import shutil
import argparse
import subprocess
from pathlib import Path
from datetime import datetime

# 添加模块路径
sys.path.insert(0, str(Path(__file__).parent / "modules"))

from fetcher import HotTopicFetcher


class HotTopicsCollector:
    """热点采集器 - 只负责抓取和缓存热点"""

    def __init__(self):
        self.agent_dir = Path(__file__).parent.resolve()
        self.cache_dir = self.agent_dir / "cache"
        self.cache_dir.mkdir(exist_ok=True)
        self.archive_dir = self.cache_dir / "archive"
        self.archive_dir.mkdir(exist_ok=True)
        self.logs_dir = self.agent_dir / "logs"
        self.logs_dir.mkdir(exist_ok=True)

        self.cache_file = self.cache_dir / "hot_topics.json"
        self.fetcher = HotTopicFetcher()

    def run(self, source='all', count=50):
        """
        抓取热点并缓存

        Args:
            source: 热点来源 (all, zhihu, weibo, douyin, weixin, xiaohongshu)
            count: 抓取数量
        """
        today = datetime.now().strftime("%Y%m%d")
        now = datetime.now()

        print(f"🚀 热点采集器启动")
        print(f"   时间: {now.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"   来源: {source}")
        print(f"   目标数量: {count}")
        print()

        try:
            # Step 1: 抓取新热点
            print("🔍 Step 1: 抓取热点...")
            new_topics = self.fetcher.fetch(source=source, count=count)
            print(f"   本次抓取: {len(new_topics)} 个话题")

            # Step 2: 读取现有热点池
            print("\n📖 Step 2: 读取现有热点池...")
            existing_topics = []
            should_archive = False

            if self.cache_file.exists():
                with open(self.cache_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)

                # 检查是否是今天的数据
                if data.get('date') == today:
                    existing_topics = data.get('topics', [])
                    print(f"   今日已有: {len(existing_topics)} 个话题")
                else:
                    # 需要归档昨天的数据
                    should_archive = True
                    old_date = data.get('date', 'unknown')
                    print(f"   发现旧数据 ({old_date})，将归档")
            else:
                print(f"   首次运行，创建新缓存")

            # Step 3: 归档旧数据
            if should_archive:
                print("\n📦 Step 3: 归档旧数据...")
                with open(self.cache_file, 'r', encoding='utf-8') as f:
                    old_data = json.load(f)
                old_date = old_data.get('date', 'unknown')
                archive_file = self.archive_dir / f"{old_date}.json"
                shutil.copy(self.cache_file, archive_file)
                print(f"   已归档到: {archive_file.name}")
                existing_topics = []  # 清空，开始新的一天

            # Step 4: 去重合并
            print(f"\n🔄 Step {'4' if should_archive else '3'}: 去重合并...")
            existing_titles = {t['title'] for t in existing_topics}
            unique_new_topics = [t for t in new_topics if t['title'] not in existing_titles]
            all_topics = existing_topics + unique_new_topics

            print(f"   去重前: {len(new_topics)} 个")
            print(f"   去重后: {len(unique_new_topics)} 个新话题")
            print(f"   总计: {len(all_topics)} 个话题")

            # Step 5: 保存到缓存
            print(f"\n💾 Step {'5' if should_archive else '4'}: 保存到缓存...")

            # 统计来源分布
            sources_count = {}
            for topic in all_topics:
                source_name = topic.get('source', '未知')
                sources_count[source_name] = sources_count.get(source_name, 0) + 1

            # 统计分类分布
            categories_count = {}
            for topic in all_topics:
                category = topic.get('category', '其他')
                categories_count[category] = categories_count.get(category, 0) + 1

            output = {
                "date": today,
                "updated_at": now.isoformat(),
                "total": len(all_topics),
                "new_added": len(unique_new_topics),
                "sources": list(sources_count.keys()),
                "sources_count": sources_count,
                "categories_count": categories_count,
                "topics": all_topics
            }

            with open(self.cache_file, 'w', encoding='utf-8') as f:
                json.dump(output, f, ensure_ascii=False, indent=2)

            print(f"   保存位置: {self.cache_file}")

            # Step 6: 显示统计信息
            print("\n" + "="*50)
            print("📊 统计信息")
            print("="*50)
            print(f"日期: {today}")
            print(f"总计: {len(all_topics)} 个话题")
            print(f"本次新增: {len(unique_new_topics)} 个")
            print()
            print("来源分布:")
            for source_name, cnt in sources_count.items():
                print(f"  - {source_name}: {cnt} 个")
            print()
            print("分类分布:")
            for category, cnt in sorted(categories_count.items(), key=lambda x: x[1], reverse=True):
                print(f"  - {category}: {cnt} 个")

            # 记录日志
            self._log_success(output)

            # 发送macOS通知
            self._send_notification(len(all_topics), len(unique_new_topics), sources_count)

            return {
                "status": "success",
                "total": len(all_topics),
                "new_added": len(unique_new_topics)
            }

        except Exception as e:
            print(f"\n❌ 错误: {e}")
            self._log_error(str(e))
            return {
                "status": "error",
                "error": str(e)
            }

    def _log_success(self, data):
        """记录成功日志"""
        log_file = self.logs_dir / "collector.log"
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "status": "success",
            "total": data['total'],
            "new_added": data['new_added'],
            "sources": data['sources']
        }

        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(json.dumps(log_entry, ensure_ascii=False) + "\n")

    def _log_error(self, error):
        """记录错误日志"""
        log_file = self.logs_dir / "collector.log"
        log_entry = {
            "timestamp": datetime.now().isoformat(),
            "status": "error",
            "error": error
        }

        with open(log_file, 'a', encoding='utf-8') as f:
            f.write(json.dumps(log_entry, ensure_ascii=False) + "\n")

    def _send_notification(self, total, new_added, sources_count):
        """发送macOS系统通知"""
        try:
            # 构建来源详情
            source_details = []
            for source_name, count in sources_count.items():
                short_name = source_name.replace('热榜', '').replace('热搜', '').replace('热点榜', '').replace('24h热文榜', '')
                source_details.append(f"{short_name}{count}")

            sources_text = "、".join(source_details)

            # 构建通知消息
            if new_added > 0:
                title = f"热点采集成功 - 新增{new_added}个"
                message = f"总计{total}个 | {sources_text}"
            else:
                title = "热点采集完成"
                message = f"总计{total}个 | {sources_text}"

            print(f"\n📱 发送通知: {title} - {message}")

            result = subprocess.run([
                'osascript', '-e',
                f'display notification "{message}" with title "{title}"'
            ], capture_output=True, text=True)

            if result.returncode != 0:
                print(f"   通知发送失败: {result.stderr}")
            else:
                print(f"   通知已发送 ✓")

        except Exception as e:
            print(f"   通知发送异常: {e}")
            # 通知失败不影响主流程
            pass

    def show_status(self):
        """显示当前热点池状态"""
        if not self.cache_file.exists():
            print("❌ 热点池为空，请先运行采集")
            return

        with open(self.cache_file, 'r', encoding='utf-8') as f:
            data = json.load(f)

        print("="*50)
        print("📊 热点池状态")
        print("="*50)
        print(f"日期: {data.get('date')}")
        print(f"最后更新: {data.get('updated_at')}")
        print(f"总计: {data.get('total')} 个话题")
        print()
        print("来源分布:")
        for source_name, cnt in data.get('sources_count', {}).items():
            print(f"  - {source_name}: {cnt} 个")
        print()
        print("分类分布:")
        for category, cnt in sorted(data.get('categories_count', {}).items(), key=lambda x: x[1], reverse=True)[:5]:
            print(f"  - {category}: {cnt} 个")
        print()
        print(f"数据文件: {self.cache_file}")


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='小红书热点采集器 - 专注于抓取和缓存热点')
    parser.add_argument('--source', default='all',
                       choices=['all', 'zhihu', 'weibo', 'douyin', 'weixin', 'xiaohongshu', 'bilibili', 'zhihudaily', 'sspai'],
                       help='热点来源平台')
    parser.add_argument('--count', type=int, default=50,
                       help='抓取数量（默认50）')
    parser.add_argument('--status', action='store_true',
                       help='查看热点池状态')

    args = parser.parse_args()

    collector = HotTopicsCollector()

    if args.status:
        collector.show_status()
    else:
        result = collector.run(source=args.source, count=args.count)

        if result['status'] == 'success':
            print("\n✅ 采集完成!")
            print(f"   💡 OpenClaw可以读取: {collector.cache_file}")
            sys.exit(0)
        else:
            print("\n❌ 采集失败!")
            sys.exit(1)


if __name__ == '__main__':
    main()
