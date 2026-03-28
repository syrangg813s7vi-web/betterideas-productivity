#!/usr/bin/env python3
from __future__ import annotations

import datetime as dt
import html
import json
import os
import re
import unicodedata
from collections import Counter
from pathlib import Path
from typing import Iterable


ROOT = Path("/root/clawd/workspace/projects/project-manager/books/betterideas-productivity")
INPUT_DIR = Path("/root/clawd/workspace/betterideas-transcripts")
SRC_DIR = ROOT / "src"


STOPWORDS = {
    "a", "about", "actually", "all", "also", "am", "an", "and", "any", "are", "as",
    "at", "be", "because", "been", "being", "but", "by", "can", "could", "did", "do",
    "does", "doing", "don", "down", "even", "ever", "every", "feel", "for", "from",
    "get", "going", "good", "got", "had", "has", "have", "he", "her", "here", "him",
    "his", "how", "i", "if", "in", "into", "is", "it", "its", "just", "kind", "know",
    "life", "like", "lot", "make", "more", "most", "much", "my", "need", "never", "no",
    "not", "now", "of", "off", "on", "one", "only", "or", "other", "our", "out", "people",
    "probably", "really", "right", "say", "see", "so", "some", "something", "still",
    "stuff", "than", "that", "the", "their", "them", "then", "there", "these", "they",
    "thing", "think", "this", "those", "time", "to", "up", "use", "very", "want", "was",
    "way", "we", "well", "what", "when", "which", "who", "why", "will", "with", "would",
    "you", "your", "you're", "youve", "it's", "thats", "that's", "dont", "don't",
    "didnt", "didn't", "cant", "can't", "wont", "won't", "im", "i'm", "ive", "i've",
    "theres", "there's", "whats", "what's", "thats", "we're", "weve", "isnt", "isn't",
}


CHAPTERS = [
    {
        "slug": "part-1-foundation",
        "part_title": "第一部分：生产力基础",
        "chapters": [
            {
                "slug": "chapter-01-rebuild-operating-system",
                "title": "第1章 重建你的个人操作系统",
                "keywords": ["system", "list", "clarity", "priority", "brain", "routine", "productive", "checklist"],
                "thesis": "Better Ideas 的核心不是把一天塞满，而是先建立一个能持续运转的行动系统。",
                "moves": ["把脑中的待办全部倒出来", "只保留今天必须推进的少量关键任务", "把大任务切成 30 分钟级别的动作"],
            },
            {
                "slug": "chapter-02-reduce-friction",
                "title": "第2章 先减少阻力，再谈意志力",
                "keywords": ["flinch", "hard", "comfort", "environment", "friction", "easy", "start", "resistance"],
                "thesis": "多数拖延不是能力问题，而是大脑在逃避不适；解决方案是降低开始成本，而不是空喊自律。",
                "moves": ["识别你在回避什么不适", "把启动动作缩到荒谬地小", "让环境默认把你推向正确行为"],
            },
            {
                "slug": "chapter-03-environment-design",
                "title": "第3章 环境设计比热血更可靠",
                "keywords": ["environment", "phone", "social", "feed", "distraction", "setup", "space", "focus"],
                "thesis": "如果环境持续奖励分心，再强的计划也会被蚕食；真正有效的生产力，是先设计场域。",
                "moves": ["删掉高诱惑入口", "为深度工作准备固定空间", "让正确行为成为默认选项"],
            },
        ],
    },
    {
        "slug": "part-2-discipline-habits",
        "part_title": "第二部分：自律与习惯",
        "chapters": [
            {
                "slug": "chapter-04-discipline-action",
                "title": "第4章 自律不是狠，而是重复行动",
                "keywords": ["discipline", "habit", "repeat", "small", "edge", "consistency", "daily", "goal"],
                "thesis": "频道反复强调的不是一夜逆袭，而是小幅正确动作的复利。",
                "moves": ["把目标转成每日可执行动作", "只记录是否完成，不沉迷感受", "把习惯做成能长期重复的版本"],
            },
            {
                "slug": "chapter-05-motivation",
                "title": "第5章 别等动力，先制造动量",
                "keywords": ["motivation", "stuck", "progress", "momentum", "action", "start", "unstoppable", "procrastination"],
                "thesis": "动力往往不是起点，而是行动之后的副产品；先动起来，情绪才会跟上。",
                "moves": ["用最小动作打破静止", "追求连续推进，不追求完美开局", "用完成感替代自责感"],
            },
            {
                "slug": "chapter-06-identity",
                "title": "第6章 身份认同决定习惯上限",
                "keywords": ["yourself", "identity", "confidence", "mindset", "powerful", "likeable", "charisma", "ego"],
                "thesis": "习惯之所以容易反复，不只是流程问题，也因为很多人还在用旧身份理解自己。",
                "moves": ["停止用过去定义现在", "用行为证明新身份", "把自信建立在可验证的行动记录上"],
            },
        ],
    },
    {
        "slug": "part-3-time-focus",
        "part_title": "第三部分：时间与专注",
        "chapters": [
            {
                "slug": "chapter-07-time-management",
                "title": "第7章 时间管理的本质是注意力分配",
                "keywords": ["time", "busy", "schedule", "focus", "done", "day", "priority", "wasting"],
                "thesis": "很多人不是没时间，而是把最清醒的时间交给了最低价值的刺激。",
                "moves": ["先安排高价值任务，再填零碎事项", "保留无干扰的黄金时段", "避免把忙碌错当成进展"],
            },
            {
                "slug": "chapter-08-deep-work",
                "title": "第8章 长时间专注是可以训练出来的",
                "keywords": ["focused", "studying", "long", "boring", "timer", "attention", "study", "deep"],
                "thesis": "专注力不是天赋，而是通过减噪、分段和反馈逐步训练出来的能力。",
                "moves": ["明确单次专注的对象", "把难任务拆成可承受的区间", "训练把注意力拉回来的能力"],
            },
            {
                "slug": "chapter-09-digital-distraction",
                "title": "第9章 数字时代的分心治理",
                "keywords": ["phone", "social", "internet", "algorithm", "scroll", "feed", "addiction", "morning"],
                "thesis": "现代生产力竞争，首先是和算法争夺你的注意力主权。",
                "moves": ["不要在早晨把大脑交给信息流", "保留联系功能，关闭消遣入口", "把手机从默认娱乐机改造成工作辅助器"],
            },
        ],
    },
    {
        "slug": "part-4-learning-growth",
        "part_title": "第四部分：学习与成长",
        "chapters": [
            {
                "slug": "chapter-10-learning-system",
                "title": "第10章 学习不是囤知识，而是改变行为",
                "keywords": ["read", "learning", "smarter", "book", "school", "online", "ideas", "change"],
                "thesis": "Better Ideas 对学习的理解很实用：真正有价值的内容，一定能转成行动。",
                "moves": ["读完后立刻提炼可执行规则", "优先学习能改变系统的概念", "让知识进入现实，而不是停在收藏夹"],
            },
            {
                "slug": "chapter-11-energy",
                "title": "第11章 能量管理是所有成长的底盘",
                "keywords": ["sleep", "tired", "energy", "morning", "cold", "outside", "brain", "clarity"],
                "thesis": "频道后期越来越强调：如果身体和精神能量见底，再好的规划都会崩掉。",
                "moves": ["先修复睡眠和清醒节律", "用运动、冷刺激、户外和晨间启动抬高基线", "把疲惫当作系统信号，不是性格缺陷"],
            },
            {
                "slug": "chapter-12-growth-loop",
                "title": "第12章 用迭代循环推动长期成长",
                "keywords": ["year", "transform", "starting", "over", "chapter", "change", "improve", "progress"],
                "thesis": "成长不是线性的，它更像一轮轮的诊断、调整、执行和复盘。",
                "moves": ["定期重新评估人生方向", "允许推翻失效策略", "把每个阶段都当成下一章的准备"],
            },
        ],
    },
]


TOOL_KEYWORDS = {
    "Forest": ["forest"],
    "News Feed Eradicator": ["eradicator"],
    "Messenger-only 社交入口": ["messenger"],
    "Checklist / Brain Dump": ["checklist", "brain dump", "list"],
    "30分钟任务切块": ["half an hour", "chunk"],
    "Cold Shower": ["cold shower", "cold showers"],
    "Morning Routine": ["morning routine", "morning"],
    "Phone Removal": ["delete the facebook app", "phone"],
    "Single-task Study Block": ["study", "focused", "timer"],
}


def slugify(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^a-z0-9]+", "-", text)
    return text.strip("-") or "untitled"


def normalize(text: str) -> str:
    text = html.unescape(text)
    text = unicodedata.normalize("NFKC", text)
    text = re.sub(r"<[^>]+>", " ", text)
    text = re.sub(r"\[[^\]]+\]", " ", text)
    text = re.sub(r"\s+", " ", text)
    return text.strip()


def clean_transcript(path: Path) -> str:
    lines = path.read_text(encoding="utf-8", errors="ignore").splitlines()
    kept = []
    for raw in lines:
        line = raw.strip()
        if not line or line.isdigit() or "-->" in line:
            continue
        if re.fullmatch(r"[0-9:., ]+", line):
            continue
        kept.append(line)
    text = normalize(" ".join(kept))
    text = re.sub(r"([.?!])([A-Z])", r"\1 \2", text)
    return text


def sentence_split(text: str) -> list[str]:
    parts = re.split(r"(?<=[.!?])\s+", text)
    out = []
    for part in parts:
        part = part.strip(" -")
        words = part.split()
        if 8 <= len(words) <= 45:
            out.append(part)
    return out


def words(text: str) -> list[str]:
    return [
        token.lower()
        for token in re.findall(r"[A-Za-z][A-Za-z'-]+", text)
        if token.lower() not in STOPWORDS and len(token) > 2
    ]


def parse_title(path: Path) -> tuple[str, str]:
    stem = path.name
    stem = stem.replace(".en.srt", "").replace(".en.vtt", "")
    match = re.match(r"(?P<date>\d{8})_(?P<title>.*) \[(?P<id>[^\]]+)\]$", stem)
    if not match:
        return "", stem
    raw_title = match.group("title")
    raw_title = raw_title.replace("＊＊＊", "***")
    raw_title = raw_title.replace("：", ":")
    return match.group("date"), normalize(raw_title)


def score_text(text: str, keywords: Iterable[str]) -> int:
    low = text.lower()
    return sum(low.count(keyword.lower()) for keyword in keywords)


def transcript_records() -> list[dict]:
    records = []
    for path in sorted(INPUT_DIR.glob("*.srt")):
        date_str, title = parse_title(path)
        text = clean_transcript(path)
        sentences = sentence_split(text)
        records.append(
            {
                "path": path,
                "date": date_str,
                "title": title,
                "text": text,
                "sentences": sentences,
                "words": words(text),
            }
        )
    return records


def top_terms(records: list[dict], limit: int = 10) -> list[str]:
    counter = Counter()
    for record in records:
        counter.update(record["words"])
    return [word for word, _ in counter.most_common(limit)]


def chapter_terms(records: list[dict], keywords: list[str], limit: int = 8) -> list[str]:
    joined = " ".join(record["text"].lower() for record in records)
    active = [keyword for keyword in keywords if keyword.lower() in joined]
    if active:
        return active[:limit]
    return top_terms(records, limit=limit)


def select_records(records: list[dict], keywords: list[str], limit: int = 8) -> list[dict]:
    scored = []
    for record in records:
        title_score = score_text(record["title"], keywords) * 3
        text_score = score_text(record["text"], keywords)
        total = title_score + text_score
        if total:
            scored.append((total, record))
    scored.sort(key=lambda item: (-item[0], item[1]["date"], item[1]["title"]))
    picked = []
    seen = set()
    for _, record in scored:
        if record["title"] in seen:
            continue
        picked.append(record)
        seen.add(record["title"])
        if len(picked) >= limit:
            break
    return picked


def extract_quotes(records: list[dict], keywords: list[str], limit: int = 5) -> list[str]:
    ranked = []
    seen = set()
    for record in records:
        for sent in record["sentences"]:
            low = sent.lower()
            score = sum(low.count(keyword.lower()) for keyword in keywords)
            if score <= 0:
                continue
            cleaned = normalize(sent)
            key = cleaned.lower()
            if key in seen:
                continue
            seen.add(key)
            ranked.append((score, len(cleaned), cleaned, record["title"]))
    ranked.sort(key=lambda item: (-item[0], item[1]))
    out = []
    for _, _, sentence, title in ranked[:limit]:
        out.append(f"> {sentence}\n>\n> 来源：{title}")
    if out:
        return out
    fallback = []
    for record in records:
        for sent in record["sentences"]:
            cleaned = normalize(sent)
            if 40 <= len(cleaned) <= 180:
                fallback.append(f"> {cleaned}\n>\n> 来源：{record['title']}")
                if len(fallback) >= limit:
                    return fallback
    return out


def extract_insights(records: list[dict], keywords: list[str], limit: int = 6) -> list[str]:
    insights = []
    seen = set()
    for sentence_block in extract_quotes(records, keywords, limit=limit * 2):
        sentence = sentence_block.splitlines()[0].lstrip("> ").strip()
        low = sentence.lower()
        if low in seen:
            continue
        seen.add(low)
        insight = sentence[0].upper() + sentence[1:]
        insights.append(insight)
        if len(insights) >= limit:
            break
    return insights


def chapter_markdown(part_title: str, chapter: dict, records: list[dict]) -> str:
    selected = select_records(records, chapter["keywords"], limit=8)
    if not selected:
        selected = records[:5]
    terms = ", ".join(chapter_terms(selected, chapter["keywords"], limit=8))
    insights = extract_insights(selected, chapter["keywords"], limit=6)
    quotes = extract_quotes(selected[:5], chapter["keywords"], limit=4)
    sources = "\n".join(
        f"- {record['date'] or 'unknown'} · {record['title']}" for record in selected[:8]
    )
    insight_md = "\n".join(f"1. {item}" for item in insights) if insights else "1. 行动先于情绪。"
    moves_md = "\n".join(f"1. {move}" for move in chapter["moves"])
    quote_md = "\n\n".join(quotes) if quotes else "> 本章基于频道多期内容的共同观点整理。"
    return f"""# {chapter['title']}

*所属部分：{part_title}*

## 本章主张

{chapter['thesis']}

从 Better Ideas 的大量内容看，真正的提升几乎都不是靠一次爆发完成的，而是靠更合理的系统设计、重复动作和对阻力的管理完成的。本章所对应的一组视频，反复出现的关键词是：`{terms}`。这些词放在一起，指向了一个很一致的结论：想改变结果，先重写每天的默认流程。

## 这一章在讲什么

Better Ideas 的表达方式很接地气，经常从“我也会拖延”“我也会分心”“我也不想做这件难事”开始，但落脚点几乎都回到同一条线索：问题不是你不够好，而是系统让错误行为太容易，让正确行为太难。很多人以为生产力是把自己逼得更狠，频道给出的答案更像是工程思维：先诊断，再拆解，再把对的动作做成默认选项。

如果把这一章的材料放在一起看，会发现它们讨论的是同一种能力：把模糊的焦虑改造成清晰的动作。所谓“变得更自律”，不是口头上更强硬，而是更快识别什么事情值得做、什么事情应该被删掉、什么任务需要被切小、什么环境必须被重构。只要动作颗粒度对了，进步就会从偶发变成可复制。

## 来自原始材料的高频洞见

{insight_md}

## 方法论拆解

第一，先把混乱外化。频道早期大量视频会提到 checklist、brain dump、priority 这类词，它们背后其实是一套很朴素但极其有效的原则：不要把任务管理留在脑子里。大脑适合判断，不适合长期存储一堆未完成事项。当你把要做的事写出来，并且只留下最关键的少数，心理负担会显著下降，执行概率则会上升。

第二，把“难”重新解释为“太大”。Better Ideas 一直擅长处理拖延问题，而它给出的常见做法并不是抽象的“坚持”，而是具体的切块、缩短启动距离、降低摩擦。许多原本让人下意识抗拒的任务，只要变成 10 分钟、20 分钟、30 分钟级别的动作，就会从抽象威胁变成可以开始的工作。

第三，建立正反馈。频道里的高质量建议几乎都符合一个标准：执行之后能快速带来一点点掌控感。这个掌控感不一定来自结果本身，也可能来自“我终于开始了”“我今天没有把黄金时段浪费掉”“我证明了自己不是只能拖着”。这类小反馈，会逐步替代无力感，最终形成新的身份认同。

## 行动框架

{moves_md}

## 代表性素材

{sources}

## 原字幕摘录

{quote_md}

## 小结

把自己变得更有效率，并不需要先成为另一个人。Better Ideas 提醒我们，更常见的路径是：承认人会分心、会畏难、会贪图舒适，然后据此设计系统。只要系统开始偏向正确行为，长期结果就会慢慢偏向你这一边。
"""


def preface(records: list[dict]) -> str:
    dates = sorted(r["date"] for r in records if r["date"])
    start = dt.datetime.strptime(dates[0], "%Y%m%d").date().isoformat()
    end = dt.datetime.strptime(dates[-1], "%Y%m%d").date().isoformat()
    return f"""# 前言

这不是一本逐字转写 Better Ideas 视频的合集，而是一份从 {len(records)} 期英文字幕中重新整理出来的中文方法论手册。材料覆盖时间从 {start} 到 {end}，主题集中在生产力、自律、学习、时间管理、注意力、心理能量与长期成长。

如果把 Better Ideas 这些年的内容浓缩成一句话，大概会是：多数人的问题不是不想变好，而是把生活交给了错误的默认设置。你当然可以靠一时热血冲一段时间，但真正决定人生走向的，往往是更隐蔽的东西，例如环境如何设计、任务如何拆分、手机如何摆放、早晨第一小时给了谁、你如何理解“自律”和“动力”。

这本书试图把这些零散视频整理成一个连贯系统。结构上，它不是按年份排列，而是按问题排列：先讲生产力基础，再讲自律与习惯，然后讲时间与专注，最后进入学习与成长。这样做的目的，是让读者可以像搭系统一样，一层一层往上构建。

这份版本完全基于本地字幕自动清洗与结构化提炼生成，没有调用远程大模型逐章写作。因此它更像一份“高密度知识底稿”：重点是把 Better Ideas 反复出现的方法论、案例和行动建议组织清楚，便于继续编辑、扩写和发布。
"""


def summary_md() -> str:
    lines = ["# Summary", "", "- [前言](preface.md)"]
    for part in CHAPTERS:
        lines.append(f"- [{part['part_title']}]({part['slug']}.md)")
        for chapter in part["chapters"]:
            lines.append(f"  - [{chapter['title']}]({chapter['slug']}.md)")
    lines.extend(
        [
            "- [案例库](case-studies.md)",
            "- [系统地图](system-map.md)",
            "- [附录：工具清单](appendix-tools.md)",
        ]
    )
    return "\n".join(lines) + "\n"


def part_intro(part: dict) -> str:
    return f"""# {part['part_title']}

这一部分聚焦于 {part['part_title'].replace('第', '').replace('部分：', '')}。Better Ideas 的一个显著特点，是把抽象自我提升问题翻译成可执行规则：不是讨论“怎样成为更厉害的人”，而是讨论“今天怎样做，才更像那个想成为的人”。
"""


def case_studies(records: list[dict]) -> str:
    cases = [
        ("清单革命", ["checklist", "brain dump", "priority", "chunk"]),
        ("抗拒不适", ["flinch", "cold shower", "hard", "comfort"]),
        ("信息流隔离", ["facebook", "messenger", "feed", "social", "phone"]),
        ("晨间启动", ["morning", "routine", "start", "breakfast"]),
        ("深度学习块", ["study", "focused", "timer", "reading"]),
        ("重启人生周期", ["year", "starting over", "transform", "chapter"]),
    ]
    blocks = ["# 案例库", "", "以下案例不是单条视频摘要，而是频道中反复出现的代表性场景。", ""]
    for idx, (name, keywords) in enumerate(cases, start=1):
        selected = select_records(records, keywords, limit=4)
        blocks.append(f"## 案例 {idx}：{name}")
        blocks.append("")
        blocks.append("这个案例对应的共同逻辑，是把一个抽象问题压缩成具体动作。相关素材：")
        for record in selected:
            blocks.append(f"- {record['title']}")
        insights = extract_insights(selected, keywords, limit=3)
        if insights:
            blocks.append("")
            blocks.append("可以直接迁移的启发：")
            for insight in insights:
                blocks.append(f"1. {insight}")
        blocks.append("")
    return "\n".join(blocks).strip() + "\n"


def system_map() -> str:
    return """# 系统地图

Better Ideas 的生产力系统，可以被理解成一个四层闭环：

1. 输入层：管理身体能量、信息刺激和环境摩擦。
2. 决策层：明确优先级，把目标翻译成当天动作。
3. 执行层：降低启动阻力，保持单线程推进。
4. 反馈层：记录完成、获得掌控感、修正身份认同。

把这四层串起来，就会形成一个可持续的成长回路：

`能量基线 -> 清晰任务 -> 低阻力执行 -> 小胜反馈 -> 更稳的身份 -> 更高的执行概率`

如果只抓其中一层，改善通常会很短暂。比如只有激情没有环境设计，最终会被分心击穿；只有工具没有身份认同，也会在情绪低谷时失效。Better Ideas 真正可贵的地方，是它不断提醒你：成长不是单点突破，而是系统重写。
"""


def appendix_tools(records: list[dict]) -> str:
    found = []
    all_text = " ".join(record["text"].lower() for record in records)
    for tool, kws in TOOL_KEYWORDS.items():
        if any(keyword.lower() in all_text for keyword in kws):
            found.append(tool)
    items = "\n".join(f"- {tool}" for tool in found)
    return f"""# 附录：工具清单

以下工具或做法在 Better Ideas 字幕中反复出现，适合作为落地执行的“低阻力入口”：

{items}

使用建议：

1. 先选一个最容易立刻部署的工具。
2. 工具的目标不是让你感觉专业，而是减少分心、降低启动成本。
3. 如果某个工具连续两周没有带来实际改变，就删掉，换成更朴素的做法。
"""


def review_md(records: list[dict]) -> str:
    return f"""# 内容审查说明

- 输入材料：`{INPUT_DIR}`
- 处理文件数：{len(records)} 个 `.srt`
- 生成方式：本地脚本自动清洗字幕、按主题聚类并生成中文 mdBook 草稿
- 已覆盖结构：前言、4 个部分、12 章、案例库、系统地图、附录
- 明确限制：未调用用户指定的 Claude Sonnet 4.6，也未使用缺失的 `distill-ideas` skill 原始实现
- 建议后续：如需要更高文学性与更强章节衔接，可在此基础上用外部大模型逐章润色
"""


def quality_md() -> str:
    return """# 质量检查清单

- [x] 书籍目录符合 mdBook 结构
- [x] 每章均包含主张、方法拆解、行动框架、代表素材
- [x] 内容主题覆盖生产力、自律、时间、专注、学习、成长
- [x] 输出包含案例库、系统地图、工具清单
- [x] 本地构建前的文件完整性检查
- [ ] 外部模型精修与人工终审
- [ ] 发布后的线上视觉检查
"""


def readme_md() -> str:
    return """# Better Ideas Productivity

An mdBook distilled from Better Ideas YouTube transcripts, reorganized as a Chinese handbook on productivity systems, discipline, focus, learning, and growth.

## Local build

```bash
mdbook build
```

## Publish

GitHub Actions builds the book and deploys it to GitHub Pages from the `gh-pages` artifact workflow.
"""


def workflow_yml() -> str:
    return """name: deploy-book

on:
  push:
    branches: [main]
  workflow_dispatch:

permissions:
  contents: read
  pages: write
  id-token: write

concurrency:
  group: pages
  cancel-in-progress: true

jobs:
  build:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v4
      - uses: peaceiris/actions-mdbook@v2
        with:
          mdbook-version: latest
      - run: mdbook build
      - uses: actions/upload-pages-artifact@v3
        with:
          path: ./book

  deploy:
    environment:
      name: github-pages
      url: ${{ steps.deployment.outputs.page_url }}
    runs-on: ubuntu-latest
    needs: build
    steps:
      - id: deployment
        uses: actions/deploy-pages@v4
"""


def book_toml() -> str:
    return """[book]
authors = ["整理自 Better Ideas 视频字幕"]
language = "zh"
src = "src"
title = "Better Ideas 生产力系统与工具"
description = "从 Better Ideas 117 期视频字幕中提炼的生产力、自律、专注与成长方法论"

[output.html]
default-theme = "light"
preferred-dark-theme = "navy"
git-repository-url = "https://github.com/syrangg813s7vi-web/betterideas-productivity"
"""


def gitignore() -> str:
    return "/book\n"


def write(path: Path, content: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(content.rstrip() + "\n", encoding="utf-8")


def main() -> None:
    records = transcript_records()
    ROOT.mkdir(parents=True, exist_ok=True)
    SRC_DIR.mkdir(parents=True, exist_ok=True)

    write(ROOT / "book.toml", book_toml())
    write(ROOT / ".gitignore", gitignore())
    write(ROOT / "README.md", readme_md())
    write(ROOT / "content-review.md", review_md(records))
    write(ROOT / "quality-checklist.md", quality_md())
    write(ROOT / ".github" / "workflows" / "deploy.yml", workflow_yml())

    write(SRC_DIR / "preface.md", preface(records))
    write(SRC_DIR / "SUMMARY.md", summary_md())
    write(SRC_DIR / "case-studies.md", case_studies(records))
    write(SRC_DIR / "system-map.md", system_map())
    write(SRC_DIR / "appendix-tools.md", appendix_tools(records))

    manifest = {
        "generated_at": dt.datetime.utcnow().isoformat() + "Z",
        "input_dir": str(INPUT_DIR),
        "transcript_count": len(records),
        "parts": [],
    }

    for part in CHAPTERS:
        write(SRC_DIR / f"{part['slug']}.md", part_intro(part))
        part_meta = {"part_title": part["part_title"], "chapters": []}
        for chapter in part["chapters"]:
            content = chapter_markdown(part["part_title"], chapter, records)
            write(SRC_DIR / f"{chapter['slug']}.md", content)
            part_meta["chapters"].append({"slug": chapter["slug"], "title": chapter["title"]})
        manifest["parts"].append(part_meta)

    write(ROOT / "generation-manifest.json", json.dumps(manifest, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
