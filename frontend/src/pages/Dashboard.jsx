import { useQuery } from '@tanstack/react-query';
import { listKeywords, listBriefs, listReports } from '../api/client';
import CampaignStats from '../components/CampaignStats';
import KeywordTable from '../components/KeywordTable';
import { Activity, ArrowRight } from 'lucide-react';
import { Link } from 'react-router-dom';

export default function Dashboard() {
  const keywordsQuery = useQuery({
    queryKey: ['keywords', { limit: 10 }],
    queryFn: () => listKeywords({ limit: 10 }),
  });

  const briefsQuery = useQuery({
    queryKey: ['briefs', { limit: 5 }],
    queryFn: () => listBriefs({ limit: 5 }),
  });

  const reportsQuery = useQuery({
    queryKey: ['reports', { limit: 5 }],
    queryFn: () => listReports({ limit: 5 }),
  });

  const isLoading = keywordsQuery.isLoading || briefsQuery.isLoading || reportsQuery.isLoading;

  const stats = {
    totalKeywords: keywordsQuery.data?.total ?? 0,
    briefsThisWeek: briefsQuery.data?.total ?? 0,
    reportsSent: reportsQuery.data?.total ?? 0,
    topKeyword: keywordsQuery.data?.data?.[0]?.keyword ?? '—',
  };

  const recentBriefs = briefsQuery.data?.data ?? [];

  return (
    <div className="space-y-6 animate-fade-in">
      {/* Page header */}
      <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold text-gray-100">Dashboard</h1>
          <p className="text-sm text-gray-500 mt-0.5">Overview of your AI marketing campaigns</p>
        </div>
        <div className="flex items-center gap-2 text-xs text-gray-500">
          <div className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse-soft" />
          Auto-refreshing every 30s
        </div>
      </div>

      {/* Stats cards */}
      <CampaignStats stats={stats} isLoading={isLoading} />

      {/* Content grid */}
      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Keywords table — 2 cols */}
        <div className="lg:col-span-2">
          <KeywordTable
            keywords={keywordsQuery.data?.data ?? []}
            isLoading={keywordsQuery.isLoading}
          />
        </div>

        {/* Activity feed — 1 col */}
        <div className="glass-card p-5">
          <div className="flex items-center justify-between mb-4">
            <div className="flex items-center gap-2">
              <Activity size={16} className="text-brand-400" />
              <h3 className="text-sm font-semibold text-gray-200">Recent Activity</h3>
            </div>
            <Link to="/briefs" className="text-xs text-brand-400 hover:text-brand-300 flex items-center gap-1 transition-colors">
              View all <ArrowRight size={12} />
            </Link>
          </div>

          {isLoading ? (
            <div className="space-y-3">
              {[...Array(4)].map((_, i) => (
                <div key={i} className="flex gap-3">
                  <div className="skeleton w-8 h-8 rounded-lg flex-shrink-0" />
                  <div className="flex-1">
                    <div className="skeleton h-3.5 w-3/4 mb-1.5" />
                    <div className="skeleton h-3 w-1/2" />
                  </div>
                </div>
              ))}
            </div>
          ) : recentBriefs.length === 0 ? (
            <div className="text-center py-8">
              <div className="text-3xl mb-2">📭</div>
              <p className="text-sm text-gray-500">No recent activity</p>
            </div>
          ) : (
            <div className="space-y-3">
              {recentBriefs.map((brief, idx) => {
                const statusIcon = {
                  draft: '📝',
                  approved: '✅',
                  published: '🚀',
                }[brief.status] || '📄';

                return (
                  <div
                    key={brief.id || idx}
                    className="flex gap-3 p-2.5 rounded-xl hover:bg-white/[0.02] transition-colors"
                  >
                    <div className="w-8 h-8 rounded-lg bg-surface-800 flex items-center justify-center text-sm flex-shrink-0">
                      {statusIcon}
                    </div>
                    <div className="flex-1 min-w-0">
                      <p className="text-xs font-medium text-gray-300 truncate">
                        {brief.title}
                      </p>
                      <p className="text-[11px] text-gray-500 mt-0.5">
                        {brief.target_keyword} • {new Date(brief.created_at).toLocaleDateString()}
                      </p>
                    </div>
                    <span className={`self-start ${
                      brief.status === 'draft' ? 'badge-draft' :
                      brief.status === 'approved' ? 'badge-approved' : 'badge-published'
                    }`}>
                      {brief.status}
                    </span>
                  </div>
                );
              })}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
