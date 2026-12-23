import type { Metadata } from 'next';
import { Inter } from 'next/font/google';
import './globals.css';
import { Toaster } from 'sonner';

const inter = Inter({
  subsets: ['latin'],
  variable: '--font-inter',
});

export const metadata: Metadata = {
  title: 'HirePilot AI - Find Your Dream Job with Intelligent Matching',
  description:
    'HirePilot AI analyzes your resume, understands your goals, and matches you with opportunities using semantic AI — not just keyword matching.',
  keywords: ['job search', 'AI', 'career', 'resume', 'job matching'],
};

export default function RootLayout({
  children,
}: Readonly<{
  children: React.ReactNode;
}>) {
  return (
    <html lang="en" className={inter.variable}>
      <body className="font-sans antialiased bg-background text-foreground">
        {children}
        <Toaster position="top-right" richColors />
      </body>
    </html>
  );
}
