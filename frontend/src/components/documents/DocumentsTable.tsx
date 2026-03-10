"use client";

import { useState, useMemo } from 'react';
import { DocumentInfo } from '@/lib/types';
import { Card } from '../ui/Card';
import { Badge } from '../ui/Badge';
import { FileText, AlertTriangle, Info, Search, FilterX } from 'lucide-react';
import { DocumentViewerDialog } from './DocumentViewerDialog';

interface DocumentsTableProps {
  documents: DocumentInfo[];
}

function getAuthorityMeta(score: number) {
  if (score >= 0.95) {
    return {
      label: 'Zeer hoog',
      description: 'Formele bron met sterke signalen',
      dotClassName: 'bg-emerald-500',
      chipClassName: 'border-emerald-200 bg-emerald-50 text-emerald-800',
    };
  }

  if (score >= 0.8) {
    return {
      label: 'Hoog',
      description: 'Betrouwbare officiële bron',
      dotClassName: 'bg-emerald-500',
      chipClassName: 'border-emerald-200 bg-emerald-50 text-emerald-800',
    };
  }

  if (score >= 0.5) {
    return {
      label: 'Gemiddeld',
      description: 'Nuttig, maar minder formeel of historisch',
      dotClassName: 'bg-amber-500',
      chipClassName: 'border-amber-200 bg-amber-50 text-amber-800',
    };
  }

  if (score >= 0.35) {
    return {
      label: 'Laag',
      description: 'Informele bron of beperkte betrouwbaarheid',
      dotClassName: 'bg-rose-500',
      chipClassName: 'border-rose-200 bg-rose-50 text-rose-800',
    };
  }

  return {
    label: 'Zeer laag',
    description: 'Gearchiveerd of sterk verouderd',
    dotClassName: 'bg-rose-500',
    chipClassName: 'border-rose-200 bg-rose-50 text-rose-800',
  };
}

function getGroupBadgeClassName(group: string) {
  switch (group) {
    case 'official':
      return 'bg-bk-yellow-light text-amber-900 border-amber-300/80';
    case 'historical':
      return 'bg-orange-50 text-orange-800 border-orange-200';
    case 'internal':
      return 'bg-slate-100 text-slate-700 border-slate-200';
    case 'archived':
      return 'bg-stone-100 text-stone-500 border-stone-200';
    default:
      return 'bg-gray-100 text-gray-700 border-gray-200';
  }
}

function formatGroupLabel(group: string) {
  if (!group) return 'Unknown';
  return group.charAt(0).toUpperCase() + group.slice(1);
}

export function DocumentsTable({ documents }: DocumentsTableProps) {
  const [searchTerm, setSearchTerm] = useState('');
  const [authorityFilter, setAuthorityFilter] = useState('All');
  const [groupFilter, setGroupFilter] = useState('All');
  const [selectedDoc, setSelectedDoc] = useState<DocumentInfo | null>(null);

  // Extract unique values for dropdowns
  const authorities = useMemo(() => ['All', ...Array.from(new Set(documents.map(d => getAuthorityMeta(d.authority_score).label)))], [documents]);
  const groups = useMemo(() => ['All', ...Array.from(new Set(documents.map(d => d.source_group)))], [documents]);

  const filteredDocuments = useMemo(() => {
    return documents.filter(doc => {
      const matchSearch = doc.file_name.toLowerCase().includes(searchTerm.toLowerCase());
      const matchAuthority = authorityFilter === 'All' || getAuthorityMeta(doc.authority_score).label === authorityFilter;
      const matchGroup = groupFilter === 'All' || doc.source_group === groupFilter;
      return matchSearch && matchAuthority && matchGroup;
    });
  }, [documents, searchTerm, authorityFilter, groupFilter]);

  const clearFilters = () => {
    setSearchTerm('');
    setAuthorityFilter('All');
    setGroupFilter('All');
  };

  return (
    <div className="space-y-4">
      {/* Filters */}
      <div className="flex flex-col sm:flex-row gap-4 bg-white p-4 border border-bk-border rounded-lg shadow-sm">
        <div className="flex-1 relative">
          <Search className="absolute left-3 top-1/2 -translate-y-1/2 h-4 w-4 text-gray-400" />
          <input 
            type="text" 
            placeholder="Zoek op bestandsnaam..." 
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="w-full pl-9 pr-4 py-2 border border-gray-200 rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-bk-yellow focus:border-transparent"
          />
        </div>
        <div className="flex gap-4">
          <select 
            value={authorityFilter}
            onChange={(e) => setAuthorityFilter(e.target.value)}
            className="px-3 py-2 border border-gray-200 rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-bk-yellow bg-white min-w-[140px]"
            title="Filter by authority"
          >
            {authorities.map(auth => (
              <option key={auth} value={auth}>{auth === 'All' ? 'Alle authority' : auth}</option>
            ))}
          </select>
          <select 
            value={groupFilter}
            onChange={(e) => setGroupFilter(e.target.value)}
            className="px-3 py-2 border border-gray-200 rounded-md text-sm focus:outline-none focus:ring-2 focus:ring-bk-yellow bg-white min-w-[140px] capitalize"
            title="Filter by group"
          >
            {groups.map(grp => (
              <option key={grp} value={grp}>{grp === 'All' ? 'Alle Groepen' : grp}</option>
            ))}
          </select>
          {(searchTerm !== '' || authorityFilter !== 'All' || groupFilter !== 'All') && (
            <button 
              onClick={clearFilters}
              className="px-3 py-2 bg-gray-50 text-gray-600 border border-gray-200 rounded-md text-sm hover:bg-gray-100 flex items-center gap-2 transition-colors"
              title="Filters wissen"
            >
              <FilterX className="h-4 w-4" />
            </button>
          )}
        </div>
      </div>

      <Card noPadding className="overflow-hidden">
        <div className="overflow-x-auto w-full">
          <table className="w-full text-left border-collapse">
            <thead>
              <tr className="bg-gray-50/50 border-b border-gray-200">
                <th className="py-3 px-6 text-xs font-semibold text-gray-500 tracking-wider">File Name</th>
                <th className="py-3 px-6 text-xs font-semibold text-gray-500 tracking-wider">Authority</th>
                <th className="py-3 px-6 text-xs font-semibold text-gray-500 tracking-wider">Group</th>
                <th className="py-3 px-6 text-xs font-semibold text-gray-500 tracking-wider">Chunks</th>
                <th className="py-3 px-6 text-xs font-semibold text-gray-500 tracking-wider">Flags</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-gray-100">
              {filteredDocuments.length === 0 ? (
                <tr>
                  <td colSpan={5} className="py-8 text-center text-gray-500 text-sm">
                    Geen documenten gevonden met deze filters.
                  </td>
                </tr>
              ) : (
                filteredDocuments.map(doc => (
                  <tr key={doc.file_name} className="hover:bg-gray-50/50 transition-colors">
                    <td className="py-3 px-6">
                      <button
                        onClick={() => setSelectedDoc(doc)}
                        className="flex items-center gap-2 text-sm font-medium text-gray-900 hover:text-bk-yellow-hover hover:underline underline-offset-2 text-left group"
                      >
                        <FileText className="h-4 w-4 text-gray-400 group-hover:text-bk-yellow-hover shrink-0" />
                        {doc.file_name}
                      </button>
                    </td>
                    <td className="py-3 px-6 text-sm">
                      {(() => {
                        const authority = getAuthorityMeta(doc.authority_score);

                        return (
                          <div
                            className={`inline-flex min-w-[160px] items-center gap-2 rounded-md border px-2.5 py-1.5 ${authority.chipClassName}`}
                            title={`${authority.description} (${Math.round(doc.authority_score * 100)}%)`}
                          >
                            <span className={`h-2 w-2 shrink-0 rounded-full ${authority.dotClassName}`}></span>
                            <div className="flex min-w-0 flex-col leading-tight">
                              <span className="text-xs font-semibold">{authority.label}</span>
                              <span className="text-[11px] opacity-80">Score {Math.round(doc.authority_score * 100)}%</span>
                            </div>
                          </div>
                        );
                      })()}
                    </td>
                    <td className="py-3 px-6">
                      <Badge
                        variant={doc.source_group as any}
                        className={`rounded-md px-2.5 py-1 text-[11px] font-semibold tracking-[0.01em] ${getGroupBadgeClassName(doc.source_group)}`}
                      >
                        {formatGroupLabel(doc.source_group)}
                      </Badge>
                    </td>
                    <td className="py-3 px-6 text-sm text-gray-500 font-mono">
                      {doc.chunk_count}
                    </td>
                    <td className="py-3 px-6">
                      <div className="flex gap-2">
                        {doc.is_archived && (
                          <div title="Dit document is gearchiveerd en mogelijk verouderd." className="cursor-help flex items-center group relative">
                            <AlertTriangle className="h-4 w-4 text-red-500" />
                          </div>
                        )}
                        {doc.is_internal_note && (
                          <div title="Dit is een interne notitie voor context, geen officiële policy." className="cursor-help flex items-center group relative">
                            <Info className="h-4 w-4 text-gray-400" />
                          </div>
                        )}
                        {doc.contains_disclaimer && (
                          <div title="Bevat een disclaimer of belangrijke uitzondering." className="cursor-help flex items-center group relative">
                            <AlertTriangle className="h-4 w-4 text-amber-500" />
                          </div>
                        )}
                      </div>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </Card>

      <DocumentViewerDialog doc={selectedDoc} onClose={() => setSelectedDoc(null)} />
    </div>
  );
}
