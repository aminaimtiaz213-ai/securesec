import { useEffect, useState } from 'react';
import GlassCard from '../components/GlassCard';
import PageHeader from '../components/PageHeader';
import { chat } from '../api';

export default function ChatPage() {
  const [messages, setMessages] = useState([]);
  const [input, setInput] = useState('');

  useEffect(() => {
    chat.history().then((r) => setMessages(r.data)).catch(() => {});
  }, []);

  const send = async (e) => {
    e.preventDefault();
    if (!input.trim()) return;
    const userMsg = { role: 'user', message: input };
    setMessages((m) => [...m, userMsg]);
    setInput('');
    const r = await chat.send(input);
    setMessages((m) => [...m, { role: 'assistant', message: r.data.reply }]);
  };

  return (
    <div className="space-y-6">
      <PageHeader
        title="Security Intelligence Assistant"
        subtitle="Ask about threats, cryptography, passwords, and security best practices"
      />

      <GlassCard className="h-[65vh] flex flex-col" glow>
        <div className="flex-1 overflow-y-auto space-y-3 mb-4 pr-1">
          {!messages.length && (
            <p className="text-text-muted text-sm text-center py-8">
              Try: &quot;How do I create a strong password?&quot; or &quot;What is ARP spoofing?&quot;
            </p>
          )}
          {messages.map((m, i) => (
            <div
              key={i}
              className={`p-4 rounded-xl max-w-[85%] text-sm ${
                m.role === 'user'
                  ? 'ml-auto bg-accent-violet/20 border border-accent-violet/30'
                  : 'bg-white/5 border border-white/8'
              }`}
            >
              <p className="text-xs font-semibold text-text-muted mb-1">
                {m.role === 'user' ? 'You' : 'Security AI'}
              </p>
              <p className="text-text-primary leading-relaxed">{m.message}</p>
            </div>
          ))}
        </div>
        <form onSubmit={send} className="flex gap-2">
          <input
            className="input-glass flex-1"
            placeholder="Ask a cybersecurity question…"
            value={input}
            onChange={(e) => setInput(e.target.value)}
          />
          <button type="submit" className="btn-primary shrink-0">Send</button>
        </form>
      </GlassCard>
    </div>
  );
}
