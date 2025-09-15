'use client';

import React from 'react';
import Link from 'next/link';

const Navigation: React.FC = () => {
  return (
    <nav className="bg-white/10 backdrop-blur-sm border-b border-white/20">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex justify-between items-center h-16">
          <div className="flex items-center">
            <Link href="/" className="text-white font-bold text-xl">
              🗄️ Social Analytics
            </Link>
          </div>

          <div className="flex items-center space-x-4">
            <Link
              href="/database"
              className="text-white/80 hover:text-white px-3 py-2 rounded-md text-sm font-medium transition-colors"
            >
              📊 Database Viewer
            </Link>
            <Link
              href="/calendar"
              className="text-white/80 hover:text-white px-3 py-2 rounded-md text-sm font-medium transition-colors"
            >
              📅 Content Calendar
            </Link>
            <Link
              href="/export"
              className="text-white/80 hover:text-white px-3 py-2 rounded-md text-sm font-medium transition-colors"
            >
              📥 Export Data
            </Link>
          </div>
        </div>
      </div>
    </nav>
  );
};

export default Navigation;