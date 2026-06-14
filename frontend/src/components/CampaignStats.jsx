import { TrendingUp, TrendingDown, Minus } from 'lucide-react';

export default function CampaignStats({ stats, isLoading }) {
  if (isLoading) {
    return (
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {[...Array(4)].map((_, i) => (
          <div key={i} className="glass-card p-5 stat-glow">
            <div className="skeleton h-4 w-24 mb-3" />
            <div className="skeleton h-8 w-16 mb-2" />
            <div className="skeleton h-3 w-20" />
          </div>
        ))}
      </div>
    );
  }

  const cards = [
    {
      label: 'Total Keywords',
      value: stats?.totalKeywords ?? 0,
      icon: '🔑',
      color: 'from-blue-500 to-cyan-500',
      bgGlow: 'shadow-blue-500/10',
    },
    {
      label: 'Briefs This Week',
      value: stats?.briefsThisWeek ?? 0,
      icon: '📝',
      color: 'from-emerald-500 to-green-500',
      bgGlow: 'shadow-emerald-500/10',
    },
    {
      label: 'Reports Sent',
      value: stats?.reportsSent ?? 0,
      icon: '📊',
      color: 'from-purple-500 to-pink-500',
      bgGlow: 'shadow-purple-500/10',
    },
    {
      label: 'Top Keyword',
      value: stats?.topKeyword ?? '—',
      icon: '🏆',
      color: 'from-amber-500 to-orange-500',
      bgGlow: 'shadow-amber-500/10',
      isText: true,
    },
  ];

  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
      {cards.map((card, idx) => (
        <div
          key={idx}
          className={`glass-card-hover p-5 stat-glow ${card.bgGlow} animate-slide-up`}
          style={{ animationDelay: `${idx * 80}ms` }}
        >
          <div className="flex items-center justify-between mb-3">
            <span className="text-xs font-medium text-gray-400 uppercase tracking-wider">
              {card.label}
            </span>
            <span className="text-lg">{card.icon}</span>
          </div>
          <div className={`text-2xl font-bold ${card.isText ? 'text-sm' : ''}`}>
            <span className={`bg-clip-text text-transparent bg-gradient-to-r ${card.color}`}>
              {card.isText ? (
                <span className="text-base font-semibold truncate block max-w-[160px]">{card.value}</span>
              ) : (
                card.value.toLocaleString()
              )}
            </span>
          </div>
        </div>
      ))}
    </div>
  );
}
