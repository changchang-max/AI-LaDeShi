import jieba
import jieba.analyse
from collections import defaultdict
import re


# 停用词
STOPWORDS = set(list("的了和是在有我他她它们这那个一也都不就与及以为对于") + 
                list("，。！？、；：""''（）【】《》…—\n\t "))


def extract_keywords(text: str, topk: int = 10) -> list[str]:
    """用 TF-IDF 提取关键词"""
    words = jieba.analyse.extract_tags(text, topK=topk, withWeight=False)
    return [w for w in words if len(w) > 1]


def build_graph(paragraphs: list[dict]) -> dict:
    """
    基于段落构建知识图谱
    返回 {nodes: [...], edges: [...], keyword_map: {keyword: [paragraphs]}}
    """
    full_text = " ".join(p["text"] for p in paragraphs)
    
    # 全局关键词（作为节点）
    global_keywords = jieba.analyse.extract_tags(full_text, topK=40, withWeight=True)
    keyword_set = {w for w, _ in global_keywords if len(w) > 1}

    # 每个关键词对应的原文段落
    keyword_map = defaultdict(list)
    for para in paragraphs:
        words_in_para = set(jieba.analyse.extract_tags(para["text"], topK=15))
        for kw in keyword_set:
            if kw in words_in_para or kw in para["text"]:
                keyword_map[kw].append(para)

    # 只保留有原文对应的关键词
    valid_keywords = [kw for kw in keyword_set if keyword_map[kw]]

    # 构建节点
    nodes = []
    for i, (kw, weight) in enumerate(global_keywords):
        if kw in valid_keywords:
            nodes.append({
                "id": kw,
                "label": kw,
                "value": round(weight * 100, 2),  # 节点大小
                "title": f"点击查看「{kw}」相关原文"
            })

    # 构建边：同一段落中共现的关键词之间连边
    edge_weights = defaultdict(int)
    for para in paragraphs:
        para_kws = [kw for kw in valid_keywords if kw in para["text"]]
        for i in range(len(para_kws)):
            for j in range(i + 1, len(para_kws)):
                pair = tuple(sorted([para_kws[i], para_kws[j]]))
                edge_weights[pair] += 1

    edges = []
    seen = set()
    for (src, tgt), weight in edge_weights.items():
        if weight >= 1 and (src, tgt) not in seen:
            edges.append({
                "from": src,
                "to": tgt,
                "value": weight,
                "title": f"共现{weight}次"
            })
            seen.add((src, tgt))

    # keyword_map 转为可序列化格式
    serializable_map = {
        kw: [{"text": p["text"], "source": p["source"], "location": p["location"]}
             for p in paras]
        for kw, paras in keyword_map.items()
        if kw in valid_keywords
    }

    return {
        "nodes": nodes,
        "edges": edges,
        "keyword_map": serializable_map
    }
