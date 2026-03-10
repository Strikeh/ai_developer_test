import { Card } from '@/components/ui/Card';
import { Badge } from '@/components/ui/Badge';
import { Settings as SettingsIcon, Sliders, Database, Key } from 'lucide-react';

export default function SettingsPage() {
  return (
    <div className="space-y-6 max-w-3xl">
      <h1 className="text-2xl font-medium text-bk-text flex items-center gap-3">
        System Settings
      </h1>
      
      <p className="text-sm text-bk-text-muted mb-8">
        Configuration and active parameters for the RAG pipeline. Most settings are managed via <code>.env</code> and <code>config.py</code>.
      </p>

      <div className="space-y-6">
        <Card>
          <h2 className="text-lg font-medium text-gray-900 mb-4 flex items-center gap-2">
            <Sliders className="h-5 w-5 text-gray-400" />
            Model Configuration
          </h2>
          <div className="grid grid-cols-2 gap-y-4 gap-x-8 text-sm">
            <div>
              <p className="text-gray-500 mb-1">Retrieval Model</p>
              <p className="font-mono text-gray-900 bg-gray-50 inline-block px-2 py-1 rounded">text-embedding-3-small</p>
            </div>
            <div>
              <p className="text-gray-500 mb-1">Generation Model</p>
              <p className="font-mono text-gray-900 bg-gray-50 inline-block px-2 py-1 rounded">gpt-4o-mini</p>
            </div>
          </div>
        </Card>

        <Card>
          <h2 className="text-lg font-medium text-gray-900 mb-4 flex items-center gap-2">
            <Database className="h-5 w-5 text-gray-400" />
            Retrieval Parameters
          </h2>
          <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-6 text-sm">
            <div>
              <p className="text-gray-500 mb-1">Chunk Size</p>
              <p className="font-medium text-gray-900">1500 chars</p>
            </div>
            <div>
              <p className="text-gray-500 mb-1">Chunk Overlap</p>
              <p className="font-medium text-gray-900">250 chars</p>
            </div>
            <div>
              <p className="text-gray-500 mb-1">Top-k Results</p>
              <p className="font-medium text-gray-900">5 chunks</p>
            </div>
            <div>
              <p className="text-gray-500 mb-1">Semantic Weight</p>
              <p className="font-medium text-gray-900">0.55</p>
            </div>
            <div>
              <p className="text-gray-500 mb-1">Keyword Weight</p>
              <p className="font-medium text-gray-900">0.25</p>
            </div>
            <div>
              <p className="text-gray-500 mb-1">Authority Weight</p>
              <p className="font-medium text-gray-900">0.20</p>
            </div>
            <div>
              <p className="text-gray-500 mb-1">Min Confidence</p>
              <Badge variant="warning">0.30</Badge>
            </div>
          </div>
        </Card>
      </div>
    </div>
  );
}
