'use client';

import Link from 'next/link';
import { Bookmark, MapPin, Building, Briefcase, ExternalLink } from 'lucide-react';
import { Card, CardContent } from '@/components/ui/card';
import { Button } from '@/components/ui/button';
import { Badge } from '@/components/ui/badge';
import type { Job } from '@/types';

interface JobCardProps {
  job: Job;
  isSaved?: boolean;
  onSave?: (jobId: string) => void;
  onUnsave?: (jobId: string) => void;
}

export function JobCard({ job, isSaved = false, onSave, onUnsave }: JobCardProps) {
  const score = job.match_score !== undefined ? Math.round(job.match_score * 100) : null;

  return (
    <Card className="hover:shadow-md transition-shadow">
      <CardContent className="p-6">
        <div className="flex items-start justify-between gap-4">
          <div className="space-y-1.5 flex-1">
            <div className="flex items-center gap-2 flex-wrap">
              <Link href={`/jobs/${job.id}`}>
                <h3 className="text-lg font-bold hover:text-blue-600 transition-colors">
                  {job.title}
                </h3>
              </Link>
              {job.is_demo && (
                <Badge variant="outline" className="text-[10px] text-muted-foreground">
                  Demo
                </Badge>
              )}
            </div>

            <div className="flex flex-wrap items-center gap-x-4 gap-y-1 text-xs text-muted-foreground font-medium">
              <span className="flex items-center gap-1">
                <Building className="h-3.5 w-3.5" /> {job.company}
              </span>
              <span className="flex items-center gap-1">
                <MapPin className="h-3.5 w-3.5" /> {job.location || 'Remote'}
              </span>
              <span className="flex items-center gap-1 capitalize">
                <Briefcase className="h-3.5 w-3.5" /> {job.employment_type || 'Full-time'}
              </span>
              {job.salary_range && (
                <span className="font-semibold text-foreground">
                  {job.salary_range}
                </span>
              )}
            </div>
          </div>

          <div className="flex items-center gap-3 shrink-0">
            {score !== null && (
              <div
                className={`rounded-full px-3 py-1 text-xs font-bold border ${
                  score >= 80
                    ? 'bg-emerald-50 text-emerald-800 border-emerald-200'
                    : score >= 60
                    ? 'bg-amber-50 text-amber-800 border-amber-200'
                    : 'bg-slate-50 text-slate-800 border-slate-200'
                }`}
              >
                {score}% Fit
              </div>
            )}

            <Button
              variant="ghost"
              size="icon"
              onClick={() => {
                if (isSaved && onUnsave) onUnsave(job.id);
                else if (!isSaved && onSave) onSave(job.id);
              }}
              title={isSaved ? 'Remove from saved' : 'Save job'}
              className={isSaved ? 'text-blue-600' : 'text-muted-foreground hover:text-foreground'}
            >
              <Bookmark className={`h-4 w-4 ${isSaved ? 'fill-blue-600' : ''}`} />
            </Button>
          </div>
        </div>

        {/* Excerpt */}
        {job.description && (
          <p className="mt-3 text-xs text-muted-foreground line-clamp-2 leading-relaxed">
            {job.description}
          </p>
        )}

        {/* Required skills */}
        {job.required_skills && job.required_skills.length > 0 && (
          <div className="mt-4 flex flex-wrap gap-1.5 items-center">
            {job.required_skills.slice(0, 5).map((sk) => (
              <Badge key={sk} variant="secondary" className="text-xs">
                {sk}
              </Badge>
            ))}
            {job.required_skills.length > 5 && (
              <span className="text-[11px] text-muted-foreground">
                +{job.required_skills.length - 5} more
              </span>
            )}
          </div>
        )}

        {/* Card Footer Actions */}
        <div className="mt-5 flex items-center justify-between border-t pt-4">
          <Link href={`/jobs/${job.id}`}>
            <Button variant="outline" size="sm" className="text-xs">
              View Details
            </Button>
          </Link>

          {job.application_url && (
            <a href={job.application_url} target="_blank" rel="noopener noreferrer">
              <Button size="sm" variant="ghost" className="text-xs text-blue-600 gap-1">
                Apply <ExternalLink className="h-3 w-3" />
              </Button>
            </a>
          )}
        </div>
      </CardContent>
    </Card>
  );
}
