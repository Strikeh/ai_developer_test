"use client";

import { IndexStatus } from '@/lib/types';
import { Card } from '../ui/Card';
import { Database, FileText, CheckCircle2, AlertCircle } from 'lucide-react';

interface IndexSummaryCardProps {
  status: IndexStatus | null;
}

export function IndexSummaryCard({ status }: IndexSummaryCardProps) {
  if (!status) return null;

  return (
    <Card className="flex flex-col sm:flex-row gap-8 items-center justify-between">
      <div className="flex items-center gap-6">
        <div className="bg-bk-yellow-light p-4 rounded-full text-bk-yellow-hover">
          <Database className="h-6 w-6" />
        </div>
        <div>
          <h3 className="font-medium text-lg text-bk-text">Knowledge Engine</h3>
          <p className="text-sm text-bk-text-muted mt-1">
            {status.indexed ? (
              <span className="flex items-center gap-1.5 text-green-600">
                <CheckCircle2 className="h-4 w-4" /> Ready for answering
              </span>
            ) : (
              <span className="flex items-center gap-1.5 text-yellow-600">
                <AlertCircle className="h-4 w-4" /> Index not built
              </span>
            )}
          </p>
        </div>
      </div>
      
      <div className="flex gap-12 text-center">
        <div>
          <p className="text-2xl font-semibold text-bk-text">{status.document_count}</p>
          <p className="text-xs text-bk-text-muted uppercase tracking-wider mt-1">Documents</p>
        </div>
        <div>
          <p className="text-2xl font-semibold text-bk-text">{status.chunk_count}</p>
          <p className="text-xs text-bk-text-muted uppercase tracking-wider mt-1">Chunks indexed</p>
        </div>
      </div>
    </Card>
  );
}
