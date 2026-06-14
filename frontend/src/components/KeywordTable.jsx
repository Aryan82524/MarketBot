import { Search, ArrowUpDown, Filter } from 'lucide-react';

export default function KeywordTable({ keywords, isLoading }) {
  if (isLoading) {
    return (
      <div className="glass-card p-6">
        <div className="skeleton h-5 w-40 mb-4" />
        <div className="space-y-3">
          {[...Array(5)].map((_, i) => (
            <div key={i} className="flex gap-4">
              <div className="skeleton h-4 flex-1" />
              <div className="skeleton h-4 w-24" />
              <div className="skeleton h-4 w-16" />
              <div className="skeleton h-4 w-12" />
            </div>
          ))}
        </div>
      </div>
    );
  }

  if (!keywords || keywords.length === 0) {
    return (
      <div className="glass-card p-10 text-center">
        <div className="text-4xl mb-3">🔍</div>
        <h3 className="text-lg font-semibold text-gray-300 mb-1">No keywords yet</h3>
        <p className="text-sm text-gray-500">
          Trigger a keyword research to start populating this table.
        </p>
      </div>
    );
  }

  const getDifficultyColor = (score) => {
    if (score <= 3) return 'text-emerald-400';
    if (score <= 6) return 'text-amber-400';
    return 'text-red-400';
  };

  const getDifficultyBar = (score) => {
    const width = (score / 10) * 100;
    let gradient = 'from-emerald-500 to-emerald-400';
    if (score > 3 && score <= 6) gradient = 'from-amber-500 to-amber-400';
    if (score > 6) gradient = 'from-red-500 to-red-400';

    return (
      <div className="flex items-center gap-2">
        <div className="w-16 h-1.5 rounded-full bg-surface-800 overflow-hidden">
          <div
            className={`h-full rounded-full bg-gradient-to-r ${gradient} transition-all duration-500`}
            style={{ width: `${width}%` }}
          />
        </div>
        <span className={`text-xs font-mono ${getDifficultyColor(score)}`}>
          {score?.toFixed(1) ?? '—'}
        </span>
      </div>
    );
  };

  return (
    <div className="glass-card overflow-hidden">
      <div className="p-5 border-b border-white/[0.06]">
        <h3 className="text-base font-semibold text-gray-200">Keywords</h3>
      </div>
      <div className="overflow-x-auto">
        <table className="w-full">
          <thead>
            <tr className="border-b border-white/[0.04]">
              <th className="text-left px-5 py-3 text-xs font-medium text-gray-500 uppercase tracking-wider">Keyword</th>
              <th className="text-left px-5 py-3 text-xs font-medium text-gray-500 uppercase tracking-wider">Intent</th>
              <th className="text-left px-5 py-3 text-xs font-medium text-gray-500 uppercase tracking-wider">Difficulty</th>
              <th className="text-left px-5 py-3 text-xs font-medium text-gray-500 uppercase tracking-wider">Status</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-white/[0.03]">
            {keywords.map((kw, idx) => (
              <tr
                key={kw.id || idx}
                className="hover:bg-white/[0.02] transition-colors duration-150"
              >
                <td className="px-5 py-3.5">
                  <span className="text-sm font-medium text-gray-200">{kw.keyword}</span>
                </td>
                <td className="px-5 py-3.5">
                  <span className="badge-intent capitalize">{kw.search_intent || '—'}</span>
                </td>
                <td className="px-5 py-3.5">
                  {getDifficultyBar(kw.difficulty_score)}
                </td>
                <td className="px-5 py-3.5">
                  {kw.recommended ? (
                    <span className="badge-approved">✓ Recommended</span>
                  ) : (
                    <span className="badge bg-gray-500/10 text-gray-400 border border-gray-500/20">Skip</span>
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
