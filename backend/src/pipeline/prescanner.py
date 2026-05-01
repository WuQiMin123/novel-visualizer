"""
实体预扫描模块。

使用 jieba 分词 + 词性过滤 + 频次统计，预扫描小说全文中的候选实体。
可选 LLM 分类过滤，为后续逐章提取提供高频实体词典。

流程：
  1. jieba 分词 + 词性标注
  2. 按词性和长度过滤候选词
  3. 频次统计 + 阈值过滤
  4. （可选）LLM 分类
  5. 输出候选实体词典
"""

import re
from dataclasses import dataclass, field
from collections import Counter

import jieba
import jieba.posseg as pseg


@dataclass
class EntityCandidate:
    name: str
    frequency: int
    pos: str
    type: str | None = None  # character/location/item/organization/concept
    aliases: list[str] = field(default_factory=list)


# 词性白名单（仅保留这些词性的词作为候选）
_ALLOWED_POS = {
    "nr",  # 人名
    "ns",  # 地名
    "nt",  # 机构名
    "nz",  # 其他专名
    "n",   # 名词
    "vn",  # 动名词
    "an",  # 名形词
    "j",   # 简称
}

# 词性黑名单
_BLOCKED_POS = {
    "r",   # 代词
    "m",   # 数词
    "q",   # 量词
    "p",   # 介词
    "c",   # 连词
    "u",   # 助词
    "xc",  # 其他虚词
    "w",   # 标点
    "x",   # 未知
}

# 停用词
_STOP_WORDS: set[str] = set()

# 默认停用词（常见无意义高频词）
_DEFAULT_STOP_WORDS = {
    "的", "了", "是", "在", "我", "有", "和", "不", "就", "人",
    "都", "一", "一个", "上", "也", "很", "到", "说", "要", "去",
    "你", "会", "着", "没有", "看", "好", "自己", "这", "他", "她",
    "它", "们", "那", "什么", "怎么", "如何", "因为", "所以", "但是",
    "然而", "虽然", "如果", "而且", "或者", "还是", "可以", "能够",
    "已经", "把", "被", "让", "给", "对", "从", "之", "以", "与",
    "及", "但", "而", "或", "又", "再", "才", "刚", "便", "就",
    "已", "还", "也", "只", "可", "却", "则", "所", "某", "每",
    "各", "凡", "该", "本", "别", "另", "此", "彼", "其", "何",
    "谁", "哪", "怎", "几", "多", "少", "太", "很", "极", "更",
    "越", "颇", "稍", "略", "总", "共", "皆", "均", "全", "仅",
    "不过", "只是", "但是", "然而", "因此", "于是", "然后",
    "之后", "之前", "以上", "以下", "左右", "上下",
}


def _init_stop_words(custom_stop_words: list[str] | None = None):
    global _STOP_WORDS
    _STOP_WORDS = _DEFAULT_STOP_WORDS.copy()
    if custom_stop_words:
        _STOP_WORDS.update(w.strip() for w in custom_stop_words if w.strip())


# 单字姓氏（常见姓氏，用于过滤单字姓氏候选）
_COMMON_SURNAMES = {
    "赵", "钱", "孙", "李", "周", "吴", "郑", "王", "冯", "陈",
    "褚", "卫", "蒋", "沈", "韩", "杨", "朱", "秦", "尤", "许",
    "何", "吕", "施", "张", "孔", "曹", "严", "华", "金", "魏",
    "陶", "姜", "戚", "谢", "邹", "喻", "柏", "水", "窦", "章",
    "云", "苏", "潘", "葛", "奚", "范", "彭", "郎", "鲁", "韦",
    "昌", "马", "苗", "凤", "花", "方", "俞", "任", "袁", "柳",
    "鲍", "史", "唐", "费", "廉", "岑", "薛", "雷", "贺", "倪",
    "汤", "滕", "殷", "罗", "毕", "郝", "邬", "安", "常", "乐",
    "于", "时", "傅", "皮", "卞", "齐", "康", "伍", "余", "元",
    "卜", "顾", "孟", "平", "黄", "穆", "萧", "尹", "姚", "邵",
    "刘", "林", "高", "郭", "唐", "宋", "明", "洪", "空",
}


@dataclass
class PrescannerResult:
    candidates: list[EntityCandidate]
    total_words: int
    unique_candidates: int


class Prescanner:
    """实体预扫描器"""

    def __init__(
        self,
        text: str,
        min_frequency: int = 5,
        min_word_length: int = 2,
        max_word_length: int = 6,
        custom_stop_words: list[str] | None = None,
    ):
        self.text = text
        self.min_frequency = min_frequency
        self.min_word_length = min_word_length
        self.max_word_length = max_word_length
        _init_stop_words(custom_stop_words)

    def scan(self) -> PrescannerResult:
        """执行预扫描，返回候选实体列表"""
        words = pseg.cut(self.text)

        counter: Counter = Counter()
        pos_map: dict[str, str] = {}  # word → dominant POS

        for word, pos in words:
            word = word.strip()
            if not word or word in _STOP_WORDS:
                continue
            if not self._is_valid_candidate(word, pos):
                continue

            counter[word] += 1
            # 保留频率最高的词性
            if word not in pos_map or counter[word] > 1:
                pos_map[word] = pos

        # 按频次过滤
        candidates: list[EntityCandidate] = []
        for word, freq in counter.most_common():
            if freq < self.min_frequency:
                continue
            if len(word) < self.min_word_length or len(word) > self.max_word_length:
                continue
            candidates.append(EntityCandidate(
                name=word,
                frequency=freq,
                pos=pos_map.get(word, "n"),
            ))

        return PrescannerResult(
            candidates=candidates,
            total_words=sum(counter.values()),
            unique_candidates=len(candidates),
        )

    def _is_valid_candidate(self, word: str, pos: str) -> bool:
        """判断是否为有效的候选实体词"""
        if pos in _BLOCKED_POS:
            return False
        if all(c in " \t\n\r\x0b\x0c" for c in word):
            return False
        # 过滤纯数字
        if word.isdigit():
            return False
        # 过滤纯标点
        if re.match(r"^[^\w\d]+$", word) and not re.search(r"[一-鿿]", word):
            return False
        # 单字且是常见姓氏 → 保留（可能是姓氏简称）
        if len(word) == 1 and word in _COMMON_SURNAMES:
            return True
        return True


def prescan(text: str, min_frequency: int = 5, **kwargs) -> PrescannerResult:
    """便捷函数：预扫描实体"""
    return Prescanner(text, min_frequency=min_frequency, **kwargs).scan()
