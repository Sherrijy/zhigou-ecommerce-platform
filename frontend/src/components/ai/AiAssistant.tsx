import { Bot, MessageSquarePlus, PanelRightClose, Send, Trash2 } from "lucide-react";
import { FormEvent, useEffect, useRef, useState } from "react";
import { useLocation, useNavigate } from "react-router-dom";
import { createConversation, deleteConversation, getConversationMessages, listConversations, streamChat } from "../../api/ai";
import { useAuth } from "../../auth/AuthContext";
import { ChatMessage, Conversation } from "../../types";
import { dateTime } from "../../utils/format";
import { EmptyState, ErrorBanner, LoadingBlock, StatusBadge, useConfirm, useToast } from "../Feedback";

const quickPrompts = ["我的订单到哪了？", "退款一般多久到账？", "帮我查一下物流", "怎么申请售后？"];

const routeText: Record<string, string> = {
  order: "订单咨询",
  logistics: "物流查询",
  after_sale: "售后服务",
  faq: "购物问答",
  clarify: "补充说明",
};

function aiErrorMessage(error: unknown, fallback: string) {
  if (error instanceof TypeError && error.message.toLowerCase().includes("fetch")) {
    return "AI 服务连接失败，请确认 ai-service 已启动，并且 nginx 已代理 /api/ai。";
  }
  return error instanceof Error ? error.message : fallback;
}

export default function AiAssistant() {
  const auth = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const { showToast } = useToast();
  const { confirm } = useConfirm();
  const [open, setOpen] = useState(false);
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [activeId, setActiveId] = useState<string | undefined>();
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [input, setInput] = useState("");
  const [stage, setStage] = useState("");
  const [route, setRoute] = useState("");
  const [loadingList, setLoadingList] = useState(false);
  const [loadingMessages, setLoadingMessages] = useState(false);
  const [streaming, setStreaming] = useState(false);
  const [error, setError] = useState("");
  const scrollRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    if (open) loadConversations();
  }, [open]);

  useEffect(() => {
    scrollRef.current?.scrollTo({ top: scrollRef.current.scrollHeight, behavior: "smooth" });
  }, [messages, stage]);

  async function loadConversations(nextActiveId?: string) {
    setLoadingList(true);
    try {
      const list = await listConversations();
      const sorted = [...list].sort((a, b) => new Date(b.updated_at).getTime() - new Date(a.updated_at).getTime());
      setConversations(sorted);
      const next = nextActiveId || activeId || sorted[0]?.conversation_id;
      if (next) {
        setActiveId(next);
        await loadMessages(next);
      }
    } catch (err) {
      setError(aiErrorMessage(err, "客服记录加载失败"));
    } finally {
      setLoadingList(false);
    }
  }

  async function loadMessages(id: string) {
    setLoadingMessages(true);
    setError("");
    try {
      setMessages(await getConversationMessages(id));
      setActiveId(id);
      setRoute("");
    } catch (err) {
      setError(aiErrorMessage(err, "聊天内容加载失败"));
    } finally {
      setLoadingMessages(false);
    }
  }

  async function newConversation() {
    try {
      const conversation = await createConversation();
      setActiveId(conversation.conversation_id);
      setMessages([]);
      setConversations((current) => [conversation, ...current]);
    } catch (err) {
      showToast(aiErrorMessage(err, "开启新咨询失败"), "error");
    }
  }

  async function removeConversation(id: string) {
    const ok = await confirm({
      title: "删除咨询记录",
      message: "确认删除这段智能客服记录吗？",
      confirmText: "删除",
      danger: true,
    });
    if (!ok) return;
    try {
      await deleteConversation(id);
      setConversations((current) => current.filter((item) => item.conversation_id !== id));
      if (activeId === id) {
        setActiveId(undefined);
        setMessages([]);
      }
      showToast("咨询记录已删除", "success");
    } catch (err) {
      showToast(aiErrorMessage(err, "删除咨询记录失败"), "error");
    }
  }

  async function send(messageText = input.trim()) {
    if (!messageText || streaming) return;
    setInput("");
    setError("");
    setStage("正在为你联系智能客服...");
    setStreaming(true);
    setRoute("");

    const assistantId = `assistant-${Date.now()}`;
    setMessages((current) => [
      ...current,
      { id: `user-${Date.now()}`, role: "user", content: messageText },
      { id: assistantId, role: "assistant", content: "" },
    ]);

    try {
      await streamChat({
        conversation_id: activeId,
        message: messageText,
        onStage(data) {
          setStage(data.detail || data.stage || "智能客服正在帮你查询");
        },
        onToken(text) {
          setMessages((current) =>
            current.map((message) => (message.id === assistantId ? { ...message, content: `${message.content}${text}` } : message)),
          );
        },
        onDone(data) {
          setActiveId(data.conversation_id);
          setRoute(data.route || "");
          setStage("");
          loadConversations(data.conversation_id);
        },
        onError(message) {
          setError(message);
          setStage("");
        },
      });
    } catch (err) {
      setError(aiErrorMessage(err, "智能客服暂时不可用，请稍后重试"));
    } finally {
      setStreaming(false);
      setStage("");
    }
  }

  function submit(event: FormEvent) {
    event.preventDefault();
    send();
  }

  function openAssistant() {
    if (!auth.ready) return;
    if (!auth.user) {
      navigate("/login", { state: { from: location.pathname } });
      return;
    }
    setOpen(true);
  }

  return (
    <>
      <button className="ai-fab" onClick={openAssistant} title="问问智能客服">
        <Bot size={22} />
        <span>问问智能客服</span>
      </button>
      {open && (
        <div className="ai-overlay" role="dialog" aria-modal="true">
          <button className="ai-backdrop" aria-label="关闭客服" onClick={() => setOpen(false)} />
          <div className="ai-drawer">
            <aside className="ai-sidebar">
              <div className="ai-sidebar-head">
                <div>
                  <strong>我的咨询</strong>
                  <small>订单 · 物流 · 售后</small>
                </div>
                <button className="icon-button brand" onClick={newConversation} title="开启新咨询">
                  <MessageSquarePlus size={18} />
                </button>
              </div>
              {loadingList ? (
                <LoadingBlock label="正在加载咨询记录" />
              ) : conversations.length === 0 ? (
                <EmptyState title="暂无咨询记录" description="问出第一个问题后，记录会保存在这里。" />
              ) : (
                <div className="conversation-list">
                  {conversations.map((conversation) => (
                    <button
                      className={`conversation-item ${activeId === conversation.conversation_id ? "active" : ""}`}
                      key={conversation.conversation_id}
                      onClick={() => loadMessages(conversation.conversation_id)}
                    >
                      <span>{conversation.title || "新的购物咨询"}</span>
                      <small>{dateTime(conversation.updated_at)}</small>
                    </button>
                  ))}
                </div>
              )}
            </aside>
            <section className="ai-panel">
              <header className="ai-header">
                <div>
                  <strong>有问题？让 AI 帮你查</strong>
                  <small>订单到哪了，一句话就知道</small>
                </div>
                <div className="ai-header-actions">
                  {route && <StatusBadge tone="brand">{routeText[route] || "购物咨询"}</StatusBadge>}
                  {activeId && (
                    <button className="icon-button ghost danger-text" onClick={() => removeConversation(activeId)} title="删除当前咨询">
                      <Trash2 size={17} />
                    </button>
                  )}
                  <button className="icon-button ghost" onClick={() => setOpen(false)} title="关闭客服">
                    <PanelRightClose size={18} />
                  </button>
                </div>
              </header>
              {error && <ErrorBanner message={error} />}
              <div className="chat-body" ref={scrollRef}>
                {loadingMessages ? (
                  <LoadingBlock label="正在加载聊天内容" />
                ) : messages.length === 0 ? (
                  <div className="chat-empty">
                    <Bot size={34} />
                    <h3>问问智能客服</h3>
                    <p>可以问订单、物流、退款，也可以咨询商品与售后。</p>
                    <div className="quick-prompts">
                      {quickPrompts.map((prompt) => (
                        <button key={prompt} onClick={() => send(prompt)}>
                          {prompt}
                        </button>
                      ))}
                    </div>
                  </div>
                ) : (
                  messages.map((message, index) => (
                    <div className={`chat-message ${message.role}`} key={message.id || `${message.role}-${index}`}>
                      <div className="bubble">{message.content || (message.role === "assistant" && streaming ? "..." : "")}</div>
                    </div>
                  ))
                )}
                {stage && (
                  <div className="stage-line">
                    <span className="typing-dot" />
                    {stage}
                  </div>
                )}
              </div>
              <form className="chat-input" onSubmit={submit}>
                <input value={input} onChange={(event) => setInput(event.target.value)} placeholder="输入你的问题，例如：我的订单到哪了？" disabled={streaming} />
                <button className="button primary compact" disabled={streaming || !input.trim()}>
                  <Send size={16} />
                  发送
                </button>
              </form>
            </section>
          </div>
        </div>
      )}
    </>
  );
}
