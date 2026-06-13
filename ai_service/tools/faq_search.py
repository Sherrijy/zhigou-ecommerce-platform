from typing import List, Dict

from .base import Tool, ToolParameter


def search_faq(query: str, top_k: int = 3) -> str:
    from infrastructure.rag import vector_store

    try:
        results = vector_store.search(query, top_k=top_k)
    except Exception as e:
        return f"FAQ 检索暂时不可用: {e}"

    if not results:
        return "未找到相关的 FAQ 答案。"

    output = f"找到 {len(results)} 条相关结果：\n"
    for i, result in enumerate(results, 1):
        output += f"\n{i}. 问题: {result['question']}\n"
        output += f"   答案: {result['answer']}\n"
        output += f"   相关度: {1 - result['distance']:.2%}\n"
    return output


search_faq_tool = Tool(
    name="search_faq",
    description="检索 FAQ 知识库，查找与用户问题相关的常见问题和答案",
    func=search_faq,
    parameters=[
        ToolParameter(name="query", type="string", description="用户的查询问题", required=True),
        ToolParameter(name="top_k", type="integer", description="返回条数", required=False, default=3),
    ],
)
