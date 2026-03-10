"use client";

import { AnswerResponse } from '@/lib/types';
import { SourcesList } from '@/components/ask/SourcesList';
import { Card } from '../ui/Card';
import { Badge } from '../ui/Badge';
import { AlertCircle, FileText } from 'lucide-react';
import { Button } from '../ui/Button';

interface AnswerPanelProps {
  answer: AnswerResponse;
  question: string;
  onShowDetails: () => void;
}

export function AnswerPanel({ answer, question, onShowDetails }: AnswerPanelProps) {
  const isNoAnswer = answer.retrieved_chunks.length === 0 || answer.answer.includes("No reliable information");

  // Determine confidence tag
  let confidence: 'strong' | 'partial' | 'none' = 'none';
  if (!isNoAnswer && answer.retrieved_chunks.length > 0) {
    const topScore = answer.retrieved_chunks[0].final_score;
    if (topScore > 0.65) confidence = 'strong';
    else if (topScore > 0.4) confidence = 'partial';
  }

  return (
    <Card className="w-full max-w-4xl mx-auto mt-8 animate-in fade-in slide-in-from-bottom-4 duration-500 relative">
      <div className="flex flex-col space-y-6">
        
        {/* Header / Question recap */}
        <div className="pb-4 border-b border-gray-100 flex justify-between items-start gap-4">
          <div>
            <h2 className="text-lg font-medium text-bk-text leading-tight">{question}</h2>
          </div>
          
          {confidence !== 'none' && (
            <Badge variant={confidence === 'strong' ? 'success' : 'warning'} className="shrink-0 whitespace-nowrap">
              {confidence === 'strong' ? 'Strong match' : 'Partial match'}
            </Badge>
          )}
        </div>

        {/* Notes (Nuances / Conflicts) */}
        {answer.notes && answer.notes.length > 0 && !isNoAnswer && (
          <div className="bg-amber-50 border border-amber-100 rounded-lg p-4 text-sm text-amber-900 flex gap-3">
            <AlertCircle className="h-5 w-5 text-amber-600 shrink-0" />
            <div className="space-y-1">
              <p className="font-medium text-amber-800">Note</p>
              <ul className="list-disc pl-4 space-y-1">
                {answer.notes.map((note, i) => (
                  <li key={i}>{note}</li>
                ))}
              </ul>
            </div>
          </div>
        )}

        {/* Main Answer Component */}
        {isNoAnswer ? (
          <div className="bg-gray-50 border border-gray-100 rounded-lg p-6 text-center flex flex-col items-center">
            <AlertCircle className="h-8 w-8 text-gray-400 mb-3" />
            <h3 className="font-medium text-gray-900 mb-1">No reliable answer found</h3>
            <p className="text-sm text-gray-500 max-w-sm">The indexed documentation does not contain enough information to answer this question reliably.</p>
          </div>
        ) : (
          <div className="text-bk-text leading-relaxed whitespace-pre-wrap text-[15px]">
            {answer.answer}
          </div>
        )}

        {/* Footer: Sources & Actions */}
        {!isNoAnswer && (
          <div className="pt-4 mt-6 border-t border-gray-100 flex flex-col sm:flex-row gap-4 items-start sm:items-center justify-between">
            <div className="flex-1">
              <span className="text-xs font-semibold text-gray-500 uppercase tracking-wider mb-2 block">Sources</span>
              <SourcesList sources={answer.sources} chunks={answer.retrieved_chunks} />
            </div>

            <div className="flex gap-2 shrink-0">
              <Button variant="secondary" onClick={onShowDetails} className="py-1.5! px-3! gap-1.5 h-8">
                <FileText className="h-3.5 w-3.5" />
                Raw chunks
              </Button>
            </div>
          </div>
        )}
      </div>
    </Card>
  );
}
