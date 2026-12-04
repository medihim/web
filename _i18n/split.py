#!/usr/bin/env python3
"""Split _i18n/work/<page>.json ({key: [en, ja, zh-tw]}) into strings/<lang>/<page>.json.
Simplified Chinese is converted from Traditional (OpenCC tw2sp: Taiwan phrases to mainland
phrases) and then MAINLAND terms are applied. Hand-edit strings/zh-cn afterwards if needed.
Usage: python3 _i18n/split.py page [page ...]
"""
import json, sys
from pathlib import Path
from opencc import OpenCC

ROOT = Path(__file__).resolve().parent.parent
CC = OpenCC("t2s")  # characters only; vocabulary handled by MAINLAND below
MAINLAND = [("患者招揽", "患者引流"), ("专案实绩", "项目案例"), ("专案", "项目"),
            ("Medihim股份有限公司", "Medihim株式会社"), ("沿革", "发展历程"), ("产业洞察", "行业洞察"),
            ("业务范畴", "业务范围"), ("洽询", "咨询"), ("联络", "联系"), ("营运", "运营"),
            ("品质", "质量"), ("串连", "连接"), ("串联", "连接"), ("永续", "可持续"), ("夥伴", "伙伴"),
            ("资讯", "信息"), ("讯息", "信息"), ("软体", "软件"), ("影片", "视频"), ("网路", "网络"),
            ("数位", "数字"), ("行销", "营销"), ("透过", "通过"), ("程式", "程序"), ("介面", "界面"),
            ("数据库", "数据库"), ("预算编列", "预算编制"), ("执行长", "首席执行官"), ("名单", "线索"), ("着陆页", "落地页"), ("仪表板", "仪表盘"), ("创新抵用券", "创新券"), ("抵用券", "券"),
            ("个人资料", "个人信息"), ("身分", "身份"), ("回诊", "复诊"), ("获利", "盈利"), ("订金", "定金"),
            ("通路", "渠道"), ("部落格", "博客"), ("时程", "日程"), ("支援", "支持"), ("计画", "计划"),
            ("登录", "登记"), ("连结", "连接"), ("累积", "积累"), ("工作天", "工作日")]

def to_cn(text):
    t = CC.convert(text)
    for a, b in MAINLAND:
        t = t.replace(a, b)
    return t

for page in sys.argv[1:]:
    work = json.loads((ROOT / "_i18n/work" / f"{page}.json").read_text(encoding="utf-8"))
    ko = json.loads((ROOT / "_i18n/strings/ko" / f"{page}.json").read_text(encoding="utf-8"))
    missing = set(ko) - set(work)
    extra = set(work) - set(ko)
    if missing or extra:
        sys.exit(f"{page}: missing {sorted(missing)} extra {sorted(extra)}")
    out = {"en": {}, "ja": {}, "zh-tw": {}, "zh-cn": {}}
    for k in ko:
        en, ja, tw = work[k]
        out["en"][k], out["ja"][k], out["zh-tw"][k] = en, ja, tw
        out["zh-cn"][k] = to_cn(tw)
    for lang, d in out.items():
        (ROOT / "_i18n/strings" / lang / f"{page}.json").write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    print("split", page, len(ko))
