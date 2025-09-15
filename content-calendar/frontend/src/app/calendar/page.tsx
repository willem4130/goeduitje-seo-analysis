'use client';

import { useRouter } from 'next/navigation';
import { useEffect } from 'react';

export default function CalendarPage() {
  const router = useRouter();

  useEffect(() => {
    // Redirect to the main page since that's where the calendar is
    router.replace('/');
  }, [router]);

  return (
    <div className="min-h-screen bg-gradient-to-br from-slate-900 via-purple-900 to-slate-900 flex items-center justify-center">
      <div className="text-white text-xl">
        Redirecting to Content Calendar...
      </div>
    </div>
  );
}