export function MatchScore({ score }: { score: number }) {
  const pct = Math.round(score * 100);
  const color =
    pct >= 80 ? 'text-emerald-600 border-emerald-500' : pct >= 60 ? 'text-amber-600 border-amber-500' : 'text-slate-600 border-slate-400';

  return (
    <div className={`flex h-12 w-12 items-center justify-center rounded-full border-2 font-bold text-sm ${color}`}>
      {pct}%
    </div>
  );
}
