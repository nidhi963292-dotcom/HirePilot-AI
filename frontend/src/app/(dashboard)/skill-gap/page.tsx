'use client';

import { useState, useEffect } from 'react';
import { Target, CheckCircle2, XCircle, BookOpen, Clock, Loader2 } from 'lucide-react';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import { jobsApi, recommendationsApi } from '@/lib/api';
import { useProfile } from '@/hooks/useProfile';
import type { Job } from '@/types';

export default function SkillGapPage() {
  const { profile } = useProfile();
  const [jobs, setJobs] = useState<Job[]>([]);
  const [selectedJob, setSelectedJob] = useState<Job | null>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    async function loadJobs() {
      try {
        const res = await recommendationsApi.get(10);
        const list = res.data.jobs || [];
        setJobs(list);
        if (list.length > 0) {
          setSelectedJob(list[0]);
        }
      } catch (e) {
        console.error(e);
      } finally {
        setLoading(false);
      }
    }
    loadJobs();
  }, []);

  const candidateSkills = new Set(
    (profile?.skills || []).map((s: any) =>
      typeof s === 'string' ? s.toLowerCase().trim() : s?.name?.toLowerCase().trim()
    )
  );

  const requiredSkills = selectedJob?.required_skills || [];
  const matching = requiredSkills.filter((sk) => candidateSkills.has(sk.toLowerCase().trim()));
  const missing = requiredSkills.filter((sk) => !candidateSkills.has(sk.toLowerCase().trim()));
  const matchPct = requiredSkills.length > 0 ? Math.round((matching.length / requiredSkills.length) * 100) : 100;

  return (
    <div className="space-y-8">
      <div>
        <h2 className="text-2xl font-bold tracking-tight">Skill Gap Analyzer</h2>
        <p className="text-sm text-muted-foreground">
          Deterministic skill set comparison with structured learning roadmaps to qualify for target roles.
        </p>
      </div>

      {/* Target Job Selector */}
      <Card>
        <CardHeader className="pb-3">
          <CardTitle className="text-base font-bold">Select Target Role</CardTitle>
          <CardDescription className="text-xs">
            Choose a job to compare against your candidate skill profile
          </CardDescription>
        </CardHeader>
        <CardContent>
          {loading ? (
            <div className="h-10 rounded border bg-muted/40 animate-pulse" />
          ) : (
            <div className="flex flex-wrap gap-2">
              {jobs.map((job) => (
                <Button
                  key={job.id}
                  size="sm"
                  variant={selectedJob?.id === job.id ? 'default' : 'outline'}
                  onClick={() => setSelectedJob(job)}
                  className="text-xs"
                >
                  {job.title} ({job.company})
                </Button>
              ))}
            </div>
          )}
        </CardContent>
      </Card>

      {/* Comparison Grid */}
      {selectedJob && (
        <div className="grid gap-6 md:grid-cols-2">
          {/* Overlap Stats */}
          <Card>
            <CardHeader>
              <CardTitle className="text-base font-bold">Skill Compatibility: {matchPct}%</CardTitle>
              <CardDescription className="text-xs">
                {matching.length} of {requiredSkills.length} required skills satisfied
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-6">
              {/* Matching skills */}
              <div className="space-y-2">
                <span className="flex items-center gap-1.5 text-xs font-bold text-emerald-700">
                  <CheckCircle2 className="h-4 w-4 text-emerald-600" /> Matching Qualifications ({matching.length})
                </span>
                <div className="flex flex-wrap gap-1.5">
                  {matching.length > 0 ? (
                    matching.map((sk) => (
                      <Badge key={sk} variant="success" className="text-xs">
                        {sk}
                      </Badge>
                    ))
                  ) : (
                    <p className="text-xs text-muted-foreground">No overlapping skills yet.</p>
                  )}
                </div>
              </div>

              {/* Missing skills */}
              <div className="space-y-2">
                <span className="flex items-center gap-1.5 text-xs font-bold text-destructive">
                  <XCircle className="h-4 w-4" /> Missing Requirements ({missing.length})
                </span>
                <div className="flex flex-wrap gap-1.5">
                  {missing.length > 0 ? (
                    missing.map((sk) => (
                      <Badge key={sk} variant="destructive" className="text-xs">
                        {sk}
                      </Badge>
                    ))
                  ) : (
                    <p className="text-xs text-emerald-600 font-medium">
                      You meet 100% of required skills for this role!
                    </p>
                  )}
                </div>
              </div>
            </CardContent>
          </Card>

          {/* Learning Roadmap */}
          <Card>
            <CardHeader>
              <CardTitle className="text-base font-bold flex items-center gap-2">
                <BookOpen className="h-4 w-4 text-blue-600" />
                <span>Recommended Learning Roadmap</span>
              </CardTitle>
              <CardDescription className="text-xs">
                Actionable roadmap to bridge missing requirements
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-3">
              {missing.length === 0 ? (
                <p className="text-xs text-muted-foreground">No gaps detected for this role.</p>
              ) : (
                missing.map((sk, idx) => (
                  <div key={sk} className="rounded-lg border p-3 text-xs space-y-1 bg-muted/20">
                    <div className="flex items-center justify-between">
                      <span className="font-bold text-foreground">
                        Step {idx + 1}: Master {sk}
                      </span>
                      <span className="flex items-center gap-1 text-[11px] text-muted-foreground">
                        <Clock className="h-3 w-3" /> ~2 weeks
                      </span>
                    </div>
                    <p className="text-muted-foreground">
                      Focus on hands-on project implementation covering core {sk} design patterns.
                    </p>
                  </div>
                ))
              )}
            </CardContent>
          </Card>
        </div>
      )}
    </div>
  );
}
