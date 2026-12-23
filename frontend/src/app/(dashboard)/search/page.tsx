'use client';

import { useState } from 'react';
import { Search, Loader2 } from 'lucide-react';
import { Input } from '@/components/ui/input';
import { Button } from '@/components/ui/button';
import { JobCard } from '@/components/jobs/JobCard';
import { JobFilters } from '@/components/jobs/JobFilters';
import { useJobs } from '@/hooks/useJobs';

export default function SearchPage() {
  const [query, setQuery] = useState('');
  const [location, setLocation] = useState('');
  const [jobType, setJobType] = useState('all');
  const { jobs, loading, searchJobs, saveJob, unsaveJob, savedJobIds } = useJobs();

  const handleSearch = (e: React.FormEvent) => {
    e.preventDefault();
    searchJobs(query || 'software engineer', {
      location: location || undefined,
      job_type: jobType !== 'all' ? [jobType] : undefined,
    });
  };

  const handleReset = () => {
    setLocation('');
    setJobType('all');
    searchJobs(query || 'software engineer');
  };

  return (
    <div className="space-y-8">
      <div>
        <h2 className="text-2xl font-bold tracking-tight">Semantic Job Search</h2>
        <p className="text-sm text-muted-foreground">
          Enter natural language queries powered by 384-dimensional vector embeddings and PostgreSQL full-text search.
        </p>
      </div>

      {/* Natural language query bar */}
      <form onSubmit={handleSearch} className="flex gap-2 max-w-3xl">
        <div className="relative flex-1">
          <Search className="absolute left-3.5 top-3 h-4 w-4 text-muted-foreground" />
          <Input
            placeholder="e.g. Python machine learning internships in Bengaluru with LLM experience"
            value={query}
            onChange={(e) => setQuery(e.target.value)}
            className="pl-10 h-11"
          />
        </div>
        <Button type="submit" size="lg" className="h-11 px-6" disabled={loading}>
          {loading ? <Loader2 className="h-4 w-4 animate-spin" /> : 'Search'}
        </Button>
      </form>

      {/* Main Grid: Filters + Results */}
      <div className="grid gap-6 md:grid-cols-4">
        {/* Sidebar Filters */}
        <div className="md:col-span-1">
          <JobFilters
            location={location}
            setLocation={setLocation}
            jobType={jobType}
            setJobType={setJobType}
            onApply={() => handleSearch({ preventDefault: () => {} } as any)}
            onReset={handleReset}
          />
        </div>

        {/* Results List */}
        <div className="md:col-span-3 space-y-4">
          <div className="flex items-center justify-between text-xs text-muted-foreground">
            <span>
              {loading
                ? 'Searching vectorized index...'
                : `Showing ${jobs.length} relevant opportunities`}
            </span>
            <span>Hybrid Cosine + FTS Fusion</span>
          </div>

          {loading ? (
            <div className="space-y-4">
              {[1, 2, 3].map((n) => (
                <div key={n} className="h-40 rounded-xl border bg-card p-6 animate-pulse" />
              ))}
            </div>
          ) : jobs.length === 0 ? (
            <div className="rounded-xl border bg-card p-12 text-center space-y-3">
              <Search className="mx-auto h-8 w-8 text-muted-foreground" />
              <h4 className="font-semibold text-base">No matching jobs found</h4>
              <p className="text-xs text-muted-foreground max-w-sm mx-auto">
                Try broadening your query, for instance: &ldquo;Python developer&rdquo; or &ldquo;Machine Learning&rdquo;.
              </p>
            </div>
          ) : (
            jobs.map((job) => (
              <JobCard
                key={job.id}
                job={job}
                isSaved={savedJobIds.has(job.id)}
                onSave={saveJob}
                onUnsave={unsaveJob}
              />
            ))
          )}
        </div>
      </div>
    </div>
  );
}
