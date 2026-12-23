'use client';

import { useEffect, useState } from 'react';
import Link from 'next/link';
import { Bookmark, ExternalLink, Trash2 } from 'lucide-react';
import { Card, CardContent } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { Tabs, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { useJobs } from '@/hooks/useJobs';

export default function SavedJobsPage() {
  const { savedJobs, getSavedJobs, unsaveJob, updateSavedJob, loading } = useJobs();
  const [filterStatus, setFilterStatus] = useState('all');

  useEffect(() => {
    getSavedJobs();
  }, [getSavedJobs]);

  const filtered = savedJobs.filter((sj) => {
    if (filterStatus === 'all') return true;
    return sj.status === filterStatus;
  });

  return (
    <div className="space-y-8">
      <div>
        <h2 className="text-2xl font-bold tracking-tight">Saved Opportunities</h2>
        <p className="text-sm text-muted-foreground">
          Track saved applications, interview progress, and interview notes across your job search pipeline.
        </p>
      </div>

      <Tabs defaultValue="all" onValueChange={setFilterStatus}>
        <TabsList>
          <TabsTrigger value="all">All ({savedJobs.length})</TabsTrigger>
          <TabsTrigger value="saved">Saved</TabsTrigger>
          <TabsTrigger value="applied">Applied</TabsTrigger>
          <TabsTrigger value="interviewing">Interviewing</TabsTrigger>
          <TabsTrigger value="offer">Offer</TabsTrigger>
        </TabsList>
      </Tabs>

      {loading ? (
        <div className="space-y-3">
          {[1, 2, 3].map((n) => (
            <div key={n} className="h-28 rounded-xl border bg-card p-6 animate-pulse" />
          ))}
        </div>
      ) : filtered.length === 0 ? (
        <div className="rounded-xl border bg-card p-12 text-center space-y-3">
          <Bookmark className="mx-auto h-8 w-8 text-muted-foreground" />
          <h4 className="font-semibold text-base">No saved jobs found</h4>
          <p className="text-xs text-muted-foreground max-w-sm mx-auto">
            Bookmark opportunities from Search or Recommendations to track them here.
          </p>
          <Link href="/search">
            <Button size="sm">Search Jobs</Button>
          </Link>
        </div>
      ) : (
        <div className="space-y-3">
          {filtered.map((sj) => {
            const job = sj.job;
            if (!job) return null;
            return (
              <Card key={sj.id} className="hover:shadow-sm transition-shadow">
                <CardContent className="p-5 flex flex-col sm:flex-row items-start sm:items-center justify-between gap-4">
                  <div className="space-y-1 flex-1">
                    <div className="flex items-center gap-2">
                      <Link href={`/jobs/${job.id}`}>
                        <h4 className="font-bold text-base hover:text-blue-600 transition-colors">
                          {job.title}
                        </h4>
                      </Link>
                      <Badge variant="outline" className="text-[11px] capitalize">
                        {sj.status}
                      </Badge>
                    </div>
                    <p className="text-xs text-muted-foreground">
                      {job.company} • {job.location || 'Remote'} • {job.employment_type}
                    </p>
                  </div>

                  <div className="flex items-center gap-3">
                    <select
                      value={sj.status}
                      onChange={(e) => updateSavedJob(sj.id, { status: e.target.value })}
                      className="text-xs rounded-md border border-input bg-background px-2 py-1.5 focus:outline-none"
                    >
                      <option value="saved">Saved</option>
                      <option value="applied">Applied</option>
                      <option value="interviewing">Interviewing</option>
                      <option value="rejected">Rejected</option>
                      <option value="offer">Offer</option>
                    </select>

                    {job.application_url && (
                      <a href={job.application_url} target="_blank" rel="noopener noreferrer">
                        <Button size="sm" variant="ghost" className="text-xs gap-1">
                          Apply <ExternalLink className="h-3 w-3" />
                        </Button>
                      </a>
                    )}

                    <Button
                      variant="ghost"
                      size="icon"
                      onClick={() => unsaveJob(job.id)}
                      className="text-muted-foreground hover:text-destructive"
                      title="Remove"
                    >
                      <Trash2 className="h-4 w-4" />
                    </Button>
                  </div>
                </CardContent>
              </Card>
            );
          })}
        </div>
      )}
    </div>
  );
}
