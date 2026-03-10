"use client";

import { RetrievedChunk } from '@/lib/types';
import { X, ChevronRight, Hash } from 'lucide-react';
import { Badge } from '../ui/Badge';

interface RetrievalDetailsDrawerProps {
  open: boolean;
  onClose: () => void;
  chunks: RetrievedChunk[];
}

export function RetrievalDetailsDrawer({ open, onClose, chunks }: RetrievalDetailsDrawerProps) {
  return (
    <>
      {/* Backdrop overlay */}
      {open && (
        <div 
          className="fixed inset-0 bg-gray-900/20 z-40 transition-opacity"
          onClick={onClose}
        />
      )}
      
      {/* Drawer */}
      <div 
        className={`fixed top-0 right-0 h-full w-[450px] bg-white shadow-2xl border-l border-gray-200 z-50 transform transition-transform duration-300 ease-in-out flex flex-col ${open ? 'translate-x-0' : 'translate-x-full'}`}
      >
        <div className="flex items-center justify-between p-6 border-b border-gray-100">
          <div>
            <h3 className="text-lg font-medium text-gray-900">Retrieval Details</h3>
            <p className="text-sm text-gray-500 mt-1">Top chunks used for generation</p>
          </div>
          <button 
            onClick={onClose}
            className="p-2 -mr-2 text-gray-400 hover:text-gray-700 hover:bg-gray-100 rounded-full transition-colors"
          >
            <X className="h-5 w-5" />
          </button>
        </div>
        
        <div className="flex-1 overflow-y-auto p-6 space-y-6 bg-gray-50/50">
          {chunks.length === 0 ? (
            <p className="text-sm text-gray-500 text-center py-8">No chunks retrieved.</p>
          ) : (
            chunks.map((chunk, i) => (
              <div key={chunk.chunk_id || i} className="bg-white rounded-lg border border-gray-200 p-4 shadow-sm">
                <div className="flex justify-between items-start mb-3 gap-3">
                  <div className="min-w-0">
                    <p className="font-medium text-sm text-gray-900 truncate" title={chunk.file_name}>
                      {chunk.file_name}
                    </p>
                    {chunk.section_title && (
                      <p className="text-xs text-gray-500 mt-1 flex items-center gap-1">
                        <Hash className="h-3 w-3" /> {chunk.section_title}
                      </p>
                    )}
                  </div>
                  <div className="flex flex-col items-end gap-1 shrink-0">
                    <div className="text-xs font-mono font-medium text-gray-600 bg-gray-100 px-2 py-0.5 rounded">
                      Score: {chunk.final_score.toFixed(3)}
                    </div>
                  </div>
                </div>
                
                <div className="bg-gray-50 rounded p-3 text-xs text-gray-700 leading-relaxed font-mono whitespace-pre-wrap mt-2 overflow-x-hidden border border-gray-100">
                  {chunk.text}
                </div>
              </div>
            ))
          )}
        </div>
      </div>
    </>
  );
}
