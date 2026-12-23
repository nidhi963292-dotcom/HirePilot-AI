'use client';

import { useEffect, useState } from 'react';
import { useParams, useRouter } from 'next/navigation';
import Link from 'next/link';
import {
  Building,
  MapPin,
  Briefcase,
  ExternalLink,
  Bookmark,
  ArrowLeft,
  CheckCircle2,
  Sparkles,
} from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { jobsApi } from '@/lib/api';
import { useJobs } from '@/hooks/useJobs';
import type { Job } from '@/types';

export default function JobDetailPage() {
  const params = useParams();
  const router = useRouter();
  const jobId = params?.id as string;
  const [job, setJob] = useState<Job | null>(null);
  const [loading, setLoading] = useState(true);
  const { saveJob, unsaveJob, savedJobIds } = useJobs();

  useEffect(() => {
    async function fetchJob() {
      if (!jobId) return;
      try {
        setLoading(true);
        const res = await jobsApi.getById(jobId);
        setJob(res.data);
      } catch (err) {
        console.error('Failed to load job:', err);
      } finally {
        setLoading(false);
      }
    }
    fetchJob();
  }, [jobId]);

  if (loading) {
    return (
      <div className="space-y-4 max-w-4xl">
        <div className="h-8 w-40 rounded bg-muted animate-pulse" />
        <div className="h-64 rounded-xl border bg-card p-6 animate-pulse" />
      </div>
    );
  }

  if (!job) {
    return (
      <div className="space-y-4">
        <Button variant="ghost" size="sm" onClick={() => router.back()}>
          <ArrowLeft className="h-4 w-4 mr-1" /> Back
        </Button>
        <p className="text-sm text-muted-foreground">Job not found.</p>
      </div>
    );
  }

  const isSaved = savedJobIds.has(job.id);

  return (
    <div className="space-y-6 max-w-4xl">
      <Button variant="ghost" size="sm" onClick={() => router.back()} className="text-xs gap-1">
        <ArrowLeft className="h-3.5 w-3.5" /> Back to opportunities
      </Button>

      {/* Main Job Header Card */}
      <Card>
        <CardContent className="p-8 space-y-6">
          <div className="flex flex-col sm:flex-row sm:items-center sm:justify-between gap-4">
            <div className="space-y-2">
              <h2 className="text-2xl font-bold tracking-tight text-foreground">{job.title}</h2>
              <div className="flex flex-wrap items-center gap-4 text-xs text-muted-foreground font-medium">
                <span className="flex items-center gap-1 font-semibold text-foreground">
                  <Building className="h-3.5 w-3.5" /> {job.company}
                </span>
                <span className="flex items-center gap-1">
                  <MapPin className="h-3.5 w-3.5" /> {job.location || 'Remote'}
                </span>
                <span className="flex items-center gap-1 capitalize">
                  <Briefcase className="h-3.5 w-3.5" /> {job.employment_type}
                </span>
              </div>
            </div>

            <div className="flex items-center gap-2">
              <Button
                variant={isSaved ? 'secondary' : 'outline'}
                size="sm"
                onClick={() => (isSaved ? unsaveJob(job.id) : saveJob(job.id))}
                className="gap-1.5"
              >
                <Bookmark className={`h-4 w-4 ${isSaved ? 'fill-blue-600 text-blue-600' : ''}`} />
                {isSaved ? 'Saved' : 'Save'}
              </Button>

              {job.application_url && (
                <a href={job.application_url} target="_blank" rel="noopener noreferrer">
                  <Button size="sm" className="gap-1.5">
                    Apply Now <ExternalLink className="h-3.5 w-3.5" />
                  </Button>
                </a>
              )}
            </div>
          </div>

          {/* Metadata badges */}
          <div className="flex flex-wrap gap-2 pt-2 border-t">
            {job.salary_range && (
              <Badge variant="secondary" className="text-xs">
                Salary: {job.salary_range}
              </Badge>
            )}
            {job.experience_required && (
              <Badge variant="outline" className="text-xs">
                Exp: {job.experience_required}
              </Badge>
            )}
            <Badge variant="outline" className="text-xs">
              Source: {job.source || 'demo'}
            </Badge>
          </div>
        </CardContent>
      </Card>

      {/* Required Skills */}
      {job.required_skills && job.required_skills.length > 0 && (
        <Card>
          <CardHeader className="pb-3">
            <CardTitle className="text-base font-bold">Required Skills & Technologies</CardTitle>
          </CardHeader>
          <CardContent>
            <div className="flex flex-wrap gap-2">
              {job.required_skills.map((sk) => (
                <Badge key={sk} variant="secondary" className="text-xs py-1 px-3">
                  {sk}
                </Badge>
              ))}
            </div>
          </CardContent>
        </Card>
      )}

      {/* Job Description */}
      <Card>
        <CardHeader className="pb-3">
          <CardTitle className="text-base font-bold">About the Role</CardTitle>
        </CardHeader>
        <CardContent>
          <div className="text-sm text-foreground/90 leading-relaxed whitespace-pre-wrap">
            {job.description}
          </div>
        </CardContent>
      </Card>

      {/* Action footer */}
      <div className="flex justify-between items-center pt-2">
        <Link href="/skill-gap">
          <Button variant="outline" size="sm" className="gap-1.5 text-xs">
            <Sparkles className="h-3.5 w-3.5 text-blue-600" /> Analyze Skill Gap for this Job
          </Button>
        </Link>
        {job.application_url && (
          <a href={job.application_url} target="_blank" rel="noopener noreferrer">
            <Button size="sm" className="gap-1.5 text-xs">
              Apply on Company Portal <ExternalLink className="h-3.5 w-3.5" />
            </Button>
          </a>
        )}
      </div>
    </div>
  );
}
