import { NextResponse } from 'next/server';
import sqlite3 from 'sqlite3';
import { open } from 'sqlite';
import path from 'path';
import { TableInfo, ColumnInfo } from '@/types/database';

export async function GET(
  request: Request,
  { params }: { params: { dbName: string } }
) {
  let db;

  try {
    // Get database path based on name
    const basePath = '/Users/willemvandenberg/Development/GoedUitje/Social_Analyses';
    let dbPath = '';

    switch (params.dbName) {
      case 'social_data':
        dbPath = path.join(basePath, 'step0_original_data.sqlite');
        break;
      case 'content_calendar':
        dbPath = path.join(basePath, 'content-calendar/backend/content_calendar.db');
        break;
      case 'daddy_validation':
        dbPath = path.join(basePath, '.daddy/daddy-validation.db');
        break;
      default:
        return NextResponse.json({ error: 'Database not found' }, { status: 404 });
    }

    // Open database connection
    db = await open({
      filename: dbPath,
      driver: sqlite3.Database,
      mode: sqlite3.OPEN_READONLY,
    });

    // Get all tables
    const tables = await db.all(`
      SELECT name FROM sqlite_master
      WHERE type='table' AND name NOT LIKE 'sqlite_%'
      ORDER BY name
    `);

    const tableDetails: Record<string, TableInfo> = {};

    // Get details for each table
    for (const table of tables) {
      try {
        // Get column information
        const columns: any[] = await db.all(`PRAGMA table_info(${table.name})`);

        // Get row count
        const countResult = await db.get(`SELECT COUNT(*) as count FROM ${table.name}`);
        const rowCount = countResult?.count || 0;

        // Find primary key
        const primaryKeyColumn = columns.find(col => col.pk === 1);

        tableDetails[table.name] = {
          name: table.name,
          rowCount,
          columnCount: columns.length,
          columns: columns.map(col => ({
            name: col.name,
            type: col.type,
            nullable: !col.notnull,
            defaultValue: col.dflt_value,
          })),
          primaryKey: primaryKeyColumn?.name,
        };
      } catch (tableError) {
        console.error(`Error getting details for table ${table.name}:`, tableError);
        // Continue with other tables
      }
    }

    return NextResponse.json({ tables: tableDetails });
  } catch (error) {
    console.error('Error getting table information:', error);
    return NextResponse.json(
      { error: 'Failed to get table information' },
      { status: 500 }
    );
  } finally {
    if (db) {
      await db.close();
    }
  }
}