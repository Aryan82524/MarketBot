import { useState } from 'react';
import { Copy, Check, ChevronDown, ChevronUp, FileText } from 'lucide-react';
import toast from 'react-hot-toast';

export default function BriefCard({ brief, expanded: initialExpanded = false }) {
  const [expanded, setExpanded] = useState(initialExpanded);
  const [copied, setCopied] = useState(false);

  const statusClass = {
    draft: 'badge-draft',
    approved: 'badge-approved',
    published: 'badge-published',
  }[brief.status] || 'badge-draft';

  const handleCopy = async () => {
    try {
      const briefText = JSON.stringify(brief, null, 2);
      await navigator.clipboard.writeText(briefText);
      setCopied(true);
      toast.success('Brief copied to clipboard');
      setTimeout(() => setCopied(false), 2000);
    } catch {
      toast.error('Failed to copy');
    }
  };

  const outline = (() => {
    if (!brief.content_outline) return [];
    if (Array.isArray(brief.content_outline)) return brief.content_outline;
    try { return JSON.parse(brief.content_outline); } catch { return []; }
  })();

  const secondaryKws = (() => {
    if (!brief.secondary_keywords) return [];
    if (Array.isArray(brief.secondary_keywords)) return brief.secondary_keywords;
    try { return JSON.parse(brief.secondary_keywords); } catch { return []; }
  })();

  return (
    <div className="glass-card-hover overflow-hidden animate-slide-up">
      {/* Header */}
      <div
        className="p-5 cursor-pointer flex items-start justify-between gap-4"
        onClick={() => setExpanded(!expanded)}
      >
        <div className="flex-1 min-w-0">
          <div className="flex items-center gap-2.5 mb-1.5">
            <FileText size={16} className="text-brand-400 flex-shrink-0" />
            <h3 className="text-sm font-semibold text-gray-200 truncate">{brief.title}</h3>
          </div>
          <div className="flex flex-wrap items-center gap-2">
            <span className={statusClass}>{brief.status}</span>
            {brief.search_intent && (
              <span className="badge-intent capitalize">{brief.search_intent}</span>
            )}
            <span className="text-xs text-gray-500">
              {brief.word_count_target ?? 1800} words target
            </span>
          </div>
        </div>
        <div className="flex items-center gap-2 flex-shrink-0">
          <button
            onClick={(e) => { e.stopPropagation(); handleCopy(); }}
            className="p-2 rounded-lg hover:bg-white/[0.06] transition-colors text-gray-400 hover:text-gray-200"
            aria-label="Copy brief"
          >
            {copied ? <Check size={15} className="text-emerald-400" /> : <Copy size={15} />}
          </button>
          {expanded ? (
            <ChevronUp size={16} className="text-gray-500" />
          ) : (
            <ChevronDown size={16} className="text-gray-500" />
          )}
        </div>
      </div>

      {/* Expanded details */}
      {expanded && (
        <div className="px-5 pb-5 border-t border-white/[0.04] pt-4 space-y-4 animate-fade-in">
          {/* Keyword & H1 */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            <div>
              <label className="text-xs font-medium text-gray-500 uppercase tracking-wider">Target Keyword</label>
              <p className="text-sm text-gray-200 mt-1">{brief.target_keyword}</p>
            </div>
            <div>
              <label className="text-xs font-medium text-gray-500 uppercase tracking-wider">Suggested H1</label>
              <p className="text-sm text-gray-200 mt-1">{brief.suggested_h1 || '—'}</p>
            </div>
          </div>

          {/* Meta description */}
          {brief.meta_description && (
            <div>
              <label className="text-xs font-medium text-gray-500 uppercase tracking-wider">Meta Description</label>
              <p className="text-sm text-gray-300 mt-1 bg-surface-900/60 rounded-lg p-3 border border-white/[0.04]">
                {brief.meta_description}
              </p>
            </div>
          )}

          {/* Secondary keywords */}
          {secondaryKws.length > 0 && (
            <div>
              <label className="text-xs font-medium text-gray-500 uppercase tracking-wider">Secondary Keywords</label>
              <div className="flex flex-wrap gap-1.5 mt-2">
                {secondaryKws.map((kw, i) => (
                  <span key={i} className="px-2.5 py-1 text-xs bg-surface-800 rounded-lg text-gray-300 border border-white/[0.04]">
                    {kw}
                  </span>
                ))}
              </div>
            </div>
          )}

          {/* Content outline */}
          {outline.length > 0 && (
            <div>
              <label className="text-xs font-medium text-gray-500 uppercase tracking-wider">Content Outline</label>
              <div className="mt-2 space-y-2.5">
                {outline.map((section, i) => (
                  <div key={i} className="bg-surface-900/40 rounded-xl p-3.5 border border-white/[0.03]">
                    <h4 className="text-sm font-semibold text-brand-400 mb-1.5">{section.section}</h4>
                    <ul className="space-y-1">
                      {(section.talking_points || []).map((point, j) => (
                        <li key={j} className="text-xs text-gray-400 flex gap-2">
                          <span className="text-brand-500 mt-0.5">•</span>
                          {point}
                        </li>
                      ))}
                    </ul>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* CTA & Tone */}
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {brief.cta && (
              <div>
                <label className="text-xs font-medium text-gray-500 uppercase tracking-wider">CTA</label>
                <p className="text-sm text-gray-300 mt-1">{brief.cta}</p>
              </div>
            )}
            {brief.tone && (
              <div>
                <label className="text-xs font-medium text-gray-500 uppercase tracking-wider">Tone</label>
                <p className="text-sm text-gray-300 mt-1 capitalize">{brief.tone}</p>
              </div>
            )}
          </div>

          {/* Date */}
          <div className="pt-2 border-t border-white/[0.04]">
            <span className="text-xs text-gray-500">
              Created {new Date(brief.created_at).toLocaleDateString('en-US', {
                year: 'numeric', month: 'short', day: 'numeric', hour: '2-digit', minute: '2-digit',
              })}
            </span>
          </div>
        </div>
      )}
    </div>
  );
}
