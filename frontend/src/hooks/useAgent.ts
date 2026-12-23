'use client';

import { useState, useCallback, useRef } from 'react';
import { toast } from 'sonner';
import api from '@/lib/api';
import type { ChatMessage } from '@/types';

export function useAgent() {
  const [messages, setMessages] = useState<ChatMessage[]>([]);
  const [loading, setLoading] = useState(false);
  const messagesEndRef = useRef<HTMLDivElement | null>(null);

  const scrollToBottom = useCallback(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' });
  }, []);

  const loadHistory = useCallback(async () => {
    try {
      const response = await api.get('/agent/history');
      const history: ChatMessage[] = response.data?.messages ?? response.data ?? [];
      setMessages(history);
    } catch {
      // History may not exist yet — silent fail
    }
  }, []);

  const clearHistory = useCallback(() => {
    setMessages([]);
  }, []);

  const sendMessage = useCallback(async (content: string) => {
    const userMessage: ChatMessage = {
      id: `user-${Date.now()}`,
      role: 'user',
      content,
      timestamp: new Date().toISOString(),
    };
    setMessages((prev) => [...prev, userMessage]);
    setLoading(true);

    try {
      const response = await api.post('/agent/chat', { message: content });
      const data = response.data;

      // Tool calls (may be present)
      if (data.tool_calls?.length) {
        const toolCallMessage: ChatMessage = {
          id: `tool-${Date.now()}`,
          role: 'tool',
          content: '',
          tool_calls: data.tool_calls,
          timestamp: new Date().toISOString(),
        };
        setMessages((prev) => [...prev, toolCallMessage]);
      }

      // AI response
      const assistantMessage: ChatMessage = {
        id: `assistant-${Date.now()}`,
        role: 'assistant',
        content: data.message ?? data.response ?? '',
        timestamp: new Date().toISOString(),
      };
      setMessages((prev) => [...prev, assistantMessage]);
    } catch (err: unknown) {
      const msg =
        (err as { response?: { data?: { detail?: string } } })?.response?.data?.detail ??
        'Failed to send message';
      toast.error(msg);
      // Error message in chat
      setMessages((prev) => [
        ...prev,
        {
          id: `error-${Date.now()}`,
          role: 'assistant',
          content: `Sorry, I ran into an error: ${msg}. Please try again.`,
          timestamp: new Date().toISOString(),
          isError: true,
        },
      ]);
    } finally {
      setLoading(false);
      setTimeout(scrollToBottom, 100);
    }
  }, [scrollToBottom]);

  return { messages, loading, messagesEndRef, sendMessage, loadHistory, clearHistory };
}
