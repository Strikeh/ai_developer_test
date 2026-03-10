"use client";

import { useEffect, useState } from 'react';
import { IngestProgressEvent } from '@/lib/types';
import { Card } from '../ui/Card';

export function IngestionProgress({ onComplete }: { onComplete: () => void }) {
  const [event, setEvent] = useState<IngestProgressEvent | null>(null);

  useEffect(() => {
    const sse = new EventSource('/api/documents/ingest/progress');
    
    sse.onmessage = (e) => {
      try {
        const data: IngestProgressEvent = JSON.parse(e.data);
        setEvent(data);
        if (data.progress >= 1) {
          setTimeout(() => {
            sse.close();
            onComplete();
          }, 1500);
        }
      } catch (err) {
        console.error('SSE Error:', err);
      }
    };

    return () => sse.close();
  }, [onComplete]);

  if (!event) return null;

  return (
    <Card className="bg-bk-yellow-light/50 border-bk-yellow/20">
      <div className="flex justify-between text-sm font-medium mb-3">
        <span className="text-gray-900">{event.step}</span>
        <span className="text-gray-500">{Math.round(event.progress * 100)}%</span>
      </div>
      <div className="w-full bg-gray-200 rounded-full h-2 mb-2 overflow-hidden">
        <div 
          className="bg-bk-yellow h-2 rounded-full transition-all duration-300 ease-out" 
          style={{ width: `${event.progress * 100}%` }}
        ></div>
      </div>
      <p className="text-xs text-gray-500">{event.detail}</p>
    </Card>
  );
}
