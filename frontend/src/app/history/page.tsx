"use client";

import { useEffect, useState } from 'react';
import { api } from '@/lib/api';
import { HistoryItem } from '@/lib/types';
import { Card } from '@/components/ui/Card';
import { Badge } from '@/components/ui/Badge';
import { Search, Star, MessageSquare } from 'lucide-react';
import Link from 'next/link';

export default function HistoryPage() {
  const [items, setItems] = useState<HistoryItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [searchTerm, setSearchTerm] = useState('');
  const [favoritesOnly, setFavoritesOnly] = useState(false);

  useEffect(() => {
    loadData();
  }, []);

  const loadData = async () => {
    try {
      const res = await api.getHistory();
      setItems(res.items);
    } catch (err) {
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleTogglePin = async (id: string, currentPin: boolean) => {
    try {
      await api.togglePin(id, !currentPin);
      setItems(items.map(item => item.id === id ? { ...item, is_pinned: !currentPin } : item));
    } catch (e) {
      console.error(e);
    }
  };

  const filteredItems = items.filter(item => {
    const matchSearch = item.question.toLowerCase().includes(searchTerm.toLowerCase()) ||
      item.answer_preview.toLowerCase().includes(searchTerm.toLowerCase());
    const matchFav = !favoritesOnly || item.is_pinned;
    return matchSearch && matchFav;
  });

  return (
    <div className="space-y-6">
      <h1 className="text-2xl font-medium text-bk-text">Session History</h1>

      <div className="flex gap-3 mb-6">
        <div className="relative flex-1">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-gray-400 pointer-events-none" />
          <input
            type="text"
            value={searchTerm}
            onChange={e => setSearchTerm(e.target.value)}
            placeholder="Zoek in eerdere vragen..."
            className="w-full pl-10 pr-4 py-2 bg-white border border-bk-border rounded-lg text-sm focus:ring-2 focus:ring-bk-yellow focus:outline-none"
          />
        </div>
        <button
          onClick={() => setFavoritesOnly(v => !v)}
          title={favoritesOnly ? 'Toon alle' : 'Alleen favorieten'}
          className={`inline-flex items-center gap-2 px-4 py-2 rounded-lg border text-sm font-medium transition-colors ${
            favoritesOnly
              ? 'bg-bk-yellow border-bk-yellow text-white'
              : 'bg-white border-bk-border text-gray-500 hover:border-bk-yellow/60 hover:text-bk-yellow'
          }`}
        >
          <Star className="h-4 w-4" fill={favoritesOnly ? 'currentColor' : 'none'} />
          Favorieten
        </button>
      </div>

      <div className="space-y-4">
        {loading ? (
          <div className="text-center py-10 text-gray-500 animate-pulse">Loading history...</div>
        ) : items.length === 0 ? (
          <div className="text-center py-20 text-gray-500 bg-white border border-gray-100 rounded-lg">
            No history found. Ask your first question!
          </div>
        ) : filteredItems.length === 0 ? (
          <div className="text-center py-16 text-gray-500 bg-white border border-gray-100 rounded-lg">
            Geen resultaten gevonden voor deze filters.
          </div>
        ) : (
          filteredItems.map(item => (
            <Card key={item.id} className="hover:border-bk-yellow/50 group relative">
              <div className="flex items-start justify-between">
                <div className="pr-12">
                  <h3 className="text-lg font-medium text-gray-900 mb-2">{item.question}</h3>
                  <p className="text-sm text-gray-600 line-clamp-2 mb-3 leading-relaxed">
                    {item.answer_preview}
                  </p>
                  <div className="flex items-center gap-3">
                    <span className="text-xs text-gray-400">
                      {new Date(item.created_at).toLocaleDateString(undefined, {
                        month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit'
                      })}
                    </span>
                    <span className="w-1 h-1 rounded-full bg-gray-300"></span>
                    <div className="flex items-center gap-1.5 text-xs text-gray-500">
                      <MessageSquare className="h-3 w-3" />
                      {item.sources.length} sources
                    </div>
                  </div>
                </div>
                
                <button 
                  onClick={() => handleTogglePin(item.id, item.is_pinned)}
                  className={`p-2 rounded-full hover:bg-gray-50 transition-colors absolute right-4 top-4 ${item.is_pinned ? 'text-bk-yellow' : 'text-gray-300 opacity-0 group-hover:opacity-100'}`}
                >
                  <Star className="h-5 w-5" fill={item.is_pinned ? "currentColor" : "none"} />
                </button>
              </div>
            </Card>
          ))
        )}
      </div>
    </div>
  );
}
