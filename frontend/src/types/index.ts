export interface AgentTraceStep {
  agent: string;
  action: string;
  tool?: string | null;
  input_args?: Record<string, any> | null;
  output_summary?: string | null;
  execution_type?: 'llm' | 'deterministic' | string | null;
  model?: string | null;
}


export interface ChatResponse {
  request_id: string;
  question: string;
  intent: string | null;
  answer: string;
  tool_results: Record<string, any>;
  agent_trace: AgentTraceStep[];
}

export interface ChatMessage {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  response?: ChatResponse;
  timestamp: string;
}

export interface SystemMetadata {
  dataset: string;
  max_date: string;
  last_3_months: string;
  total_stores: number;
  total_orders: number;
}
