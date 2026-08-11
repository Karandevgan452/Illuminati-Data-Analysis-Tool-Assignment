import { ChatResponse, SystemMetadata } from '@/types';

const API_BASE = process.env.NEXT_PUBLIC_API_URL || 'http://localhost:8000';

export async function sendChatMessage(question: string): Promise<ChatResponse> {
  const res = await fetch(`${API_BASE}/api/chat`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ question }),
  });

  if (!res.ok) {
    const errorData = await res.json().catch(() => ({}));
    throw new Error(errorData.detail || 'Failed to process analytics query');
  }

  return res.json();
}

export async function fetchMetadata(): Promise<SystemMetadata> {
  const res = await fetch(`${API_BASE}/api/metadata`);
  if (!res.ok) {
    throw new Error('Failed to fetch system metadata');
  }
  return res.json();
}

export async function fetchHealth(): Promise<{ status: string; environment: string }> {
  const res = await fetch(`${API_BASE}/api/health`);
  if (!res.ok) {
    throw new Error('Failed health check');
  }
  return res.json();
}
