import { NextResponse } from 'next/server';
import fs from 'fs';
import path from 'path';
import { DatabaseInfo } from '@/types/database';

export async function GET() {
  try {
    // Define database paths - using actual confirmed database locations
    const basePath = '/Users/willemvandenberg/Development/GoedUitje/Social_Analyses';
    const databasePaths = [
      { path: path.join(basePath, 'step0_original_data.sqlite'), name: 'social_data' },
      { path: path.join(basePath, 'content-calendar/backend/content_calendar.db'), name: 'content_calendar' },
      { path: path.join(basePath, '.daddy/daddy-validation.db'), name: 'daddy_validation' },
    ];

    const databases: DatabaseInfo[] = [];

    for (const db of databasePaths) {
      try {
        const stats = fs.statSync(db.path);

        databases.push({
          name: db.name,
          path: db.path,
          size: stats.size,
          lastModified: stats.mtime.toISOString(),
          tables: 0, // Will be populated when database is selected
        });
      } catch (error) {
        console.warn(`Database not found: ${db.path}`);
        // Skip databases that don't exist
        continue;
      }
    }

    return NextResponse.json({ databases });
  } catch (error) {
    console.error('Error listing databases:', error);
    return NextResponse.json(
      { error: 'Failed to list databases' },
      { status: 500 }
    );
  }
}