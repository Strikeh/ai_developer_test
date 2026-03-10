"use client";

import { useEffect, useState, useRef } from 'react';
import { X, FileText } from 'lucide-react';
import { api } from '@/lib/api';
import { DocumentInfo } from '@/lib/types';

interface DocumentViewerDialogProps {
  doc: DocumentInfo | null;
  onClose: () => void;
}

export function DocumentViewerDialog({ doc, onClose }: DocumentViewerDialogProps) {
  const [content, setContent] = useState<string | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  const dialogRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    if (!doc) return;
    setContent(null);
    setError('');
    setLoading(true);
    api.getDocumentContent(doc.file_name)
      .then(res => setContent(res.content))
      .catch(() => setError('Kon document niet laden.'))
      .finally(() => setLoading(false));
  }, [doc]);

  // Close on Escape
  useEffect(() => {
    const handler = (e: KeyboardEvent) => { if (e.key === 'Escape') onClose(); };
    document.addEventListener('keydown', handler);
    return () => document.removeEventListener('keydown', handler);
  }, [onClose]);

  if (!doc) return null;

  return (
    <div
      className="fixed inset-0 z-50 flex items-center justify-center p-4 bg-black/40 backdrop-blur-[2px] animate-in fade-in duration-150"
      onClick={e => { if (e.target === e.currentTarget) onClose(); }}
    >
      <div
        ref={dialogRef}
        className="bg-white rounded-xl shadow-2xl w-full max-w-3xl max-h-[85vh] flex flex-col overflow-hidden animate-in slide-in-from-bottom-4 duration-200"
      >
        {/* Header */}
        <div className="flex items-center gap-3 px-6 py-4 border-b border-gray-100">
          <div className="flex h-9 w-9 shrink-0 items-center justify-center rounded-lg bg-bk-yellow-light">
            <FileText className="h-4 w-4 text-bk-yellow-hover" />
          </div>
          <div className="flex-1 min-w-0">
            <h2 className="text-sm font-semibold text-gray-900 truncate">{doc.file_name}</h2>
            <p className="text-xs text-gray-400 capitalize mt-0.5">{doc.source_group} · {doc.chunk_count} chunks</p>
          </div>
          <button
            onClick={onClose}
            className="ml-2 p-1.5 rounded-md text-gray-400 hover:text-gray-700 hover:bg-gray-100 transition-colors"
            aria-label="Sluiten"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        {/* Body */}
        <div className="flex-1 overflow-y-auto px-6 py-5">
          {loading && (
            <div className="flex items-center justify-center py-20 text-gray-400 animate-pulse text-sm">
              Laden...
            </div>
          )}
          {error && (
            <div className="text-red-500 text-sm py-10 text-center">{error}</div>
          )}
          {content !== null && !loading && (
            <pre className="text-sm text-gray-700 font-mono whitespace-pre-wrap leading-relaxed break-words">
              {content}
            </pre>
          )}
        </div>
      </div>
    </div>
  );
}
