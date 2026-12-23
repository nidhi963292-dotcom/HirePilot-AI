'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';
import {
  LayoutDashboard,
  FileText,
  Search,
  Sparkles,
  Bot,
  Target,
  Bookmark,
  BarChart2,
  Compass,
} from 'lucide-react';
import { cn } from '@/lib/utils';

const navItems = [
  { label: 'Dashboard', href: '/dashboard', icon: LayoutDashboard },
  { label: 'Resume Intelligence', href: '/resume', icon: FileText },
  { label: 'Job Search', href: '/search', icon: Search },
  { label: 'Recommendations', href: '/recommendations', icon: Sparkles },
  { label: 'AI Assistant', href: '/assistant', icon: Bot },
  { label: 'Skill Gap', href: '/skill-gap', icon: Target },
  { label: 'Saved Jobs', href: '/saved', icon: Bookmark },
  { label: 'Evaluations', href: '/evaluations', icon: BarChart2 },
];

export function Sidebar() {
  const pathname = usePathname();

  return (
    <aside className="fixed inset-y-0 left-0 z-40 hidden w-64 flex-col border-r bg-card md:flex">
      {/* Brand logo */}
      <div className="flex h-16 items-center gap-3 border-b px-6">
        <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-primary text-white shadow-sm">
          <Compass className="h-5 w-5 text-blue-400" />
        </div>
        <div>
          <span className="font-bold text-base tracking-tight text-foreground">HirePilot</span>
          <span className="ml-1 rounded bg-blue-100 px-1.5 py-0.5 text-[10px] font-semibold text-blue-800">
            AI
          </span>
        </div>
      </div>

      {/* Navigation */}
      <nav className="flex-1 space-y-1 overflow-y-auto px-3 py-4">
        {navItems.map((item) => {
          const Icon = item.icon;
          const isActive = pathname === item.href;
          return (
            <Link
              key={item.href}
              href={item.href}
              className={cn(
                'flex items-center gap-3 rounded-lg px-3 py-2.5 text-sm font-medium transition-colors',
                isActive
                  ? 'bg-primary text-primary-foreground font-semibold shadow-sm'
                  : 'text-muted-foreground hover:bg-muted hover:text-foreground'
              )}
            >
              <Icon className={cn('h-4 w-4 shrink-0', isActive ? 'text-primary-foreground' : 'text-muted-foreground')} />
              <span>{item.label}</span>
            </Link>
          );
        })}
      </nav>

      {/* Footer Info */}
      <div className="border-t p-4 text-xs text-muted-foreground">
        <p className="font-medium text-foreground">HirePilot Engine v1.0</p>
        <p className="mt-0.5">Semantic AI Job Discovery</p>
      </div>
    </aside>
  );
}
