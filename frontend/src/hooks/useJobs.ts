'use client';

import { useState, useCallback } from 'react';
import { toast } from 'sonner';
import api from '@/lib/api';
import type { Job, SavedJob } from '@/types';

export interface JobFilters {
  location?: string;
  job_type?: string[];
  min_match_score?: number;
}

export function useJobs() {
  const [jobs, setJobs] = useState<Job[]>([]);
  const [savedJobs, setSavedJobs] = useState<SavedJob[]>([]);
  const [savedJobIds, setSavedJobIds] = useState<Set<string>>(new Set());
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [totalResults, setTotalResults] = useState(0);

  const searchJobs = useCallback(async (query: string, filters?: JobFilters) => {
    setLoading(true);
    setError(null);
    try {
      const params: Record<string, string | number | boolean> = { q: query };
      if (filters?.location) params.location = filters.location;
      if (filters?.job_type?.length) params.job_type = filters.job_type.join(',');
      if (filters?.min_match_score !== undefined) params.min_match_score = filters.min_match_score;

      const response = await api.get('/search/jobs', { params });
      setJobs(response.data.jobs ?? response.data);
      setTotalResults(response.data.total ?? response.data.length ?? 0);
    } catch (err: unknown) {
      const msg = (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail ?? 'Failed to search jobs';
      setError(msg);
      toast.error(msg);
    } finally {
      setLoading(false);
    }
  }, []);

  const saveJob = useCallback(async (jobId: string) => {
    try {
      await api.post(`/saved-jobs`, { job_id: jobId });
      setSavedJobIds((prev) => new Set([...prev, jobId]));
      toast.success('Job saved!');
    } catch (err: unknown) {
      const msg = (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail ?? 'Failed to save job';
      toast.error(msg);
    }
  }, []);

  const unsaveJob = useCallback(async (jobId: string) => {
    try {
      await api.delete(`/saved-jobs/${jobId}`);
      setSavedJobIds((prev) => {
        const next = new Set(prev);
        next.delete(jobId);
        return next;
      });
      toast.success('Job removed from saved');
    } catch (err: unknown) {
      const msg = (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail ?? 'Failed to remove job';
      toast.error(msg);
    }
  }, []);

  const getSavedJobs = useCallback(async () => {
    setLoading(true);
    setError(null);
    try {
      const response = await api.get('/saved-jobs');
      const data: SavedJob[] = response.data;
      setSavedJobs(data);
      setSavedJobIds(new Set(data.map((sj) => sj.job_id)));
      return data;
    } catch (err: unknown) {
      const msg = (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail ?? 'Failed to load saved jobs';
      setError(msg);
      toast.error(msg);
      return [];
    } finally {
      setLoading(false);
    }
  }, []);

  const updateSavedJob = useCallback(async (savedJobId: string, updates: { status?: string; notes?: string }) => {
    try {
      const response = await api.put(`/saved-jobs/${savedJobId}`, updates);
      setSavedJobs((prev) =>
        prev.map((sj) => (sj.id === savedJobId ? { ...sj, ...response.data } : sj))
      );
      toast.success('Updated!');
    } catch (err: unknown) {
      const msg = (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail ?? 'Failed to update';
      toast.error(msg);
    }
  }, []);

  return {
    jobs,
    savedJobs,
    savedJobIds,
    loading,
    error,
    totalResults,
    searchJobs,
    saveJob,
    unsaveJob,
    getSavedJobs,
    updateSavedJob,
  };
}
