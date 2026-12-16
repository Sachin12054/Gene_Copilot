"use client";

import { useState, useEffect, useRef } from "react";
import {
  MessageSquare,
  Send,
  X,
  Trash2,
  Sparkles,
  Bot,
  User,
  RefreshCw,
  AlertTriangle,
  ExternalLink,
  ShieldAlert,
  Cpu,
} from "lucide-react";
import { api } from "@/lib/api";
import { LlmStatusResponse } from "@/types";

interface AnalysisChatDrawerProps {
  runId: string;
  variantId?: string | null;
  isOpen: boolean;
  onClose: () => void;
}

export default function AnalysisChatDrawer({
  runId,
  variantId,
  isOpen,
  onClose,
}: AnalysisChatDrawerProps) {
  const [messages, setMessages] = useState<Array<{ role: string; content: string }>>([]);
  const [inputMessage, setInputMessage] = useState("");
  const [loading, setLoading] = useState(false);
  const [lastError, setLastError] = useState<string | null>(null);
  const [failedPrompt, setFailedPrompt] = useState<string | null>(null);
  const messagesEndRef = useRef<HTMLDivElement>(null);

  const suggestedQuestions = [
    "Why was this variant ranked highly?",
    "What evidence supports this classification?",
    "Are there conflicting ClinVar assertions?",
    "What does the SHAP explanation mean?",
    "Which annotations are missing?",
  ];

  const [providerInfo, setProviderInfo] = useState<LlmStatusResponse | null>(null);

  // Load history and provider info when opened
  useEffect(() => {
    if (!isOpen) return;

    let mounted = true;
    api
      .getChatHistory(runId, variantId || undefined)
      .then((history) => {
        if (mounted) setMessages(history);
      })
      .catch((err) => console.error("Error loading chat history:", err));

    api
      .getLlmStatus()
      .then((info) => {
        if (mounted) setProviderInfo(info);
      })
      .catch(() => {});

    return () => {
      mounted = false;
    };
  }, [isOpen, runId, variantId]);

  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, lastError]);

  if (!isOpen) return null;

  const handleSendMessage = async (textToSend?: string) => {
    const text = textToSend || inputMessage;
    if (!text.trim() || loading) return;

    setInputMessage("");
    setLoading(true);
    setLastError(null);
    setFailedPrompt(null);

    // Optimistically append user message only if not already appended
    if (!textToSend || !messages.some((m) => m.role === "user" && m.content === text)) {
      setMessages((prev) => [...prev, { role: "user", content: text }]);
    }

    try {
      const res = await api.sendChatMessage(runId, text, variantId || undefined);
      setMessages((prev) => [...prev, { role: "assistant", content: res.reply }]);
    } catch (err: any) {
      setLastError(err.message || "Failed to reach Ollama daemon for chat inference.");
      setFailedPrompt(text);
    } finally {
      setLoading(false);
    }
  };

  const handleClearHistory = async () => {
    await api.clearChatHistory(runId, variantId || undefined);
    setMessages([]);
    setLastError(null);
    setFailedPrompt(null);
  };

  return (
    <div className="fixed inset-0 z-50 flex justify-end bg-slate-900/50 backdrop-blur-sm animate-in fade-in duration-200">
      <div className="bg-white w-full max-w-lg h-full shadow-2xl flex flex-col border-l border-slate-200">
        {/* Header */}
        <div className="p-4 border-b border-slate-200 flex items-center justify-between bg-slate-50">
          <div className="flex items-center gap-2.5">
            <div className="w-8 h-8 rounded-xl bg-gradient-to-tr from-sky-600 to-indigo-600 text-white flex items-center justify-center shadow-sm">
              <Bot className="w-4 h-4" />
            </div>
            <div>
              <h3 className="font-bold text-sm text-slate-900 flex items-center gap-1.5 flex-wrap">
                <span>GeneCopilot Research Chat</span>
                {providerInfo?.is_connected ? (
                  <span className="text-[10px] px-2 py-0.5 rounded-full font-bold bg-emerald-50 text-emerald-700 border border-emerald-200">
                    Ollama: {providerInfo.selected_model}
                  </span>
                ) : (
                  <span className="text-[10px] px-2 py-0.5 rounded-full font-bold bg-rose-50 text-rose-700 border border-rose-200">
                    Ollama: Disconnected
                  </span>
                )}
              </h3>
              <p className="text-[11px] text-slate-500 font-mono truncate max-w-[240px]">
                {variantId ? `Variant: ${variantId}` : `Run: ${runId}`}
              </p>
            </div>
          </div>

          <div className="flex items-center gap-1">
            <button
              onClick={handleClearHistory}
              title="Clear session history"
              className="p-1.5 rounded-lg hover:bg-slate-200 text-slate-400 hover:text-slate-700 transition"
            >
              <Trash2 className="w-4 h-4" />
            </button>
            <button
              onClick={onClose}
              className="p-1.5 rounded-lg hover:bg-slate-200 text-slate-400 hover:text-slate-700 transition"
            >
              <X className="w-5 h-5" />
            </button>
          </div>
        </div>

        {/* Suggested Questions Pills */}
        <div className="p-3 bg-slate-50/70 border-b border-slate-100 overflow-x-auto whitespace-nowrap space-x-1.5">
          {suggestedQuestions.map((q, idx) => (
            <button
              key={idx}
              onClick={() => handleSendMessage(q)}
              disabled={loading || (providerInfo !== null && !providerInfo.is_connected)}
              className="inline-block px-2.5 py-1 rounded-full text-[11px] font-medium bg-white border border-slate-200 text-slate-700 hover:bg-sky-50 hover:border-sky-300 hover:text-sky-800 transition disabled:opacity-50"
            >
              {q}
            </button>
          ))}
        </div>

        {/* Message History */}
        <div className="flex-1 p-4 overflow-y-auto space-y-3.5 text-xs">
          {messages.length === 0 ? (
            <div className="p-8 text-center text-slate-400 space-y-2">
              <MessageSquare className="w-8 h-8 mx-auto text-slate-300" />
              <p className="text-xs">Ask questions about ML prioritization, SHAP attributions, or retrieved clinical evidence.</p>
            </div>
          ) : (
            messages.map((m, idx) => {
              const isUser = m.role === "user";
              return (
                <div
                  key={idx}
                  className={`flex gap-2.5 ${isUser ? "justify-end" : "justify-start"}`}
                >
                  {!isUser && (
                    <div className="w-6 h-6 rounded-lg bg-indigo-50 text-indigo-600 flex items-center justify-center shrink-0 mt-0.5">
                      <Sparkles className="w-3.5 h-3.5" />
                    </div>
                  )}

                  <div
                    className={`max-w-[85%] rounded-2xl p-3 leading-relaxed whitespace-pre-wrap ${
                      isUser
                        ? "bg-sky-600 text-white rounded-tr-sm"
                        : "bg-slate-100 border border-slate-200/80 text-slate-800 rounded-tl-sm"
                    }`}
                  >
                    {m.content}
                  </div>

                  {isUser && (
                    <div className="w-6 h-6 rounded-lg bg-sky-100 text-sky-700 flex items-center justify-center shrink-0 mt-0.5">
                      <User className="w-3.5 h-3.5" />
                    </div>
                  )}
                </div>
              );
            })
          )}

          {loading && (
            <div className="flex items-center gap-2 text-xs text-slate-400 pl-8">
              <RefreshCw className="w-3.5 h-3.5 animate-spin text-sky-600" />
              <span>Synthesizing response via {providerInfo?.selected_model || "local Ollama"}...</span>
            </div>
          )}

          {lastError && failedPrompt && (
            <div className="p-3 rounded-xl bg-rose-50 border border-rose-200 text-rose-800 space-y-2 ml-8 text-xs">
              <div className="flex items-center justify-between">
                <span className="font-semibold flex items-center gap-1.5 text-rose-700">
                  <AlertTriangle className="w-3.5 h-3.5" />
                  <span>Ollama Generation Error</span>
                </span>
                <button
                  onClick={() => handleSendMessage(failedPrompt)}
                  disabled={loading}
                  className="inline-flex items-center gap-1 px-2.5 py-1 rounded bg-rose-600 hover:bg-rose-700 text-white text-[10px] font-bold transition disabled:opacity-50"
                >
                  <RefreshCw className="w-3 h-3" />
                  <span>Retry Question</span>
                </button>
              </div>
              <p className="font-mono text-[11px] leading-tight">{lastError}</p>
            </div>
          )}

          <div ref={messagesEndRef} />
        </div>

        {/* Input Bar */}
        <div className="p-3 border-t border-slate-200 bg-white space-y-2">
          <form
            onSubmit={(e) => {
              e.preventDefault();
              handleSendMessage();
            }}
            className="flex items-center gap-2"
          >
            <input
              type="text"
              placeholder="Ask a scientific question about this variant..."
              value={inputMessage}
              onChange={(e) => setInputMessage(e.target.value)}
              disabled={loading}
              className="flex-1 px-3.5 py-2 text-xs rounded-xl border border-slate-200 focus:outline-none focus:ring-2 focus:ring-sky-500"
            />
            <button
              type="submit"
              disabled={!inputMessage.trim() || loading}
              className="px-3.5 py-2 rounded-xl bg-sky-600 text-white font-semibold hover:bg-sky-700 disabled:opacity-50 transition"
            >
              <Send className="w-3.5 h-3.5" />
            </button>
          </form>
          <p className="text-[10px] text-slate-400 text-center">
            Investigational tool. Context scoped solely to this analysis run.
          </p>
        </div>
      </div>
    </div>
  );
}
