'use client';

import { useEffect, useState } from 'react';
import { Sparkles, RefreshCw, Info } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Card, CardContent } from '@/components/ui/card';
import { JobCard } from '@/components/jobs/JobCard';
import { recommendationsApi } from '@/lib/api';
import { useJobs } from '@/hooks/useJobs';
import type { Job } from '@/types';

export default function RecommendationsPage() {
  const [jobs, setJobs] = useState<Job[]>([]);
  const [loading, setLoading] = useState(true);
  const { saveJob, unsaveJob, savedJobIds } = useJobs();

  const fetchRecommendations = async () => {
    try {
      setLoading(true);
      const res = await recommendationsApi.get(15);
      setJobs(res.data.jobs || []);
    } catch (err) {
      console.error('Failed to load recommendations:', err);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    fetchRecommendations();
  }, []);

  return (
    <div className="space-y-8">
      <div className="flex flex-col gap-2 sm:flex-row sm:items-center sm:justify-between">
        <div>
          <h2 className="text-2xl font-bold tracking-tight">Personalized Recommendations</h2>
          <p className="text-sm text-muted-foreground">
            Ranked opportunities computed from your profile vector, skill overlap, and location preferences.
          </p>
        </div>
        <Button
          variant="outline"
          size="sm"
          onClick={fetchRecommendations}
          disabled={loading}
          className="gap-1.5"
        >
          <RefreshCw className={`h-4 w-4 ${loading ? 'animate-spin' : ''}`} /> Refresh
        </Button>
      </div>

      {/* Formula Explainer Banner */}
      <Card className="bg-gradient-to-r from-blue-50/50 via-indigo-50/30 to-purple-50/50 border-blue-200">
        <CardContent className="p-4 flex items-start gap-3 text-xs text-blue-950">
          <Info className="h-4 w-4 text-blue-600 mt-0.5 shrink-0" />
          <div className="space-y-1">
            <p className="font-semibold">Deterministic Weighted Ranking Formula</p>
            <p className="text-blue-900/80">
              Final Score = <strong>0.60 × Semantic Similarity</strong> + <strong>0.25 × Skill Compatibility</strong> + <strong>0.15 × Location/Type Preference</strong>. Scores indicate relevance fit, not guarantees of hiring.
            </p>
          </div>
        </CardContent>
      </Card>

      {/* Jobs Grid */}
      {loading ? (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {[1, 2, 3, 4, 5, 6].map((n) => (
            <div key={n} className="h-48 rounded-xl border bg-card p-6 animate-pulse" />
          ))}
        </div>
      ) : jobs.length === 0 ? (
        <div className="rounded-xl border bg-card p-12 text-center space-y-3">
          <Sparkles className="mx-auto h-8 w-8 text-muted-foreground" />
          <h4 className="font-semibold text-base">No recommendations available yet</h4>
          <p className="text-xs text-muted-foreground max-w-sm mx-auto">
            Upload your resume so the ranking engine can calculate compatibility with live opportunities.
          </p>
        </div>
      ) : (
        <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
          {jobs.map((job) => (
            <JobCard
              key={job.id}
              job={job}
              isSaved={savedJobIds.has(job.id)}
              onSave={saveJob}
              onUnsave={unsaveJob}
            />
          ))}
        </div>
      )}
    </div>
  );
}
