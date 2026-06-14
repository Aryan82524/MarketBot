import { useQuery } from '@tanstack/react-query';
import { listReports } from '../api/client';
import { BarChart3, Download, Calendar, Send, Mail } from 'lucide-react';
import toast from 'react-hot-toast';

export default function Reports() {
  const { data, isLoading, error } = useQuery({
    queryKey: ['reports'],
    queryFn: () => listReports({ limit: 20 }),
  });

  const reports = data?.data ?? [];
  const total = data?.total ?? 0;

  const handleDownloadJSON = (report) => {
    try {
      const blob = new Blob([JSON.stringify(report.report_json || report, null, 2)], {
        type: 'application/json',
      });
      const url = URL.createObjectURL(blob);
      const a = document.createElement('a');
      a.href = url;
      a.download = `marketbot-report-${new Date(report.created_at).toISOString().split('T')[0]}.json`;
      document.body.appendChild(a);
      a.click();
      document.body.removeChild(a);
      URL.revokeObjectURL(url);
      toast.success('Report downloaded');
    } catch {
      toast.error('Download failed');
    }
  };

  return (
    <div className="space-y-6 animate-fade-in">
      {/* Header */}
      <div>
        <h1 className="text-2xl font-bold text-gray-100 flex items-center gap-2">
          <BarChart3 size={24} className="text-brand-400" />
          Campaign Reports
        </h1>
        <p className="text-sm text-gray-500 mt-0.5">
          {total} report{total !== 1 ? 's' : ''} generated
        </p>
      </div>

      {/* Content */}
      {isLoading ? (
        <div className="space-y-4">
          {[...Array(3)].map((_, i) => (
            <div key={i} className="glass-card p-6">
              <div className="flex items-start justify-between">
                <div className="flex-1">
                  <div className="skeleton h-5 w-3/4 mb-3" />
                  <div className="skeleton h-4 w-1/2 mb-2" />
                  <div className="skeleton h-3 w-2/3" />
                </div>
                <div className="skeleton w-10 h-10 rounded-xl" />
              </div>
            </div>
          ))}
        </div>
      ) : error ? (
        <div className="glass-card p-10 text-center">
          <div className="text-4xl mb-3">⚠️</div>
          <h3 className="text-lg font-semibold text-red-400 mb-1">Failed to load reports</h3>
          <p className="text-sm text-gray-500">{error.message}</p>
        </div>
      ) : reports.length === 0 ? (
        <div className="glass-card p-14 text-center">
          <div className="text-5xl mb-4">📊</div>
          <h3 className="text-xl font-semibold text-gray-300 mb-2">No reports yet</h3>
          <p className="text-sm text-gray-500 max-w-sm mx-auto">
            Campaign reports are generated weekly. Trigger one manually via the API or wait for the N8N automation.
          </p>
        </div>
      ) : (
        <div className="space-y-4">
          {reports.map((report, idx) => (
            <div
              key={report.id || idx}
              className="glass-card-hover p-6 animate-slide-up"
              style={{ animationDelay: `${idx * 60}ms` }}
            >
              <div className="flex flex-col md:flex-row md:items-start justify-between gap-4">
                {/* Left: report info */}
                <div className="flex-1">
                  <h3 className="text-base font-semibold text-gray-200 mb-2">{report.title}</h3>

                  <div className="flex flex-wrap items-center gap-3 mb-3">
                    <span className="flex items-center gap-1.5 text-xs text-gray-400">
                      <Calendar size={12} />
                      {new Date(report.period_start).toLocaleDateString('en-US', { month: 'short', day: 'numeric' })}
                      {' — '}
                      {new Date(report.period_end).toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' })}
                    </span>
                    <div className="flex items-center gap-2">
                      {report.slack_sent && (
                        <span className="flex items-center gap-1 text-xs text-emerald-400">
                          <Send size={10} /> Slack
                        </span>
                      )}
                      {report.email_sent && (
                        <span className="flex items-center gap-1 text-xs text-blue-400">
                          <Mail size={10} /> Email
                        </span>
                      )}
                    </div>
                  </div>

                  {/* Stats row */}
                  <div className="flex flex-wrap gap-4 mb-3">
                    <div className="flex flex-col">
                      <span className="text-lg font-bold text-blue-400">{report.total_keywords}</span>
                      <span className="text-[10px] text-gray-500 uppercase tracking-wider">Keywords</span>
                    </div>
                    <div className="flex flex-col">
                      <span className="text-lg font-bold text-emerald-400">{report.total_briefs}</span>
                      <span className="text-[10px] text-gray-500 uppercase tracking-wider">Briefs</span>
                    </div>
                    <div className="flex flex-col">
                      <span className="text-lg font-bold text-pink-400">{report.avg_difficulty_score?.toFixed(1)}/10</span>
                      <span className="text-[10px] text-gray-500 uppercase tracking-wider">Avg Difficulty</span>
                    </div>
                  </div>

                  {/* Summary preview */}
                  {report.campaign_summary && (
                    <p className="text-xs text-gray-400 line-clamp-2 leading-relaxed">
                      {report.campaign_summary}
                    </p>
                  )}
                </div>

                {/* Right: download button */}
                <button
                  onClick={() => handleDownloadJSON(report)}
                  className="btn-secondary flex items-center gap-2 flex-shrink-0 self-start"
                  aria-label="Download report JSON"
                >
                  <Download size={14} />
                  <span className="text-xs">Download JSON</span>
                </button>
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}
