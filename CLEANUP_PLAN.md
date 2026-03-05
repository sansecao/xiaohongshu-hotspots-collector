# Agent清理计划

## 🗑️ 需要删除的文件

### 1. 不再需要的模块（7个）
- [x] `modules/writer.py` - 文案生成（OpenClaw负责）
- [x] `modules/writer_old.py` - 旧版文案生成
- [x] `modules/cover.py` - 封面生成（已移除功能）
- [x] `modules/publisher.py` - 自动发布（已移除功能）
- [x] `modules/archiver.py` - 归档模块（已移除功能）
- [x] `modules/selector.py` - 话题筛选（OpenClaw负责）
- [x] `modules/llm_title.py` - LLM标题生成（OpenClaw负责）

### 2. 备份文件（2个）
- [x] `modules/fetcher.py.bak` - 备份
- [x] `modules/fetcher_fixed.py` - 备份

### 3. 旧版输出目录（3个）
- [x] `generated/` - v2.0的输出目录（现在不再生成文案）
- [x] `output/` - v1.0的封面输出目录
- [x] `archive/published-covers/` - 旧版封面归档

### 4. 过时文档（2个）
- [x] `EXAMPLE.md` - v2.0的使用示例
- [x] `USAGE.md` - v2.0的使用说明

## ✅ 需要保留的文件

### 核心文件
- `main.py` - 热点采集器
- `agent.json` - Agent配置
- `requirements.txt` - Python依赖
- `setup-cron.sh` - 快速配置脚本

### 功能模块
- `modules/fetcher.py` - 唯一需要的模块
- `modules/__init__.py` - 模块初始化

### 数据目录
- `cache/` - 热点缓存（核心数据）
- `logs/` - 运行日志

### 参考资料（OpenClaw可能使用）
- `prompts/` - 提示词模板（OpenClaw参考）
- `已发布标题索引.txt` - 防重复（OpenClaw参考）

### 文档
- `README.md` - 主文档
- `QUICKSTART.md` - 快速开始
- `CHANGELOG.md` - 版本历史
- `PROJECT_SUMMARY.md` - 项目总结
- `docs/cron-setup.md` - 定时任务配置

## 📊 清理统计

```
删除文件: 14个
保留文件: 约20个
节省空间: 约100KB
```

## ⚠️ 安全检查

清理前已确认：
- ✅ main.py 只依赖 fetcher.py
- ✅ 无其他脚本依赖待删除的模块
- ✅ OpenClaw独立生成文案，不依赖这些模块
- ✅ 旧输出目录已无用
