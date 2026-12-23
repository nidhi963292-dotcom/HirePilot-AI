'use client';

import { useEffect, useState } from 'react';
import Link from 'next/link';
import {
  Briefcase,
  Sparkles,
  Bookmark,
  FileCheck,
  Bot,
  ArrowRight,
  TrendingUp,
} from 'lucide-react';
import { StatsCard } from '@/components/dashboard/StatsCard';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from '@/components/ui/card';
import { Progress } from '@/components/ui/progress';
import { Badge } from '@/components/ui/badge';
import { useAuth } from '@/hooks/useAuth';
import { useProfile } from '@/hooks/useProfile';
import { recommendationsApi, jobsApi } from '@/lib/api';
import type { Job, SavedJob } from '@/types';

export default function DashboardPage() {
  const { user } = useAuth();
  const { profile } = useProfile();
  const [topJobs, setTopJobs] = useState<Job[]>([]);
  const [savedCount, setSavedCount] = useState<number>(0);
  const [loading, setLoading] = useState<boolean>(true);

  useEffect(() => {
    async function loadData() {
      try {
        const [recsRes, savedRes] = await Promise.allSettled([
          recommendationsApi.get(3),
          jobsApi.getSaved(),
        ]);

        if (recsRes.status === 'fulfilled') {
          const jobsList = recsRes.value.data.jobs || [];
          setTopJobs(jobsList.slice(0, 3));
        }

        if (savedRes.status === 'fulfilled') {
          const list = savedRes.value.data || [];
          setSavedCount(list.length);
        }
      } catch (err) {
        console.error('Failed to load dashboard data:', err);
      } finally {
        setLoading(false);
      }
    }
    loadData();
  }, []);

  const completionPct = profile?.profile_complete
    ? 100
    : profile?.skills?.length
    ? 60
    : 20;

  return (
    <div className="space-y-8">
      {/* Welcome banner */}
      <div className="flex flex-col gap-2 md:flex-row md:items-center md:justify-between">
        <div>
          <h2 className="text-2xl font-bold tracking-tight">
            Welcome back, {user?.full_name?.split(' ')[0] || 'Candidate'} 👋
          </h2>
          <p className="text-sm text-muted-foreground">
            Here is your daily career discovery briefing powered by semantic matching.
          </p>
        </div>
        <div className="flex gap-2">
          <Link href="/assistant">
            <Button size="sm" variant="outline">
              <Bot className="mr-1.5 h-4 w-4 text-blue-600" /> Ask AI Agent
            </Button>
          </Link>
          <Link href="/resume">
            <Button size="sm">
              <FileCheck className="mr-1.5 h-4 w-4" /> Update Resume
            </Button>
          </Link>
        </div>
      </div>

      {/* Stats Cards */}
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatsCard
          title="Indexed Opportunities"
          value="100+"
          description="Vectorized demo jobs"
          icon={Briefcase}
          badge="Live"
        />
        <StatsCard
          title="Personalized Matches"
          value={topJobs.length > 0 ? `${topJobs.length} top` : 'Active'}
          description="Multi-factor ranked"
          icon={Sparkles}
        />
        <StatsCard
          title="Saved Opportunities"
          value={savedCount}
          description="Tracking in pipeline"
          icon={Bookmark}
        />
        <StatsCard
          title="Profile Completion"
          value={`${completionPct}%`}
          description={completionPct === 100 ? 'Ready for matching' : 'Upload resume to boost'}
          icon={TrendingUp}
        />
      </div>

      {/* Main Row: Recommendations + Profile Status */}
      <div className="grid gap-6 md:grid-cols-3">
        {/* Top Recommendations (2 cols) */}
        <div className="md:col-span-2 space-y-4">
          <div className="flex items-center justify-between">
            <div>
              <h3 className="text-lg font-bold tracking-tight">Top AI Recommendations</h3>
              <p className="text-xs text-muted-foreground">
                Ranked using 0.60×Semantic + 0.25×Skills + 0.15×Preferences
              </p>
            </div>
            <Link href="/recommendations">
              <Button variant="ghost" size="sm" className="text-xs text-blue-600">
                View All <ArrowRight className="ml-1 h-3.5 w-3.5" />
              </Button>
            </Link>
          </div>

          <div className="space-y-3">
            {loading ? (
              <div className="h-44 rounded-xl border bg-card p-6 animate-pulse" />
            ) : topJobs.length === 0 ? (
              <Card>
                <CardContent className="p-8 text-center space-y-3">
                  <Sparkles className="mx-auto h-8 w-8 text-muted-foreground" />
                  <p className="text-sm font-semibold">No recommendations yet</p>
                  <p className="text-xs text-muted-foreground">
                    Upload your resume to allow the embedding engine to generate tailored recommendations.
                  </p>
                  <Link href="/resume">
                    <Button size="sm">Upload Resume</Button>
                  </Link>
                </CardContent>
              </Card>
            ) : (
              topJobs.map((job) => (
                <Card key={job.id} className="hover:shadow-sm transition-shadow">
                  <CardContent className="p-5">
                    <div className="flex items-start justify-between gap-4">
                      <div className="space-y-1">
                        <Link href={`/jobs/${job.id}`}>
                          <h4 className="font-semibold text-base hover:text-blue-600 transition-colors">
                            {job.title}
                          </h4>
                        </Link>
                        <p className="text-xs text-muted-foreground font-medium">
                          {job.company} • {job.location || 'Remote'}
                        </p>
                      </div>
                      {job.match_score !== undefined && (
                        <span className="rounded-full bg-emerald-50 px-2.5 py-1 text-xs font-bold text-emerald-700 border border-emerald-200">
                          {Math.round(job.match_score * 100)}% Match
                        </span>
                      )}
                    </div>

                    {job.required_skills && (
                      <div className="mt-3 flex flex-wrap gap-1.5">
                        {job.required_skills.slice(0, 4).map((sk) => (
                          <Badge key={sk} variant="secondary" className="text-[11px]">
                            {sk}
                          </Badge>
                        ))}
                        {job.required_skills.length > 4 && (
                          <span className="text-[11px] text-muted-foreground self-center">
                            +{job.required_skills.length - 4} more
                          </span>
                        )}
                      </div>
                    )}
                  </CardContent>
                </Card>
              ))
            )}
          </div>
        </div>

        {/* Profile Readiness & Assistant (1 col) */}
        <div className="space-y-6">
          <Card>
            <CardHeader className="pb-3">
              <CardTitle className="text-base font-bold">Profile Readiness</CardTitle>
              <CardDescription className="text-xs">
                Boost match accuracy with structured resume data
              </CardDescription>
            </CardHeader>
            <CardContent className="space-y-4">
              <div>
                <div className="flex justify-between text-xs font-semibold mb-1">
                  <span>Completion</span>
                  <span>{completionPct}%</span>
                </div>
                <Progress value={completionPct} />
              </div>

              <div className="space-y-2 text-xs">
                <div className="flex items-center justify-between">
                  <span className="text-muted-foreground">Extracted Skills:</span>
                  <span className="font-semibold">{profile?.skills?.length || 0} skills</span>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-muted-foreground">Target Role:</span>
                  <span className="font-semibold">{profile?.preferred_role || 'Not set'}</span>
                </div>
                <div className="flex items-center justify-between">
                  <span className="text-muted-foreground">Job Preference:</span>
                  <span className="font-semibold capitalize">{profile?.job_type_preference || 'Any'}</span>
                </div>
              </div>

              <Link href="/resume" className="block pt-2">
                <Button variant="outline" size="sm" className="w-full text-xs">
                  Review Extracted Profile
                </Button>
              </Link>
            </CardContent>
          </Card>

          <Card className="bg-gradient-to-br from-blue-50 to-indigo-50 border-blue-200">
            <CardContent className="p-5 space-y-3">
              <div className="flex items-center gap-2 text-blue-900 font-bold text-sm">
                <Bot className="h-4 w-4 text-blue-600" />
                <span>AI Career Assistant</span>
              </div>
              <p className="text-xs text-blue-900/80 leading-relaxed">
                Need quick answers? Ask the agent to find Python AI internships, analyze your skill gaps, or save the best matching roles.
              </p>
              <Link href="/assistant" className="block">
                <Button size="sm" className="w-full text-xs bg-blue-600 hover:bg-blue-700 text-white">
                  Start Chatting
                </Button>
              </Link>
            </CardContent>
          </Card>
        </div>
      </div>
    </div>
  );
}
