from typing import Any, Callable, Dict, List, Optional, TypedDict

from langgraph.graph import END, StateGraph

from llm import chat_service
from tools import search_faq
from tools.after_sale_tools import query_after_sales
from tools.logistics_tools import query_logistics
from tools.order_tools import extract_order_id, query_orders
from utils.conversation import ConversationManager

from .prompts import (
    CLARIFY_PROMPT,
    FAQ_FALLBACK_PROMPT,
    MASTER_ROUTE_PROMPT,
    SUMMARIZE_PROMPT,
)


class AgentState(TypedDict, total=False):
    user_id: int
    user_input: str
    conversation_id: str
    context_text: str
    route: str
    sub_result: str
    final_answer: str
    stages: List[Dict[str, str]]
    error: Optional[str]


def _format_context(messages: List[Dict]) -> str:
    if not messages:
        return "（暂无对话历史）"
    lines = []
    for msg in messages:
        role = msg.get("role", "")
        content = msg.get("content", "")
        if role == "user":
            lines.append(f"用户: {content}")
        elif role == "assistant":
            lines.append(f"助手: {content}")
    return "\n".join(lines)


def _append_stage(state: AgentState, stage: str, detail: str = "") -> List[Dict]:
    stages = list(state.get("stages") or [])
    stages.append({"stage": stage, "detail": detail})
    return stages


def _normalize_route(text: str) -> str:
    t = (text or "").strip().lower()
    for key in ("order", "logistics", "after_sale", "clarify", "faq"):
        if key in t:
            return key
    if "售后" in text or "退货" in text or "退款" in text:
        return "after_sale"
    if "物流" in text or "快递" in text:
        return "logistics"
    if "订单" in text:
        return "order"
    return "faq"


class MultiAgentGraph:
    def __init__(self, conversation_manager: ConversationManager):
        self.conversation_manager = conversation_manager
        self.graph = self._build_graph()

    def _build_graph(self):
        g = StateGraph(AgentState)
        g.add_node("master_route", self._master_route)
        g.add_node("order_agent", self._order_agent)
        g.add_node("logistics_agent", self._logistics_agent)
        g.add_node("after_sale_agent", self._after_sale_agent)
        g.add_node("clarify", self._clarify_node)
        g.add_node("faq_node", self._faq_node)
        g.add_node("summarize", self._summarize)

        g.set_entry_point("master_route")
        g.add_conditional_edges(
            "master_route",
            self._route_decision,
            {
                "order": "order_agent",
                "logistics": "logistics_agent",
                "after_sale": "after_sale_agent",
                "clarify": "clarify",
                "faq": "faq_node",
            },
        )
        g.add_edge("order_agent", "summarize")
        g.add_edge("logistics_agent", "summarize")
        g.add_edge("after_sale_agent", "summarize")
        g.add_edge("summarize", END)
        g.add_edge("clarify", END)
        g.add_edge("faq_node", END)
        return g.compile()

    def _route_decision(self, state: AgentState) -> str:
        return state.get("route", "faq")

    def _master_route(self, state: AgentState) -> AgentState:
        stages = _append_stage(state, "routing", "Master 正在识别意图...")
        prompt = MASTER_ROUTE_PROMPT.format(
            context=state.get("context_text", ""),
            user_input=state["user_input"],
        )
        try:
            raw = chat_service.chat([{"role": "user", "content": prompt}])
            route = _normalize_route(raw)
        except Exception:
            route = _normalize_route(state["user_input"])
        return {**state, "route": route, "stages": stages}

    def _order_agent(self, state: AgentState) -> AgentState:
        stages = _append_stage(state, "executing", "OrderAgent 正在查询订单...")
        user_id = state["user_id"]
        oid = extract_order_id(state["user_input"])
        if oid:
            from tools.order_tools import query_order_detail

            result = query_order_detail(oid)
        else:
            result = query_orders(user_id)
        return {**state, "sub_result": result, "stages": stages}

    def _logistics_agent(self, state: AgentState) -> AgentState:
        stages = _append_stage(state, "executing", "LogisticsAgent 正在查询物流...")
        result = query_logistics(
            user_id=state["user_id"],
            order_id=extract_order_id(state["user_input"]),
            user_message=state["user_input"],
        )
        return {**state, "sub_result": result, "stages": stages}

    def _after_sale_agent(self, state: AgentState) -> AgentState:
        stages = _append_stage(state, "executing", "AfterSaleAgent 正在查询售后...")
        result = query_after_sales(state["user_id"])
        faq_extra = search_faq(state["user_input"], top_k=2)
        combined = f"【售后数据】\n{result}\n\n【FAQ 参考】\n{faq_extra}"
        return {**state, "sub_result": combined, "stages": stages}

    def _clarify_node(self, state: AgentState) -> AgentState:
        stages = _append_stage(state, "routing", "需要用户澄清意图")
        return {**state, "final_answer": CLARIFY_PROMPT, "stages": stages}

    def _faq_node(self, state: AgentState, on_token: Optional[Callable[[str], None]] = None) -> AgentState:
        stages = _append_stage(state, "executing", "FAQ 知识库检索中...")
        faq_result = search_faq(state["user_input"], top_k=3)
        prompt = FAQ_FALLBACK_PROMPT.format(
            faq_result=faq_result,
            user_input=state["user_input"],
        )
        try:
            answer = self._generate_answer(prompt, on_token=on_token)
        except Exception:
            if "未找到" in faq_result:
                answer = "抱歉，我无法回答这个问题。如需帮助请联系人工客服。"
            else:
                answer = faq_result
        stages = _append_stage({**state, "stages": stages}, "summarizing", "生成回复")
        return {**state, "final_answer": answer, "stages": stages}

    def _summarize(self, state: AgentState, on_token: Optional[Callable[[str], None]] = None) -> AgentState:
        stages = _append_stage(state, "summarizing", "Master 正在汇总回复...")
        sub = state.get("sub_result", "")
        if sub.startswith("ERROR:"):
            faq_result = search_faq(state["user_input"], top_k=2)
            sub = f"{sub}\n\n降级 FAQ:\n{faq_result}"

        prompt = SUMMARIZE_PROMPT.format(
            user_input=state["user_input"],
            sub_result=sub,
        )
        try:
            answer = self._generate_answer(prompt, on_token=on_token)
        except Exception as e:
            answer = "暂时无法生成回复，请稍后重试。"
            return {**state, "final_answer": answer, "stages": stages, "error": str(e)}
        return {**state, "final_answer": answer, "stages": stages}

    def run(self, user_input: str, conversation_id: str, user_id: int) -> Dict[str, Any]:
        self.conversation_manager.add_message(conversation_id, "user", user_input)
        ctx = self.conversation_manager.get_context(conversation_id)
        initial: AgentState = {
            "user_id": user_id,
            "user_input": user_input,
            "conversation_id": conversation_id,
            "context_text": _format_context(ctx),
            "stages": [],
        }
        final = self.graph.invoke(initial)
        answer = final.get("final_answer", "抱歉，我暂时无法回答您的问题。")
        self.conversation_manager.add_message(conversation_id, "assistant", answer)
        return {
            "content": answer,
            "conversation_id": conversation_id,
            "route": final.get("route"),
            "stages": final.get("stages", []),
        }

    def _generate_answer(self, prompt: str, on_token: Optional[Callable[[str], None]] = None) -> str:
        messages = [{"role": "user", "content": prompt}]
        if on_token:
            parts = []
            for chunk in chat_service.chat_stream(messages):
                parts.append(chunk)
                on_token(chunk)
            return "".join(parts)
        return chat_service.chat(messages)

    def run_with_stream(
        self,
        user_input: str,
        conversation_id: str,
        user_id: int,
        on_stage: Optional[Callable[[Dict], None]] = None,
        on_token: Optional[Callable[[str], None]] = None,
    ) -> Dict[str, Any]:
        """执行图并在各阶段回调；最终答案流式生成。"""
        self.conversation_manager.add_message(conversation_id, "user", user_input)
        ctx = self.conversation_manager.get_context(conversation_id)
        state: AgentState = {
            "user_id": user_id,
            "user_input": user_input,
            "conversation_id": conversation_id,
            "context_text": _format_context(ctx),
            "stages": [],
        }

        # 路由
        state = self._master_route(state)
        if on_stage:
            for s in state.get("stages", []):
                on_stage(s)

        route = state.get("route", "faq")
        if route == "clarify":
            state = self._clarify_node(state)
            answer = state["final_answer"]
            if on_token:
                on_token(answer)
            self.conversation_manager.add_message(conversation_id, "assistant", answer)
            return {"content": answer, "conversation_id": conversation_id, "route": route, "stages": state.get("stages", [])}

        if route == "faq":
            state = self._faq_node(state, on_token=on_token)
            if on_stage:
                for s in state.get("stages", []):
                    on_stage(s)
            answer = state["final_answer"]
            self.conversation_manager.add_message(conversation_id, "assistant", answer)
            return {"content": answer, "conversation_id": conversation_id, "route": route, "stages": state.get("stages", [])}

        if route == "order":
            state = self._order_agent(state)
        elif route == "logistics":
            state = self._logistics_agent(state)
        elif route == "after_sale":
            state = self._after_sale_agent(state)
        else:
            state = self._faq_node(state, on_token=on_token)
            answer = state["final_answer"]
            self.conversation_manager.add_message(conversation_id, "assistant", answer)
            return {"content": answer, "conversation_id": conversation_id, "route": route, "stages": state.get("stages", [])}

        if on_stage:
            for s in state.get("stages", []):
                on_stage(s)

        state = self._summarize(state, on_token=on_token)
        if on_stage:
            for s in state.get("stages", []):
                on_stage(s)

        answer = state.get("final_answer", "")
        self.conversation_manager.add_message(conversation_id, "assistant", answer)
        return {
            "content": answer,
            "conversation_id": conversation_id,
            "route": route,
            "stages": state.get("stages", []),
            "sub_result": state.get("sub_result"),
        }
