'use client';

import { useState } from 'react';
import { useDropzone } from 'react-dropzone';
import {
  UploadCloud,
  FileText,
  CheckCircle2,
  AlertCircle,
  Loader2,
  Plus,
  Trash2,
  Save,
} from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from '@/components/ui/card';
import { Tabs, TabsContent, TabsList, TabsTrigger } from '@/components/ui/tabs';
import { Badge } from '@/components/ui/badge';
import { Input } from '@/components/ui/input';
import { Textarea } from '@/components/ui/textarea';
import { Progress } from '@/components/ui/progress';
import { useProfile } from '@/hooks/useProfile';
import { toast } from 'sonner';

export default function ResumePage() {
  const { profile, loading, uploading, uploadResume, updateProfile } = useProfile();
  const [newSkill, setNewSkill] = useState('');
  const [editableSkills, setEditableSkills] = useState<string[]>([]);
  const [summary, setSummary] = useState('');
  const [preferredRole, setPreferredRole] = useState('');
  const [location, setLocation] = useState('');
  const [initialized, setInitialized] = useState(false);

  // Sync state once profile is loaded
  if (profile && !initialized) {
    const rawSkills = Array.isArray(profile.skills)
      ? profile.skills.map((s: any) => (typeof s === 'string' ? s : s?.name || ''))
      : [];
    setEditableSkills(rawSkills.filter(Boolean));
    setSummary(profile.summary || '');
    setPreferredRole(profile.preferred_role || '');
    setLocation(profile.location || '');
    setInitialized(true);
  }

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    accept: { 'application/pdf': ['.pdf'] },
    maxFiles: 1,
    disabled: uploading,
    onDrop: async (acceptedFiles) => {
      if (acceptedFiles.length === 0) return;
      const file = acceptedFiles[0];
      try {
        const updated = await uploadResume(file);
        const upSkills = Array.isArray(updated.skills)
          ? updated.skills.map((s: any) => (typeof s === 'string' ? s : s?.name || ''))
          : [];
        setEditableSkills(upSkills.filter(Boolean));
        setSummary(updated.summary || '');
        setPreferredRole(updated.preferred_role || '');
        setLocation(updated.location || '');
      } catch (e) {
        console.error(e);
      }
    },
  });

  const handleAddSkill = () => {
    if (!newSkill.trim()) return;
    if (editableSkills.includes(newSkill.trim())) {
      toast.info('Skill already in list');
      return;
    }
    setEditableSkills([...editableSkills, newSkill.trim()]);
    setNewSkill('');
  };

  const handleRemoveSkill = (skillToRemove: string) => {
    setEditableSkills(editableSkills.filter((s) => s !== skillToRemove));
  };

  const handleSaveProfile = async () => {
    try {
      await updateProfile({
        skills: editableSkills,
        summary,
        preferred_role: preferredRole,
        location,
      });
    } catch (e) {
      console.error(e);
    }
  };

  return (
    <div className="space-y-8">
      <div>
        <h2 className="text-2xl font-bold tracking-tight">Resume Intelligence</h2>
        <p className="text-sm text-muted-foreground">
          Upload your resume in PDF format. PyMuPDF extracts raw content and Gemini structures it into typed profiles.
        </p>
      </div>

      {/* Upload Dropzone */}
      <Card>
        <CardHeader>
          <CardTitle className="text-base font-bold">Upload Resume (PDF)</CardTitle>
          <CardDescription className="text-xs">
            Supported file type: PDF (up to 10MB). No fabricated records.
          </CardDescription>
        </CardHeader>
        <CardContent>
          <div
            {...getRootProps()}
            className={`border-2 border-dashed rounded-xl p-8 text-center cursor-pointer transition-colors ${
              isDragActive
                ? 'border-blue-600 bg-blue-50/50'
                : 'border-muted-foreground/25 hover:border-blue-400 bg-muted/10'
            } ${uploading ? 'pointer-events-none opacity-60' : ''}`}
          >
            <input {...getInputProps()} />
            <div className="flex flex-col items-center justify-center space-y-3">
              <div className="h-12 w-12 rounded-full bg-blue-50 text-blue-600 flex items-center justify-center">
                {uploading ? (
                  <Loader2 className="h-6 w-6 animate-spin" />
                ) : (
                  <UploadCloud className="h-6 w-6" />
                )}
              </div>
              <div>
                <p className="text-sm font-semibold">
                  {uploading
                    ? 'Parsing resume with Gemini AI...'
                    : isDragActive
                    ? 'Drop your PDF here'
                    : 'Click or drag & drop your resume PDF here'}
                </p>
                <p className="text-xs text-muted-foreground mt-1">
                  Extracts education, skills, work experience, projects, and career targets automatically.
                </p>
              </div>
            </div>
          </div>
        </CardContent>
      </Card>

      {/* Profile Data Display & Editor */}
      <Card>
        <CardHeader className="flex flex-row items-center justify-between pb-3">
          <div>
            <CardTitle className="text-base font-bold">Structured Candidate Profile</CardTitle>
            <CardDescription className="text-xs">
              Review and edit extracted fields stored in PostgreSQL
            </CardDescription>
          </div>
          <Button size="sm" onClick={handleSaveProfile} className="gap-1.5">
            <Save className="h-4 w-4" /> Save Changes
          </Button>
        </CardHeader>

        <CardContent>
          <Tabs defaultValue="overview">
            <TabsList className="mb-6">
              <TabsTrigger value="overview">Overview</TabsTrigger>
              <TabsTrigger value="skills">Skills ({editableSkills.length})</TabsTrigger>
              <TabsTrigger value="experience">Experience</TabsTrigger>
              <TabsTrigger value="education">Education</TabsTrigger>
              <TabsTrigger value="projects">Projects</TabsTrigger>
            </TabsList>

            {/* Overview Tab */}
            <TabsContent value="overview" className="space-y-4">
              <div className="grid gap-4 md:grid-cols-2">
                <div className="space-y-2">
                  <label className="text-xs font-semibold">Target / Preferred Role</label>
                  <Input
                    placeholder="e.g. Machine Learning Engineer"
                    value={preferredRole}
                    onChange={(e) => setPreferredRole(e.target.value)}
                  />
                </div>
                <div className="space-y-2">
                  <label className="text-xs font-semibold">Location</label>
                  <Input
                    placeholder="e.g. Bengaluru, India"
                    value={location}
                    onChange={(e) => setLocation(e.target.value)}
                  />
                </div>
              </div>

              <div className="space-y-2">
                <label className="text-xs font-semibold">Professional Summary</label>
                <Textarea
                  rows={4}
                  placeholder="Summary extracted from resume..."
                  value={summary}
                  onChange={(e) => setSummary(e.target.value)}
                />
              </div>
            </TabsContent>

            {/* Skills Tab */}
            <TabsContent value="skills" className="space-y-4">
              <div className="flex gap-2">
                <Input
                  placeholder="Add a new skill (e.g. PyTorch, Kubernetes)..."
                  value={newSkill}
                  onChange={(e) => setNewSkill(e.target.value)}
                  onKeyDown={(e) => e.key === 'Enter' && handleAddSkill()}
                />
                <Button size="sm" onClick={handleAddSkill}>
                  <Plus className="h-4 w-4 mr-1" /> Add
                </Button>
              </div>

              <div className="flex flex-wrap gap-2 pt-2">
                {editableSkills.map((sk) => (
                  <Badge key={sk} variant="secondary" className="text-xs gap-1.5 py-1 px-3">
                    {sk}
                    <button
                      onClick={() => handleRemoveSkill(sk)}
                      className="text-muted-foreground hover:text-destructive"
                    >
                      <Trash2 className="h-3 w-3" />
                    </button>
                  </Badge>
                ))}
              </div>
            </TabsContent>

            {/* Experience Tab */}
            <TabsContent value="experience" className="space-y-3">
              {profile?.experience && profile.experience.length > 0 ? (
                profile.experience.map((exp: any, i: number) => (
                  <div key={i} className="rounded-lg border p-4 text-xs space-y-1">
                    <p className="font-bold text-sm text-foreground">{exp.title || 'Role'}</p>
                    <p className="font-semibold text-muted-foreground">
                      {exp.company} {exp.duration ? `• ${exp.duration}` : ''}
                    </p>
                    {exp.description && (
                      <p className="mt-2 text-muted-foreground leading-relaxed">
                        {exp.description}
                      </p>
                    )}
                  </div>
                ))
              ) : (
                <p className="text-xs text-muted-foreground">No experience parsed yet.</p>
              )}
            </TabsContent>

            {/* Education Tab */}
            <TabsContent value="education" className="space-y-3">
              {profile?.education && profile.education.length > 0 ? (
                profile.education.map((edu: any, i: number) => (
                  <div key={i} className="rounded-lg border p-4 text-xs space-y-1">
                    <p className="font-bold text-sm text-foreground">{edu.institution}</p>
                    <p className="text-muted-foreground">
                      {edu.degree} {edu.year ? `(${edu.year})` : ''} {edu.gpa ? `• GPA: ${edu.gpa}` : ''}
                    </p>
                  </div>
                ))
              ) : (
                <p className="text-xs text-muted-foreground">No education parsed yet.</p>
              )}
            </TabsContent>

            {/* Projects Tab */}
            <TabsContent value="projects" className="space-y-3">
              {profile?.projects && profile.projects.length > 0 ? (
                profile.projects.map((proj: any, i: number) => (
                  <div key={i} className="rounded-lg border p-4 text-xs space-y-1">
                    <p className="font-bold text-sm text-foreground">{proj.name}</p>
                    {proj.description && (
                      <p className="text-muted-foreground leading-relaxed">{proj.description}</p>
                    )}
                    {proj.tech_stack && (
                      <div className="flex gap-1 pt-1 flex-wrap">
                        {proj.tech_stack.map((t: string) => (
                          <Badge key={t} variant="outline" className="text-[10px]">
                            {t}
                          </Badge>
                        ))}
                      </div>
                    )}
                  </div>
                ))
              ) : (
                <p className="text-xs text-muted-foreground">No projects parsed yet.</p>
              )}
            </TabsContent>
          </Tabs>
        </CardContent>
      </Card>
    </div>
  );
}
