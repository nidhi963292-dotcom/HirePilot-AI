'use client';

import { useState } from 'react';
import { Bot, Send, User as UserIcon, Sparkles, Wrench, Loader2 } from 'lucide-react';
import { Button } from '@/components/ui/button';
import { Textarea } from '@/components/ui/textarea';
import { Card, CardContent, CardHeader, CardTitle } from '@/components/ui/card';
import { Badge } from '@/components/ui/badge';
import { useAgent } from '@/hooks/useAgent';

const SAMPLE_PROMPTS = [
  'Find five Python AI internships in Bengaluru and save the best three.',
  'Which jobs in the database match my resume best?',
  'What skills am I missing for Machine Learning Engineer roles?',
  'Show my previously saved opportunities.',
];

function ChatInterface() {
  const [input, setInput] = useState('');
  const { messages, loading, sendMessage, messagesEndRef } = useAgent();

  const handleSend = () => {
    if (!input.trim() || loading) return;
    sendMessage(input.trim());
    setInput('');
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSend();
    }
  };

  return (
    <div className="flex h-[calc(100vh-12rem)] flex-col rounded-xl border bg-card shadow-sm">
      {/* Messages Scroll Area */}
      <div className="flex-1 overflow-y-auto p-6 space-y-4">
        {messages.length === 0 ? (
          <div className="h-full flex flex-col items-center justify-center text-center max-w-md mx-auto space-y-4">
            <div className="h-12 w-12 rounded-full bg-blue-50 text-blue-600 flex items-center justify-center">
              <Bot className="h-6 w-6" />
            </div>
            <div>
              <h3 className="font-bold text-base">HirePilot Career Agent</h3>
              <p className="text-xs text-muted-foreground mt-1">
                I can search jobs, rank opportunities against your profile, analyze skill gaps, and save bookmarks autonomously.
              </p>
            </div>

            <div className="w-full space-y-2 pt-2">
              <p className="text-[11px] font-semibold text-muted-foreground">Suggested inquiries:</p>
              {SAMPLE_PROMPTS.map((prompt) => (
                <button
                  key={prompt}
                  onClick={() => sendMessage(prompt)}
                  className="w-full text-left rounded-lg border bg-background/50 hover:bg-muted p-2.5 text-xs text-foreground transition-colors flex items-center justify-between"
                >
                  <span>{prompt}</span>
                  <Sparkles className="h-3.5 w-3.5 text-blue-600 shrink-0 ml-2" />
                </button>
              ))}
            </div>
          </div>
        ) : (
          messages.map((msg, i) => (
            <div
              key={msg.id || i}
              className={`flex gap-3 ${msg.role === 'user' ? 'justify-end' : 'justify-start'}`}
            >
              {msg.role !== 'user' && (
                <div className="h-8 w-8 rounded-full bg-primary text-white flex items-center justify-center shrink-0 text-xs">
                  <Bot className="h-4 w-4" />
                </div>
              )}

              <div
                className={`max-w-[80%] rounded-xl p-4 text-xs leading-relaxed space-y-2 ${
                  msg.role === 'user'
                    ? 'bg-primary text-primary-foreground'
                    : msg.role === 'tool'
                    ? 'bg-muted/70 border text-foreground'
                    : 'bg-muted text-foreground'
                }`}
              >
                {/* Tool calls display if any */}
                {msg.tool_calls && msg.tool_calls.length > 0 && (
                  <div className="space-y-1.5 pb-2 border-b border-border/50">
                    <span className="flex items-center gap-1 font-semibold text-[11px] text-blue-600">
                      <Wrench className="h-3 w-3" /> Executing Tools:
                    </span>
                    {msg.tool_calls.map((tc, idx) => (
                      <Badge key={idx} variant="outline" className="text-[10px] mr-1">
                        {tc.name}
                      </Badge>
                    ))}
                  </div>
                )}

                <div className="whitespace-pre-wrap">{msg.content}</div>
              </div>

              {msg.role === 'user' && (
                <div className="h-8 w-8 rounded-full bg-blue-600 text-white flex items-center justify-center shrink-0 text-xs">
                  <UserIcon className="h-4 w-4" />
                </div>
              )}
            </div>
          ))
        )}

        {loading && (
          <div className="flex gap-3 items-center text-xs text-muted-foreground">
            <div className="h-8 w-8 rounded-full bg-primary text-white flex items-center justify-center shrink-0">
              <Bot className="h-4 w-4 animate-pulse" />
            </div>
            <div className="flex items-center gap-2 rounded-xl bg-muted p-3">
              <Loader2 className="h-4 w-4 animate-spin text-blue-600" />
              <span>Agent reasoning and calling tools...</span>
            </div>
          </div>
        )}

        <div ref={messagesEndRef} />
      </div>

      {/* Input area */}
      <div className="border-t p-4 bg-card rounded-b-xl">
        <div className="flex gap-2">
          <Textarea
            rows={1}
            placeholder="Ask anything, e.g.: 'Find Python internships in Bengaluru and save the top 2'..."
            value={input}
            onChange={(e) => setInput(e.target.value)}
            onKeyDown={handleKeyDown}
            className="min-h-[44px] max-h-32 resize-none"
          />
          <Button onClick={handleSend} disabled={loading || !input.trim()} size="icon" className="h-11 w-11 shrink-0">
            <Send className="h-4 w-4" />
          </Button>
        </div>
      </div>
    </div>
  );
}

export default function AssistantPage() {
  return (
    <div className="space-y-6">
      <div>
        <h2 className="text-2xl font-bold tracking-tight">AI Career Assistant</h2>
        <p className="text-sm text-muted-foreground">
          Autonomous conversational agent equipped with tools: search_jobs, rank_jobs, save_job, and analyze_skill_gap.
        </p>
      </div>

      <ChatInterface />
    </div>
  );
}
