'use client';

import { useState, useEffect, useCallback } from 'react';
import { toast } from 'sonner';
import { profileApi } from '@/lib/api';
import type { CandidateProfile } from '@/types';

export function useProfile() {
  const [profile, setProfile] = useState<CandidateProfile | null>(null);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const fetchProfile = useCallback(async () => {
    try {
      setLoading(true);
      const res = await profileApi.get();
      setProfile(res.data);
      setError(null);
    } catch (err: unknown) {
      const msg =
        (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail ??
        'Failed to load profile';
      setError(msg);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    fetchProfile();
  }, [fetchProfile]);

  const updateProfile = async (data: Record<string, unknown>) => {
    try {
      setLoading(true);
      const res = await profileApi.update(data);
      setProfile(res.data);
      toast.success('Profile updated successfully!');
      return res.data;
    } catch (err: unknown) {
      const msg =
        (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail ??
        'Failed to update profile';
      toast.error(msg);
      throw err;
    } finally {
      setLoading(false);
    }
  };

  const uploadResume = async (file: File) => {
    try {
      setUploading(true);
      const res = await profileApi.uploadResume(file);
      setProfile(res.data);
      toast.success('Resume parsed and profile updated!');
      return res.data;
    } catch (err: unknown) {
      const msg =
        (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail ??
        'Failed to parse resume';
      toast.error(msg);
      throw err;
    } finally {
      setUploading(false);
    }
  };

  return {
    profile,
    loading,
    uploading,
    error,
    refreshProfile: fetchProfile,
    updateProfile,
    uploadResume,
  };
}
