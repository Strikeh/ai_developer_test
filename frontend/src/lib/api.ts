import { 
  AnswerResponse, DocumentInfo, IndexStatus, 
  HistoryListResponse, HistoryDetail 
} from './types';

// API client that uses relative path, handled by the Next.js reverse proxy to FastAPI
const API_BASE = '/api';

export const api = {
  async ask(question: string): Promise<AnswerResponse> {
    const res = await fetch(`${API_BASE}/ask`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ question }),
    });
    if (!res.ok) throw new Error('Failed to ask question');
    return res.json();
  },

  async getDocuments(): Promise<DocumentInfo[]> {
    const res = await fetch(`${API_BASE}/documents`);
    if (!res.ok) throw new Error('Failed to load documents');
    return res.json();
  },

  async getIndexStatus(): Promise<IndexStatus> {
    const res = await fetch(`${API_BASE}/documents/status`);
    if (!res.ok) throw new Error('Failed to load status');
    return res.json();
  },

  async startIngestion(): Promise<{status: string}> {
    const res = await fetch(`${API_BASE}/documents/ingest`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({})
    });
    if (!res.ok) throw new Error('Failed to start ingestion');
    return res.json();
  },

  async rebuildIndex(): Promise<{status: string}> {
    const res = await fetch(`${API_BASE}/documents/rebuild`, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({})
    });
    if (!res.ok) throw new Error('Failed to rebuild index');
    return res.json();
  },

  async getHistory(limit=20, offset=0, search='', filter='all'): Promise<HistoryListResponse> {
    const params = new URLSearchParams({ limit: String(limit), offset: String(offset), search, filter });
    const res = await fetch(`${API_BASE}/history?${params}`);
    if (!res.ok) throw new Error('Failed to load history');
    return res.json();
  },

  async getHistoryDetail(id: string): Promise<HistoryDetail> {
    const res = await fetch(`${API_BASE}/history/${id}`);
    if (!res.ok) throw new Error('Failed to load history detail');
    return res.json();
  },

  async getDocumentContent(filename: string): Promise<{ file_name: string; content: string }> {
    const res = await fetch(`${API_BASE}/documents/${encodeURIComponent(filename)}/content`);
    if (!res.ok) throw new Error('Failed to load document content');
    return res.json();
  },

  async togglePin(id: string, is_pinned: boolean): Promise<void> {
    const res = await fetch(`${API_BASE}/history/${id}/pin?is_pinned=${is_pinned}`, {
      method: 'PATCH'
    });
    if (!res.ok) throw new Error('Failed to pin/unpin');
  }
};
