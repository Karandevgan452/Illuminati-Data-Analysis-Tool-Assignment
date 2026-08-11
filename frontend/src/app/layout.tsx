import './globals.css';
import type { Metadata } from 'next';

export const metadata: Metadata = {
  title: 'QuickBite Agentic Analytics | QSR Insights Engine',
  description: 'Enterprise Agentic AI decision support platform for QuickBite QSR dataset.',
};

export default function RootLayout({
  children,
}: {
  children: React.ReactNode;
}) {
  return (
    <html lang="en" className="dark">
      <body className="min-h-screen bg-slate-950 text-slate-100 antialiased">
        {children}
      </body>
    </html>
  );
}
