"use client";

import { RetrievedChunk } from '@/lib/types';
import { Badge } from '../ui/Badge';
import { FileText } from 'lucide-react';

interface SourcesListProps {
  sources: string[];
  chunks: RetrievedChunk[];
}

export function SourcesList({ sources, chunks }: SourcesListProps) {
  if (!sources || sources.length === 0) return <span className="text-sm text-gray-400">None cited</span>;

  // Group chunks by file to figure out max authority per file
  const getAuthority = (filename: string) => {
    const fileChunks = chunks.filter(c => c.file_name === filename);
    if (!fileChunks.length) return 'neutral';
    
    // Simplistic mapping
    const group = fileChunks[0].source_group;
    if (group === 'official') return 'official';
    if (group === 'internal') return 'internal';
    if (group === 'historical') return 'historical';
    if (group === 'archived') return 'archived';
    return 'neutral';
  };

  return (
    <div className="flex flex-wrap gap-2">
      {sources.map(src => (
        <Badge key={src} variant={getAuthority(src) as any} className="gap-1.5 pl-1.5 pr-3 py-1 cursor-default">
          <div className="bg-white/50 rounded-full p-0.5">
            <FileText className="h-3 w-3" />
          </div>
          {src}
        </Badge>
      ))}
    </div>
  );
}
