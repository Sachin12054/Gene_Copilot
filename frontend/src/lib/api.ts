import {
  AnalysisHealth,
  AnalysisSummary,
  DashboardMetrics,
  VariantListResponse,
  VariantDetail,
  EvidenceResponse,
  ConflictReport,
  ExplanationResponse,
  ChatMessageResponse,
  LlmStatusResponse,
  SelectModelResponse,
} from "@/types";

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://127.0.0.1:8000/api";

class ApiError extends Error {
  status: number;
  constructor(message: string, status: number) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

async function handleResponse<T>(res: Response): Promise<T> {
  if (!res.ok) {
    let errorDetail = `HTTP ${res.status}: ${res.statusText}`;
    try {
      const errorJson = await res.json();
      if (errorJson && errorJson.detail) {
        errorDetail = errorJson.detail;
      }
    } catch {
      // ignore json parse error on html/text error responses
    }
    throw new ApiError(errorDetail, res.status);
  }
  return res.json();
}

export const api = {
  async getHealth(): Promise<AnalysisHealth> {
    const res = await fetch(`${API_BASE}/health`, { cache: "no-store" });
    return handleResponse<AnalysisHealth>(res);
  },

  async getDashboard(): Promise<DashboardMetrics> {
    const res = await fetch(`${API_BASE}/analyses/dashboard`, { cache: "no-store" });
    return handleResponse<DashboardMetrics>(res);
  },

  async getAnalyses(limit: number = 50): Promise<AnalysisSummary[]> {
    const res = await fetch(`${API_BASE}/analyses?limit=${limit}`, { cache: "no-store" });
    return handleResponse<AnalysisSummary[]>(res);
  },

  async getAnalysis(runId: string): Promise<AnalysisSummary> {
    const res = await fetch(`${API_BASE}/analyses/${encodeURIComponent(runId)}`, {
      cache: "no-store",
    });
    return handleResponse<AnalysisSummary>(res);
  },

  async uploadVcf(file: File): Promise<AnalysisSummary> {
    const formData = new FormData();
    formData.append("file", file);

    const res = await fetch(`${API_BASE}/analyses`, {
      method: "POST",
      body: formData,
    });
    return handleResponse<AnalysisSummary>(res);
  },

  async getVariants(
    runId: string,
    params: {
      page?: number;
      page_size?: number;
      min_score?: number;
      consequence?: string;
      search?: string;
    } = {}
  ): Promise<VariantListResponse> {
    const url = new URL(`${API_BASE}/analyses/${encodeURIComponent(runId)}/variants`);
    if (params.page !== undefined) url.searchParams.append("page", params.page.toString());
    if (params.page_size !== undefined)
      url.searchParams.append("page_size", params.page_size.toString());
    if (params.min_score !== undefined && params.min_score > 0)
      url.searchParams.append("min_score", params.min_score.toString());
    if (params.consequence) url.searchParams.append("consequence", params.consequence);
    if (params.search) url.searchParams.append("search", params.search);

    const res = await fetch(url.toString(), { cache: "no-store" });
    return handleResponse<VariantListResponse>(res);
  },

  async getVariantDetail(runId: string, variantId: string): Promise<VariantDetail> {
    const res = await fetch(
      `${API_BASE}/analyses/${encodeURIComponent(runId)}/variants/${encodeURIComponent(variantId)}`,
      { cache: "no-store" }
    );
    return handleResponse<VariantDetail>(res);
  },

  async getVariantEvidence(runId: string, variantId: string): Promise<EvidenceResponse> {
    const res = await fetch(
      `${API_BASE}/analyses/${encodeURIComponent(runId)}/variants/${encodeURIComponent(variantId)}/evidence`,
      { cache: "no-store" }
    );
    return handleResponse<EvidenceResponse>(res);
  },

  async getVariantExplanation(runId: string, variantId: string): Promise<ExplanationResponse> {
    const res = await fetch(
      `${API_BASE}/analyses/${encodeURIComponent(runId)}/variants/${encodeURIComponent(variantId)}/explanation`,
      { method: "POST", cache: "no-store" }
    );
    return handleResponse<ExplanationResponse>(res);
  },

  async getVariantConflicts(runId: string, variantId: string): Promise<ConflictReport> {
    const res = await fetch(
      `${API_BASE}/analyses/${encodeURIComponent(runId)}/variants/${encodeURIComponent(variantId)}/conflicts`,
      { cache: "no-store" }
    );
    return handleResponse<ConflictReport>(res);
  },

  async sendChatMessage(runId: string, message: string, variantId?: string): Promise<ChatMessageResponse> {
    const res = await fetch(`${API_BASE}/analyses/${encodeURIComponent(runId)}/chat`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ message, variant_id: variantId || null }),
      cache: "no-store"
    });
    return handleResponse<ChatMessageResponse>(res);
  },

  async getChatHistory(runId: string, variantId?: string): Promise<Array<{ role: string; content: string }>> {
    const url = new URL(`${API_BASE}/analyses/${encodeURIComponent(runId)}/chat/history`);
    if (variantId) url.searchParams.append("variant_id", variantId);
    const res = await fetch(url.toString(), { cache: "no-store" });
    return handleResponse<Array<{ role: string; content: string }>>(res);
  },

  async clearChatHistory(runId: string, variantId?: string): Promise<void> {
    const url = new URL(`${API_BASE}/analyses/${encodeURIComponent(runId)}/chat/history`);
    if (variantId) url.searchParams.append("variant_id", variantId);
    await fetch(url.toString(), { method: "DELETE" });
  },

  async getLlmStatus(): Promise<LlmStatusResponse> {
    const res = await fetch(`${API_BASE}/llm/status`, { cache: "no-store" });
    return handleResponse<LlmStatusResponse>(res);
  },

  async probeLlm(): Promise<LlmStatusResponse> {
    const res = await fetch(`${API_BASE}/llm/probe`, { method: "POST", cache: "no-store" });
    return handleResponse<LlmStatusResponse>(res);
  },

  async getLlmModels(): Promise<{ installed_models: string[]; selected_model: string; is_connected: boolean; status: string }> {
    const res = await fetch(`${API_BASE}/llm/models`, { cache: "no-store" });
    return handleResponse<{ installed_models: string[]; selected_model: string; is_connected: boolean; status: string }>(res);
  },

  async selectLlmModel(modelName: string): Promise<SelectModelResponse> {
    const res = await fetch(`${API_BASE}/llm/select-model`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ model_name: modelName }),
      cache: "no-store",
    });
    return handleResponse<SelectModelResponse>(res);
  },

  getReportDownloadUrl(runId: string, format: "csv" | "json" | "html"): string {
    return `${API_BASE}/analyses/${encodeURIComponent(runId)}/report?format=${format}`;
  },
};
