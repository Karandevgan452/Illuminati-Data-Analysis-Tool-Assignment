import { Header } from '@/components/Header';
import { ChatInterface } from '@/components/ChatInterface';

export default function Home() {
  return (
    <main className="min-h-screen bg-slate-950">
      <Header />
      <ChatInterface />
    </main>
  );
}
