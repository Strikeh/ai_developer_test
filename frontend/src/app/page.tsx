"use client";

import { useState } from 'react';
import { api } from '@/lib/api';
import { AnswerResponse } from '@/lib/types';
import { QuestionComposer } from '@/components/ask/QuestionComposer';
import { AnswerPanel } from '@/components/ask/AnswerPanel';
import { RetrievalDetailsDrawer } from '@/components/ask/RetrievalDetailsDrawer';

export default function AskPage() {
  const [asking, setAsking] = useState(false);
  const [answer, setAnswer] = useState<AnswerResponse | null>(null);
  const [currentQuestion, setCurrentQuestion] = useState('');
  const [showDrawer, setShowDrawer] = useState(false);
  const [error, setError] = useState('');

  const handleAsk = async (question: string) => {
    setAsking(true);
    setError('');
    setAnswer(null);
    setCurrentQuestion(question);
    
    try {
      const result = await api.ask(question);
      setAnswer(result);
    } catch (err: any) {
      setError(err.message || 'An error occurred.');
    } finally {
      setAsking(false);
    }
  };

  return (
    <div className="flex flex-col h-full items-center justify-start pt-12 pb-24 relative w-full">
      {/* Hero section when no question is active */}
      {!answer && !asking && !error && (
        <div className="text-center mb-10 w-full max-w-2xl px-4 animate-in fade-in duration-500">
          <h2 className="text-3xl font-light tracking-tight text-bk-text mb-3">Waar ben je naar op zoek?</h2>
          <p className="text-gray-500 text-sm">
            Stel je vraag en krijg direct antwoord uit onze uitgebreide interne kennisbank, gebaseerd op projectdocumentatie en richtlijnen.
          </p>
        </div>
      )}

      {/* Input Composer */}
      <div className={`w-full transition-all duration-500 ease-in-out ${answer ? 'mb-8' : 'mb-0'}`}>
        <QuestionComposer onAsk={handleAsk} isLoading={asking} />
      </div>

      {/* Loading state skeleton */}
      {asking && (
        <div className="w-full max-w-4xl mx-auto mt-8 animate-pulse">
          <div className="bg-white border border-gray-100 rounded-lg p-6 space-y-4 shadow-sm">
            <div className="h-4 bg-gray-100 rounded w-1/3 mb-6"></div>
            <div className="h-3 bg-gray-50 rounded w-full"></div>
            <div className="h-3 bg-gray-50 rounded w-full"></div>
            <div className="h-3 bg-gray-50 rounded w-5/6"></div>
            <div className="h-3 bg-gray-50 rounded w-4/6 mt-4"></div>
          </div>
        </div>
      )}

      {/* Error state */}
      {error && !asking && (
        <div className="w-full max-w-4xl mx-auto mt-8 bg-red-50 text-red-600 p-4 rounded-lg border border-red-100 flex items-center gap-3">
          <span className="font-medium">Error:</span> {error}
        </div>
      )}

      {/* Answer Panel */}
      {answer && !asking && (
        <AnswerPanel 
          answer={answer} 
          question={currentQuestion}
          onShowDetails={() => setShowDrawer(true)} 
        />
      )}

      {/* Side Drawer for Details */}
      <RetrievalDetailsDrawer 
        open={showDrawer}
        onClose={() => setShowDrawer(false)}
        chunks={answer?.retrieved_chunks || []}
      />
    </div>
  );
}
