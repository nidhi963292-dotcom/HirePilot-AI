import Link from 'next/link';
import {
  Sparkles,
  Search,
  FileText,
  Bot,
  Target,
  ShieldCheck,
  CheckCircle2,
  ArrowRight,
  Compass,
} from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Card, CardContent } from '@/components/ui/card';

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-background text-foreground">
      {/* Top Navigation */}
      <header className="sticky top-0 z-50 flex h-16 w-full items-center justify-between border-b bg-card/90 px-6 backdrop-blur md:px-12">
        <div className="flex items-center gap-2">
          <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-primary text-white">
            <Compass className="h-5 w-5 text-blue-400" />
          </div>
          <span className="text-xl font-bold tracking-tight">HirePilot</span>
          <span className="rounded bg-blue-100 px-1.5 py-0.5 text-xs font-semibold text-blue-800">
            AI
          </span>
        </div>

        <nav className="hidden items-center gap-6 md:flex text-sm font-medium text-muted-foreground">
          <a href="#features" className="hover:text-foreground transition-colors">
            Features
          </a>
          <a href="#how-it-works" className="hover:text-foreground transition-colors">
            How It Works
          </a>
          <a href="#architecture" className="hover:text-foreground transition-colors">
            AI Architecture
          </a>
        </nav>

        <div className="flex items-center gap-3">
          <Link href="/login">
            <Button variant="ghost" size="sm">
              Sign In
            </Button>
          </Link>
          <Link href="/register">
            <Button size="sm">
              Get Started <ArrowRight className="ml-1.5 h-4 w-4" />
            </Button>
          </Link>
        </div>
      </header>

      {/* Hero Section */}
      <section className="relative overflow-hidden py-20 px-6 md:py-28 md:px-12 text-center hero-pattern">
        <div className="mx-auto max-w-4xl space-y-6">
          <div className="inline-flex items-center gap-2 rounded-full border bg-white px-3.5 py-1 text-xs font-semibold text-muted-foreground shadow-sm">
            <Sparkles className="h-3.5 w-3.5 text-blue-600" />
            <span>Agentic Career Discovery & Intelligent Matching</span>
          </div>

          <h1 className="text-4xl font-extrabold tracking-tight sm:text-5xl md:text-6xl text-foreground">
            Find Your Next Opportunity with{' '}
            <span className="bg-gradient-to-r from-blue-600 to-indigo-600 bg-clip-text text-transparent">
              Semantic AI
            </span>
          </h1>

          <p className="mx-auto max-w-2xl text-base md:text-lg text-muted-foreground">
            HirePilot AI parses your resume, indexes technical capabilities with high-dimensional vector embeddings, and matches you with roles through hybrid retrieval, multi-factor ranking, and autonomous career agents.
          </p>

          <div className="flex flex-col sm:flex-row items-center justify-center gap-4 pt-4">
            <Link href="/register" className="w-full sm:w-auto">
              <Button size="lg" className="w-full sm:w-auto">
                <FileText className="mr-2 h-4 w-4" /> Upload Resume & Match
              </Button>
            </Link>
            <Link href="/search" className="w-full sm:w-auto">
              <Button variant="outline" size="lg" className="w-full sm:w-auto">
                <Search className="mr-2 h-4 w-4" /> Explore 100+ Jobs
              </Button>
            </Link>
          </div>

          <div className="flex flex-wrap items-center justify-center gap-8 pt-8 text-xs text-muted-foreground font-medium">
            <span className="flex items-center gap-1.5">
              <CheckCircle2 className="h-4 w-4 text-emerald-600" /> Sentence Transformers (MiniLM-L6)
            </span>
            <span className="flex items-center gap-1.5">
              <CheckCircle2 className="h-4 w-4 text-emerald-600" /> PostgreSQL + pgvector
            </span>
            <span className="flex items-center gap-1.5">
              <CheckCircle2 className="h-4 w-4 text-emerald-600" /> Tool-Calling Career Agent
            </span>
          </div>
        </div>
      </section>

      {/* Features Grid */}
      <section id="features" className="py-20 px-6 md:px-12 bg-card border-y">
        <div className="mx-auto max-w-6xl">
          <div className="text-center space-y-3 mb-16">
            <h2 className="text-3xl font-bold tracking-tight">Engineered for Technical Recruitment</h2>
            <p className="text-muted-foreground max-w-xl mx-auto text-sm md:text-base">
              Moving beyond keyword searching to true semantic understanding of candidates and engineering roles.
            </p>
          </div>

          <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
            <Card className="hover:shadow-md transition-shadow">
              <CardContent className="pt-6 space-y-3">
                <div className="h-10 w-10 rounded-lg bg-blue-50 text-blue-600 flex items-center justify-center">
                  <FileText className="h-5 w-5" />
                </div>
                <h3 className="font-semibold text-base">Resume Intelligence</h3>
                <p className="text-sm text-muted-foreground">
                  PyMuPDF extracts raw text while Gemini parses skills, education, and projects into structured Pydantic schemas with zero hallucinations.
                </p>
              </CardContent>
            </Card>

            <Card className="hover:shadow-md transition-shadow">
              <CardContent className="pt-6 space-y-3">
                <div className="h-10 w-10 rounded-lg bg-indigo-50 text-indigo-600 flex items-center justify-center">
                  <Search className="h-5 w-5" />
                </div>
                <h3 className="font-semibold text-base">Semantic Vector Search</h3>
                <p className="text-sm text-muted-foreground">
                  384-dimensional dense vectors paired with pgvector cosine distance and full-text keyword indexing for hybrid search.
                </p>
              </CardContent>
            </Card>

            <Card className="hover:shadow-md transition-shadow">
              <CardContent className="pt-6 space-y-3">
                <div className="h-10 w-10 rounded-lg bg-emerald-50 text-emerald-600 flex items-center justify-center">
                  <Sparkles className="h-5 w-5" />
                </div>
                <h3 className="font-semibold text-base">Multi-Factor Ranking</h3>
                <p className="text-sm text-muted-foreground">
                  Deterministic formula weighting semantic fit (60%), skill overlap (25%), and location/type preferences (15%) for transparent scoring.
                </p>
              </CardContent>
            </Card>

            <Card className="hover:shadow-md transition-shadow">
              <CardContent className="pt-6 space-y-3">
                <div className="h-10 w-10 rounded-lg bg-purple-50 text-purple-600 flex items-center justify-center">
                  <Bot className="h-5 w-5" />
                </div>
                <h3 className="font-semibold text-base">Autonomous Career Agent</h3>
                <p className="text-sm text-muted-foreground">
                  Interactive assistant with real tool execution: searches jobs, ranks candidates, saves bookmarks, and inspects skill gaps.
                </p>
              </CardContent>
            </Card>

            <Card className="hover:shadow-md transition-shadow">
              <CardContent className="pt-6 space-y-3">
                <div className="h-10 w-10 rounded-lg bg-amber-50 text-amber-600 flex items-center justify-center">
                  <Target className="h-5 w-5" />
                </div>
                <h3 className="font-semibold text-base">Skill Gap Analyzer</h3>
                <p className="text-sm text-muted-foreground">
                  Deterministic Jaccard comparison identifies missing requirements and generates structured learning roadmaps to bridge gaps.
                </p>
              </CardContent>
            </Card>

            <Card className="hover:shadow-md transition-shadow">
              <CardContent className="pt-6 space-y-3">
                <div className="h-10 w-10 rounded-lg bg-rose-50 text-rose-600 flex items-center justify-center">
                  <ShieldCheck className="h-5 w-5" />
                </div>
                <h3 className="font-semibold text-base">Evaluation Dashboard</h3>
                <p className="text-sm text-muted-foreground">
                  Tracks real offline metrics: Precision@5, Recall@10, and NDCG@10 across labelled test queries.
                </p>
              </CardContent>
            </Card>
          </div>
        </div>
      </section>

      {/* How it works */}
      <section id="how-it-works" className="py-20 px-6 md:px-12">
        <div className="mx-auto max-w-4xl text-center space-y-12">
          <div className="space-y-3">
            <h2 className="text-3xl font-bold tracking-tight">How HirePilot AI Works</h2>
            <p className="text-muted-foreground text-sm md:text-base">
              A 4-step pipeline that transforms raw resumes into precision job discovery.
            </p>
          </div>

          <div className="grid gap-8 sm:grid-cols-2 md:grid-cols-4 text-left">
            <div className="space-y-2">
              <span className="flex h-8 w-8 items-center justify-center rounded-full bg-primary text-white font-bold text-sm">
                1
              </span>
              <h4 className="font-semibold">Upload PDF</h4>
              <p className="text-xs text-muted-foreground">
                PyMuPDF extracts raw text and passes it to Gemini for structured JSON extraction.
              </p>
            </div>
            <div className="space-y-2">
              <span className="flex h-8 w-8 items-center justify-center rounded-full bg-primary text-white font-bold text-sm">
                2
              </span>
              <h4 className="font-semibold">Vector Indexing</h4>
              <p className="text-xs text-muted-foreground">
                Profiles and 100+ job records are embedded into 384-dim space and indexed in pgvector.
              </p>
            </div>
            <div className="space-y-2">
              <span className="flex h-8 w-8 items-center justify-center rounded-full bg-primary text-white font-bold text-sm">
                3
              </span>
              <h4 className="font-semibold">Hybrid Ranking</h4>
              <p className="text-xs text-muted-foreground">
                Cosine similarity and full-text keyword search are fused and ranked with skill overlap.
              </p>
            </div>
            <div className="space-y-2">
              <span className="flex h-8 w-8 items-center justify-center rounded-full bg-primary text-white font-bold text-sm">
                4
              </span>
              <h4 className="font-semibold">Agent Action</h4>
              <p className="text-xs text-muted-foreground">
                Ask the career agent to search, rank, analyze skill gaps, and save opportunities.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Footer */}
      <footer className="border-t py-8 px-6 md:px-12 text-center text-xs text-muted-foreground">
        <div className="mx-auto max-w-6xl flex flex-col sm:flex-row items-center justify-between gap-4">
          <p>© 2026 HirePilot AI. Production-grade AI Career Intelligence.</p>
          <div className="flex gap-4">
            <Link href="/login" className="hover:underline">
              Sign In
            </Link>
            <Link href="/register" className="hover:underline">
              Register
            </Link>
            <Link href="/search" className="hover:underline">
              Job Search
            </Link>
          </div>
        </div>
      </footer>
    </div>
  );
}
