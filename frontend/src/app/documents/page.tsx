"use client";

import { useEffect, useState } from 'react';
import { api } from '@/lib/api';
import { DocumentInfo, IndexStatus } from '@/lib/types';
import { IndexSummaryCard } from '@/components/documents/IndexSummaryCard';
import { DocumentsTable } from '@/components/documents/DocumentsTable';
import { IngestionProgress } from '@/components/documents/IngestionProgress';
import { Button } from '@/components/ui/Button';
import { RefreshCw, LayoutDashboard } from 'lucide-react';

export default function DocumentsPage() {
  const [status, setStatus] = useState<IndexStatus | null>(null);
  const [documents, setDocuments] = useState<DocumentInfo[]>([]);
  const [loading, setLoading] = useState(true);
  const [ingesting, setIngesting] = useState(false);

  const loadData = async () => {
    setLoading(true);
    try {
      const [s, docs] = await Promise.all([
        api.getIndexStatus(),
        api.getDocuments()
      ]);
      setStatus(s);
      setDocuments(docs);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    loadData();
  }, []);

  const handleIngest = async () => {
    setIngesting(true);
    try {
      await api.startIngestion();
      // progress component will take over
    } catch (err) {
      console.error(err);
      setIngesting(false);
    }
  };

  const handleRebuild = async () => {
    if (!confirm('Are you sure you want to completely rebuild the index? This will clear all current embeddings.')) return;
    setIngesting(true);
    try {
      await api.rebuildIndex();
      // progress component takes over
    } catch (err) {
      console.error(err);
      setIngesting(false);
    }
  };

  const onIngestComplete = () => {
    setIngesting(false);
    loadData();
  };

  if (loading) return <div className="text-center py-20 text-gray-500 animate-pulse">Loading documents...</div>;

  return (
    <div className="space-y-6">
      <div className="flex justify-between items-center mb-2">
        <h1 className="text-2xl font-medium text-bk-text">Knowledge Engine</h1>
      </div>

      <IndexSummaryCard status={status} />

      <div className="bg-white border text-sm border-bk-border rounded-lg p-4 flex justify-between items-center">
        <div className="text-bk-text-muted">
          Manages the embeddings and search indices for the document assistant.
        </div>
        <div className="flex gap-3">
          <Button variant="secondary" onClick={handleRebuild} disabled={ingesting}>
            <RefreshCw className={`h-4 w-4 mr-2 ${ingesting ? 'animate-spin' : ''}`} />
            Clear & Rebuild
          </Button>
          <Button variant="primary" onClick={handleIngest} disabled={ingesting}>
            <LayoutDashboard className="h-4 w-4 mr-2" />
            {status?.indexed ? 'Reload Index' : 'Load Documents'}
          </Button>
        </div>
      </div>

      {ingesting && (
        <div className="my-6">
          <IngestionProgress onComplete={onIngestComplete} />
        </div>
      )}

      <div>
        <h2 className="text-lg font-medium text-bk-text mb-4 mt-8">Indexed Documents</h2>
        <DocumentsTable documents={documents} />
      </div>
    </div>
  );
}
