const sqlite3 = require('sqlite3');
const { open } = require('sqlite');
const path = require('path');

async function testConnection() {
  try {
    // Test connection to the main social_data database
    const dbPath = '/Users/willemvandenberg/Development/GoedUitje/Social_Analyses/step0_original_data.sqlite';

    console.log('Testing database connection to:', dbPath);

    const db = await open({
      filename: dbPath,
      driver: sqlite3.Database,
      mode: sqlite3.OPEN_READONLY,
    });

    // List tables
    const tables = await db.all(`
      SELECT name FROM sqlite_master
      WHERE type='table' AND name NOT LIKE 'sqlite_%'
      ORDER BY name
    `);

    console.log('Found tables:', tables.map(t => t.name));

    // Get sample data from first table if exists
    if (tables.length > 0) {
      const sampleData = await db.all(`SELECT * FROM ${tables[0].name} LIMIT 3`);
      console.log(`Sample data from ${tables[0].name}:`, sampleData);
    }

    await db.close();
    console.log('✅ Database connection test successful!');
  } catch (error) {
    console.error('❌ Database connection test failed:', error.message);
  }
}

testConnection();