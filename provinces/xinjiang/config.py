"""新疆维吾尔自治区插件静态配置（Phase 21）。"""

from __future__ import annotations

from provinces.base import SubjectMode

PROVINCE_NAME = "新疆"
PROVINCE_SLUG = "xinjiang"
SOURCE_SITE_BASE_URL = "https://www.xjzk.gov.cn"
SUPPORTED_YEARS = [2023, 2024, 2025]
SUBJECT_MODE = SubjectMode.LEGACY
DEFAULT_SUBJECT_TYPE = ""
STATUS = "completed"
SUPPORTED_DATA_TYPES = ["school", "control"]
DISCOVERY_STRATEGY = "html_list"

INDEX_URLS = [
    "https://www.xjzk.gov.cn/gkgz/ptgk/tzgg/",
]

DISCOVERY_KEYWORDS: dict[str, list[str]] = {
    "school": [
        # 新疆公告常见标题模式
        "普通类本科一批次投档情况",
        "普通类本科二批次投档情况",
        "本科一批次投档情况",
        "本科二批次投档情况",
        "本科提前批次投档情况",
        "高职",
        "专科",
        "投档情况",
        "投档",
        "录取",
        "文科",
        "理科",
        # 专项 / 特殊类型
        "国家及地方专项",
        "南疆单列",
        "对口援疆",
        "新疆高中班",
    ],
    "control": [
        "最低投档控制分数线",
        "各批次最低投档控制分数线",
        "录取最低控制分数线",
        "批次线",
        "分数线",
        "控制分数线",
    ],
}

# 已验证的 2025 投档公告（数据为页面内图片，无 Excel/PDF 附件）
SEED_ANNOUNCEMENTS: dict[int, list[dict[str, str]]] = {
    2025: [
        {
            "title": "新疆维吾尔自治区2025年普通高校招生本科提前批次投档情况",
            "page_url": "https://www.xjzk.gov.cn/c/2025-07-10/494549.shtml",
        },
        {
            "title": "新疆维吾尔自治区2025年普通高校招生普通类国家及地方专项、南疆单列、对口援疆计划本科一批次投档情况",
            "page_url": "https://www.xjzk.gov.cn/c/2025-07-16/494597.shtml",
        },
        {
            "title": "新疆维吾尔自治区2025年普通高校招生普通类本科一批次投档情况",
            "page_url": "https://www.xjzk.gov.cn/c/2025-07-25/494639.shtml",
        },
        {
            "title": "新疆维吾尔自治区2025年普通高校招收有关省市新疆高中班毕业生本科一批次投档情况",
            "page_url": "https://www.xjzk.gov.cn/c/2025-07-25/494642.shtml",
        },
    ],
    2024: [
        {
            "title": "新疆维吾尔自治区2024年普通高校招生普通类本科一批次投档情况",
            "page_url": "",
        },
    ],
    2023: [
        {
            "title": "新疆维吾尔自治区2023年普通高校招生普通类本科一批次投档情况",
            "page_url": "",
        },
    ],
}
