"use client";

import { useState, KeyboardEvent } from "react";
import { ArrowUp, Hash } from "lucide-react";

interface QuestionComposerProps {
  onAsk: (question: string) => void;
  isLoading: boolean;
}

const SUGGESTIONS = [
  "Hoe werkt de goedkeuring van leveranciers?",
  "Wat is het verschil tussen fasen en blokken?",
  "Welke rollen zijn er binnen een project?",
];

export function QuestionComposer({ onAsk, isLoading }: QuestionComposerProps) {
  const [question, setQuestion] = useState("");
  const canSubmit = !!question.trim() && !isLoading;

  const handleSubmit = () => {
    if (canSubmit) {
      onAsk(question);
      setQuestion("");
    }
  };

  const handleKeyDown = (e: KeyboardEvent) => {
    if (e.key === "Enter" && !e.shiftKey) {
      e.preventDefault();
      handleSubmit();
    }
  };

  return (
    <div className="w-full max-w-3xl mx-auto flex flex-col items-center">
      <div className="w-full relative shadow-sm rounded-lg flex flex-col bg-white border border-bk-border focus-within:ring-2 focus-within:ring-bk-yellow transition-all p-2 gap-2">
        <textarea
          value={question}
          onChange={(e) => setQuestion(e.target.value)}
          onKeyDown={handleKeyDown}
          placeholder="Stel hier een vraag (bijv. 'Wat gebeurt er als projectkosten overschreden worden?')"
          className="w-full resize-none outline-none border-none p-2 min-h-[60px] text-bk-text placeholder:text-gray-400 bg-transparent"
          disabled={isLoading}
          rows={2}
        />
        <div className="flex justify-between items-center w-full px-2 pb-1">
          <div className="text-xs text-bk-text-muted flex items-center gap-1">
            <span>
              Press{" "}
              <kbd className="font-mono bg-gray-100 px-1 rounded">Enter</kbd> to
              ask
            </span>
          </div>
          <button
            onClick={handleSubmit}
            disabled={!canSubmit}
            aria-label="Verstuur vraag"
            className="inline-flex items-center gap-2 rounded-lg px-4 h-9 text-sm font-semibold transition-all bg-bk-yellow text-white hover:bg-bk-yellow-hover disabled:bg-gray-100 disabled:text-gray-400 disabled:cursor-not-allowed shadow-sm"
          >
            {isLoading ? (
              <span className="animate-spin text-base leading-none">◌</span>
            ) : (
              <>
                <ArrowUp className="h-4 w-4 stroke-[3] shrink-0" />
                <span>Verstuur</span>
              </>
            )}
          </button>
        </div>
      </div>

      <div className="mt-6 flex flex-wrap justify-center gap-2 max-w-2xl">
        {SUGGESTIONS.map((suggestion) => (
          <button
            key={suggestion}
            onClick={() => {
              onAsk(suggestion);
              setQuestion("");
            }}
            disabled={isLoading}
            className="flex items-center gap-1.5 text-xs bg-white border border-bk-border rounded-full px-3 py-1.5 text-bk-text hover:bg-bk-yellow-light hover:text-bk-yellow-hover hover:border-bk-yellow/40 transition-colors disabled:opacity-50"
          >
            <Hash className="h-3 w-3 opacity-50" />
            {suggestion}
          </button>
        ))}
      </div>
    </div>
  );
}
