# 内容审查说明

- 输入材料：`/root/clawd/workspace/betterideas-transcripts`
- 处理文件数：117 个 `.srt`
- 生成方式：本地脚本自动清洗字幕、按主题聚类并生成中文 mdBook 草稿
- 已覆盖结构：前言、4 个部分、12 章、案例库、系统地图、附录
- 明确限制：未调用用户指定的 Claude Sonnet 4.6，也未使用缺失的 `distill-ideas` skill 原始实现
- 建议后续：如需要更高文学性与更强章节衔接，可在此基础上用外部大模型逐章润色
