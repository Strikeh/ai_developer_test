export interface RetrievedChunk {
  chunk_id: string;
  file_name: string;
  text: string;
  semantic_score: number;
  keyword_score: number;
  authority_score: number;
  final_score: number;
  source_group: string;
  section_title: string | null;
}

export interface AnswerResponse {
  answer: string;
  sources: string[];
  notes: string[];
  retrieved_chunks: RetrievedChunk[];
  history_id: string | null;
}

export interface HistoryItem {
  id: string;
  question: string;
  answer_preview: string;
  sources: string[];
  created_at: string;
  is_pinned: boolean;
  confidence: string;
}

export interface HistoryDetail {
  id: string;
  question: string;
  answer: string;
  sources: string[];
  notes: string[];
  retrieved_chunks: RetrievedChunk[];
  created_at: string;
  is_pinned: boolean;
  confidence: string;
}

export interface HistoryListResponse {
  items: HistoryItem[];
  total: number;
}

export interface DocumentInfo {
  file_name: string;
  source_group: string;
  authority_label: string;
  authority_score: number;
  chunk_count: number;
  is_archived: boolean;
  is_internal_note: boolean;
  contains_disclaimer: boolean;
}

export interface IndexStatus {
  document_count: number;
  chunk_count: number;
  indexed: boolean;
  last_indexed: string | null;
  groups: Record<string, number>;
}

export interface IngestProgressEvent {
  step: string;
  detail: string;
  progress: number;
}
