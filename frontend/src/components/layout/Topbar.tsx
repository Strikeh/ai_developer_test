"use client";

import { useEffect, useState } from 'react';
import { api } from '@/lib/api';
import { Badge } from '../ui/Badge';
import { CheckCircle2, AlertCircle } from 'lucide-react';

export function Topbar() {
  const [isIndexed, setIsIndexed] = useState<boolean | null>(null);

  useEffect(() => {
    // Only check once on mount for the topbar, full status is on documents page
    api.getIndexStatus().then(status => {
      setIsIndexed(status.indexed);
    }).catch(() => {
      setIsIndexed(false);
    });
  }, []);

  return (
    <header className="h-16 bg-white border-b border-bk-border flex items-center justify-between px-8 sticky top-0 z-10 w-full">
      <div className="flex items-center">
        <h1 className="text-lg font-medium text-bk-text">Knowledge Assistant</h1>
      </div>
      
      <div className="flex items-center gap-4">
        {isIndexed !== null && (
          <div className="flex items-center text-sm gap-2">
            <span className="text-bk-text-muted">Index Status:</span>
            {isIndexed ? (
              <Badge variant="neutral" className="gap-1 bg-green-50 text-green-700 border-none">
                <CheckCircle2 className="h-3 w-3" /> Ready
              </Badge>
            ) : (
              <Badge variant="neutral" className="gap-1 bg-yellow-50 text-yellow-700 border-none">
                <AlertCircle className="h-3 w-3" /> Not Indexed
              </Badge>
            )}
          </div>
        )}
      </div>
    </header>
  );
}
