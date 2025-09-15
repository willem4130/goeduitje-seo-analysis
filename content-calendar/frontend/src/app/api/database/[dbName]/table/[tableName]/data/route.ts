import { NextResponse } from 'next/server';
import sqlite3 from 'sqlite3';
import { open } from 'sqlite';
import path from 'path';
import { FilterCriteria, SortCriteria, PaginationInfo } from '@/types/database';

export async function GET(
  request: Request,
  { params }: { params: { dbName: string; tableName: string } }
) {
  let db;

  try {
    // Parse query parameters
    const { searchParams } = new URL(request.url);
    const page = parseInt(searchParams.get('page') || '1');
    const pageSize = Math.min(parseInt(searchParams.get('pageSize') || '50'), 250); // Max 250 rows
    const filtersParam = searchParams.get('filters');
    const sortParam = searchParams.get('sort');

    let filters: FilterCriteria[] = [];
    let sort: SortCriteria | null = null;

    if (filtersParam) {
      try {
        filters = JSON.parse(filtersParam);
      } catch (e) {
        console.error('Error parsing filters:', e);
      }
    }

    if (sortParam) {
      try {
        sort = JSON.parse(sortParam);
      } catch (e) {
        console.error('Error parsing sort:', e);
      }
    }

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

    // Get column names
    const columns = await db.all(`PRAGMA table_info("${params.tableName}")`);
    const columnNames = columns.map(col => col.name);

    // Build WHERE clause from filters
    let whereClause = '';
    let queryParams: any[] = [];

    if (filters.length > 0) {
      const conditions = filters.map((filter) => {
        switch (filter.operator) {
          case 'equals':
            queryParams.push(filter.value);
            return `"${filter.column}" = ?`;
          case 'contains':
            queryParams.push(`%${filter.value}%`);
            return `"${filter.column}" LIKE ?`;
          case 'starts_with':
            queryParams.push(`${filter.value}%`);
            return `"${filter.column}" LIKE ?`;
          case 'ends_with':
            queryParams.push(`%${filter.value}`);
            return `"${filter.column}" LIKE ?`;
          case 'greater_than':
            queryParams.push(filter.value);
            return `"${filter.column}" > ?`;
          case 'less_than':
            queryParams.push(filter.value);
            return `"${filter.column}" < ?`;
          default:
            queryParams.push(filter.value);
            return `"${filter.column}" = ?`;
        }
      });

      whereClause = 'WHERE ' + conditions.join(' AND ');
    }

    // Build ORDER BY clause
    let orderClause = '';
    if (sort) {
      orderClause = `ORDER BY "${sort.column}" ${sort.direction.toUpperCase()}`;
    }

    // Get total count
    const countQuery = `SELECT COUNT(*) as count FROM "${params.tableName}" ${whereClause}`;
    const countResult = await db.get(countQuery, queryParams);
    const totalRows = countResult?.count || 0;

    // Calculate pagination
    const totalPages = Math.ceil(totalRows / pageSize);
    const offset = (page - 1) * pageSize;

    // Get data
    const dataQuery = `
      SELECT * FROM "${params.tableName}"
      ${whereClause}
      ${orderClause}
      LIMIT ? OFFSET ?
    `;

    const data = await db.all(dataQuery, [...queryParams, pageSize, offset]);

    const pagination: PaginationInfo = {
      currentPage: page,
      totalPages,
      totalRows,
      pageSize,
    };

    return NextResponse.json({
      data,
      columns: columnNames,
      pagination,
    });
  } catch (error) {
    console.error('Error fetching table data:', error);
    return NextResponse.json(
      { error: 'Failed to fetch table data' },
      { status: 500 }
    );
  } finally {
    if (db) {
      await db.close();
    }
  }
}