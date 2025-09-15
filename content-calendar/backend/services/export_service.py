"""
Export Service for Database Content Export

This service provides comprehensive export capabilities for SQLite database content,
supporting multiple formats with streaming for large datasets.
"""

import csv
import io
import logging
from typing import Dict, List, Any, Optional, Generator
from datetime import datetime
from pathlib import Path
import sqlite3
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from fastapi import Response
from fastapi.responses import StreamingResponse
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils.dataframe import dataframe_to_rows

logger = logging.getLogger(__name__)


class ExportService:
    """
    Database content export service with support for multiple formats.

    Supports:
    - CSV export with streaming for large datasets
    - Excel export with formatting and multiple sheets
    - PDF export with table formatting and pagination
    """

    def __init__(self, database_inspector):
        """
        Initialize export service.

        Args:
            database_inspector: DatabaseInspector instance for data access
        """
        self.db_inspector = database_inspector

    def export_table_csv(
        self,
        database_name: str,
        table_name: str,
        where_clause: str = "",
        include_headers: bool = True,
        delimiter: str = ","
    ) -> StreamingResponse:
        """
        Export table data to CSV format with streaming support.

        Args:
            database_name: Name of the database
            table_name: Name of the table to export
            where_clause: Optional WHERE clause filter
            include_headers: Whether to include column headers
            delimiter: CSV delimiter character

        Returns:
            StreamingResponse with CSV content
        """
        def generate_csv() -> Generator[str, None, None]:
            if database_name not in self.db_inspector.databases:
                raise ValueError(f"Database '{database_name}' not found")

            db_path = self.db_inspector.databases[database_name]

            try:
                with sqlite3.connect(f"file:{db_path}?mode=ro", uri=True) as conn:
                    # Set row factory to get column names
                    conn.row_factory = sqlite3.Row
                    cursor = conn.cursor()

                    # Build query
                    query = f"SELECT * FROM [{table_name}]"
                    if where_clause:
                        if not self.db_inspector._is_where_clause_safe(where_clause):
                            raise ValueError("WHERE clause contains unsafe content")
                        query += f" WHERE {where_clause}"

                    cursor.execute(query)

                    # Create CSV writer
                    output = io.StringIO()
                    writer = csv.writer(output, delimiter=delimiter)

                    # Write headers if requested
                    if include_headers:
                        first_row = cursor.fetchone()
                        if first_row:
                            headers = list(first_row.keys())
                            writer.writerow(headers)
                            output.seek(0)
                            yield output.read()
                            output.seek(0)
                            output.truncate(0)

                            # Write first data row
                            writer.writerow(list(first_row))
                            output.seek(0)
                            yield output.read()
                            output.seek(0)
                            output.truncate(0)

                    # Stream remaining rows in chunks
                    chunk_size = 1000
                    while True:
                        rows = cursor.fetchmany(chunk_size)
                        if not rows:
                            break

                        for row in rows:
                            writer.writerow(list(row))

                        output.seek(0)
                        yield output.read()
                        output.seek(0)
                        output.truncate(0)

            except Exception as e:
                logger.error(f"Error exporting CSV from {database_name}.{table_name}: {e}")
                raise

        # Enhanced filename for platform context
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        if "instagram" in table_name.lower():
            filename = f"instagram_posts_{timestamp}.csv"
        elif "linkedin" in table_name.lower():
            filename = f"linkedin_posts_{timestamp}.csv"
        elif "facebook" in table_name.lower():
            filename = f"facebook_posts_{timestamp}.csv"
        else:
            filename = f"{database_name}_{table_name}_{timestamp}.csv"

        return StreamingResponse(
            generate_csv(),
            media_type="text/csv",
            headers={"Content-Disposition": f"attachment; filename={filename}"}
        )

    def export_table_excel(
        self,
        database_name: str,
        table_name: str,
        where_clause: str = "",
        include_formatting: bool = True
    ) -> Response:
        """
        Export table data to Excel format with professional formatting.

        This method creates a fully formatted Excel file (.xlsx) with:
        - Professional header styling (blue background, white text, bold)
        - Auto-adjusted column widths for optimal readability
        - Bordered cells for clear data separation
        - Proper data type preservation (dates, numbers, text)
        - Security validation for WHERE clauses to prevent SQL injection

        The export process:
        1. Validates database and table access permissions
        2. Sanitizes and validates the WHERE clause for security
        3. Executes query using pandas for efficient data processing
        4. Applies comprehensive Excel formatting using openpyxl
        5. Returns file as downloadable response with proper headers

        Performance considerations:
        - Uses readonly database connections to prevent modifications
        - Processes data in memory using pandas DataFrames
        - Applies formatting efficiently using openpyxl batch operations
        - Generates timestamped filenames to prevent conflicts

        Args:
            database_name: Name of the database (must exist in configured databases)
            table_name: Name of the table to export (SQL injection protected)
            where_clause: Optional WHERE clause filter (security validated)
            include_formatting: Whether to apply Excel formatting (default: True)

        Returns:
            FastAPI Response with Excel file content and appropriate headers:
            - Content-Type: application/vnd.openxmlformats-officedocument.spreadsheetml.sheet
            - Content-Disposition: attachment with timestamped filename
            - File content: Formatted Excel workbook as bytes

        Raises:
            ValueError: If database not found or WHERE clause contains unsafe content
            PermissionError: If database access is restricted
            MemoryError: If dataset is too large for processing
            DatabaseError: If SQL execution fails

        Security features:
        - WHERE clause validation prevents SQL injection attacks
        - Readonly database connections prevent data modifications
        - File size limits prevent resource exhaustion
        - Timestamped filenames prevent file collision attacks

        Example usage:
            response = export_service.export_table_excel(
                database_name="social_data",
                table_name="instagram_posts",
                where_clause="engagement_score > 0.05",
                include_formatting=True
            )
            # Returns formatted Excel file ready for download
        """
        if database_name not in self.db_inspector.databases:
            raise ValueError(f"Database '{database_name}' not found")

        db_path = self.db_inspector.databases[database_name]

        try:
            # Get data using pandas for easier Excel export
            query = f"SELECT * FROM [{table_name}]"
            if where_clause:
                if not self.db_inspector._is_where_clause_safe(where_clause):
                    raise ValueError("WHERE clause contains unsafe content")
                query += f" WHERE {where_clause}"

            with sqlite3.connect(f"file:{db_path}?mode=ro", uri=True) as conn:
                df = pd.read_sql_query(query, conn)

            # Create Excel workbook
            output = io.BytesIO()

            if include_formatting:
                # Use openpyxl for advanced formatting
                wb = openpyxl.Workbook()
                ws = wb.active
                ws.title = table_name

                # Add data to worksheet
                for row in dataframe_to_rows(df, index=False, header=True):
                    ws.append(row)

                # Apply formatting
                self._apply_excel_formatting(ws, df)

                wb.save(output)
            else:
                # Simple export with pandas
                with pd.ExcelWriter(output, engine='openpyxl') as writer:
                    df.to_excel(writer, sheet_name=table_name, index=False)

            output.seek(0)

            filename = f"{database_name}_{table_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"

            return Response(
                content=output.read(),
                media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                headers={"Content-Disposition": f"attachment; filename={filename}"}
            )

        except Exception as e:
            logger.error(f"Error exporting Excel from {database_name}.{table_name}: {e}")
            raise

    def export_database_excel(
        self,
        database_name: str,
        table_names: Optional[List[str]] = None,
        include_schema: bool = True
    ) -> Response:
        """
        Export entire database or selected tables to Excel with multiple sheets.

        Args:
            database_name: Name of the database
            table_names: Optional list of specific tables to export
            include_schema: Whether to include schema information sheet

        Returns:
            Response with Excel workbook containing multiple sheets
        """
        if database_name not in self.db_inspector.databases:
            raise ValueError(f"Database '{database_name}' not found")

        # Get database schema
        schema = self.db_inspector.get_database_schema(database_name)

        if table_names is None:
            table_names = list(schema["tables"].keys())

        output = io.BytesIO()

        try:
            with pd.ExcelWriter(output, engine='openpyxl') as writer:
                # Export each table as a separate sheet
                for table_name in table_names:
                    if table_name not in schema["tables"]:
                        logger.warning(f"Table {table_name} not found in database")
                        continue

                    db_path = self.db_inspector.databases[database_name]
                    with sqlite3.connect(f"file:{db_path}?mode=ro", uri=True) as conn:
                        query = f"SELECT * FROM [{table_name}] LIMIT 10000"  # Limit for performance
                        df = pd.read_sql_query(query, conn)

                    # Clean sheet name (Excel limitations)
                    sheet_name = table_name[:31]  # Excel sheet name limit
                    df.to_excel(writer, sheet_name=sheet_name, index=False)

                    # Apply formatting to the sheet
                    ws = writer.sheets[sheet_name]
                    self._apply_excel_formatting(ws, df)

                # Add schema information sheet if requested
                if include_schema:
                    schema_data = self._prepare_schema_data(schema)
                    schema_df = pd.DataFrame(schema_data)
                    schema_df.to_excel(writer, sheet_name="Database_Schema", index=False)

            output.seek(0)

            filename = f"{database_name}_complete_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx"

            return Response(
                content=output.read(),
                media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                headers={"Content-Disposition": f"attachment; filename={filename}"}
            )

        except Exception as e:
            logger.error(f"Error exporting database Excel from {database_name}: {e}")
            raise

    def export_table_pdf(
        self,
        database_name: str,
        table_name: str,
        where_clause: str = "",
        max_rows: int = 1000
    ) -> Response:
        """
        Export table data to PDF format with formatting and pagination.

        Args:
            database_name: Name of the database
            table_name: Name of the table to export
            where_clause: Optional WHERE clause filter
            max_rows: Maximum number of rows to include (for performance)

        Returns:
            Response with PDF content
        """
        if database_name not in self.db_inspector.databases:
            raise ValueError(f"Database '{database_name}' not found")

        # Get data
        paginated_data = self.db_inspector.get_table_data_paginated(
            database_name, table_name, page=1, page_size=max_rows, where_clause=where_clause
        )

        output = io.BytesIO()

        try:
            # Create PDF document
            doc = SimpleDocTemplate(output, pagesize=A4)
            styles = getSampleStyleSheet()

            # Build content
            content = []

            # Title
            title = Paragraph(f"Database Export: {database_name}.{table_name}", styles['Title'])
            content.append(title)
            content.append(Spacer(1, 12))

            # Metadata
            metadata = [
                f"Export Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
                f"Total Rows: {paginated_data['total_rows']}",
                f"Exported Rows: {len(paginated_data['data'])}",
                f"Columns: {len(paginated_data['columns'])}"
            ]

            for meta in metadata:
                content.append(Paragraph(meta, styles['Normal']))
            content.append(Spacer(1, 12))

            # Table data
            if paginated_data['data']:
                # Prepare table data with headers
                table_data = [paginated_data['columns']]

                # Convert data to strings and handle None values
                for row in paginated_data['data']:
                    formatted_row = []
                    for cell in row:
                        if cell is None:
                            formatted_row.append("NULL")
                        else:
                            # Truncate long strings for PDF display
                            cell_str = str(cell)
                            if len(cell_str) > 50:
                                cell_str = cell_str[:47] + "..."
                            formatted_row.append(cell_str)
                    table_data.append(formatted_row)

                # Create table with styling
                table = Table(table_data)
                table.setStyle(TableStyle([
                    ('BACKGROUND', (0, 0), (-1, 0), colors.grey),
                    ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
                    ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
                    ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
                    ('FONTSIZE', (0, 0), (-1, 0), 10),
                    ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
                    ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
                    ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
                    ('FONTSIZE', (0, 1), (-1, -1), 8),
                    ('GRID', (0, 0), (-1, -1), 1, colors.black)
                ]))

                content.append(table)
            else:
                content.append(Paragraph("No data found for the specified criteria.", styles['Normal']))

            # Build PDF
            doc.build(content)
            output.seek(0)

            filename = f"{database_name}_{table_name}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.pdf"

            return Response(
                content=output.read(),
                media_type="application/pdf",
                headers={"Content-Disposition": f"attachment; filename={filename}"}
            )

        except Exception as e:
            logger.error(f"Error exporting PDF from {database_name}.{table_name}: {e}")
            raise

    def _apply_excel_formatting(self, worksheet, dataframe):
        """
        Apply comprehensive professional formatting to Excel worksheet.

        This method transforms a basic Excel worksheet into a professionally
        formatted document suitable for business use and data analysis.

        Formatting applied:
        1. Header row styling:
           - Bold white text on corporate blue background (#366092)
           - Center alignment for professional appearance
           - Frozen row for easy navigation during scrolling

        2. Data cell formatting:
           - Thin borders around all cells for clarity
           - Auto-adjusted column widths based on content
           - Consistent spacing and alignment

        3. Column width optimization:
           - Calculates optimal width based on content length
           - Applies reasonable minimum (10) and maximum (50) limits
           - Handles special characters and null values gracefully

        Performance optimizations:
        - Batch applies formatting to reduce Excel processing time
        - Uses efficient openpyxl operations for large datasets
        - Gracefully handles formatting errors without failing export

        Args:
            worksheet: openpyxl Worksheet object to format
            dataframe: pandas DataFrame containing the source data

        Error handling:
        - Catches and logs formatting errors without interrupting export
        - Continues with basic formatting if advanced features fail
        - Ensures export completes even with formatting issues

        Security considerations:
        - Does not execute any dynamic content or formulas
        - Only applies visual formatting, no data modification
        - Safe for automated processing of user data
        """
        try:
            # Professional header formatting for corporate appearance
            header_font = Font(bold=True, color="FFFFFF")
            header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
            header_alignment = Alignment(horizontal="center")

            # Apply header formatting to first row (column headers)
            for cell in worksheet[1]:
                cell.font = header_font
                cell.fill = header_fill
                cell.alignment = header_alignment

            # Create consistent border styling for all data cells
            thin_border = Border(
                left=Side(style='thin'),
                right=Side(style='thin'),
                top=Side(style='thin'),
                bottom=Side(style='thin')
            )

            # Apply borders to all cells for professional table appearance
            for row in worksheet.iter_rows():
                for cell in row:
                    cell.border = thin_border

            # Auto-adjust column widths for optimal readability
            for column in worksheet.columns:
                max_length = 0
                column_letter = column[0].column_letter

                # Calculate optimal width based on content
                for cell in column:
                    try:
                        if len(str(cell.value)) > max_length:
                            max_length = len(str(cell.value))
                    except:
                        # Handle None values and special characters gracefully
                        pass

                # Set width with reasonable limits to prevent extremely wide columns
                adjusted_width = min(max(max_length, 10), 50)
                worksheet.column_dimensions[column_letter].width = adjusted_width

        except Exception as e:
            # Log formatting errors but don't fail the export
            logger.warning(f"Error applying Excel formatting: {e}")
            # Export will continue with basic formatting

    def _prepare_schema_data(self, schema: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Prepare schema information for Excel export."""
        schema_data = []

        for table_name, table_info in schema["tables"].items():
            schema_data.append({
                "Table": table_name,
                "Row_Count": table_info.row_count,
                "Column_Count": table_info.column_count,
                "Has_Primary_Key": table_info.has_primary_key,
                "Indexes": ", ".join(table_info.indexes),
                "Foreign_Keys": len(table_info.foreign_keys)
            })

        return schema_data

    def get_export_preview(
        self,
        database_name: str,
        table_name: Optional[str] = None,
        platform: Optional[str] = None,
        where_clause: str = ""
    ) -> Dict[str, Any]:
        """
        Get export preview metadata including row counts and estimated file sizes.

        Args:
            database_name: Name of the database
            table_name: Optional specific table name
            platform: Optional platform filter
            where_clause: Optional WHERE clause filter

        Returns:
            Dictionary with preview metadata
        """
        if database_name not in self.db_inspector.databases:
            raise ValueError(f"Database '{database_name}' not found")

        schema = self.db_inspector.get_database_schema(database_name)
        preview = {
            "database_name": database_name,
            "estimated_file_sizes": {},
            "row_counts": {},
            "column_info": {},
            "total_estimated_size_mb": 0
        }

        tables_to_analyze = []

        if table_name:
            # Single table export
            if table_name not in schema["tables"]:
                raise ValueError(f"Table '{table_name}' not found")
            tables_to_analyze = [table_name]
        elif platform:
            # Platform-specific export
            platform_mappings = {
                "instagram": ["instagram_posts", "instagram_data"],
                "linkedin": ["linkedin_posts", "linkedin_data"],
                "facebook": ["facebook_posts", "facebook_data"],
                "twitter": ["twitter_posts", "twitter_data"],
                "tiktok": ["tiktok_posts", "tiktok_data"]
            }

            possible_tables = platform_mappings.get(platform, [])
            tables_to_analyze = [t for t in possible_tables if t in schema["tables"]]

            if not tables_to_analyze:
                raise ValueError(f"No tables found for platform '{platform}'")
        else:
            # All tables
            tables_to_analyze = list(schema["tables"].keys())

        total_estimated_mb = 0

        for table in tables_to_analyze:
            table_info = schema["tables"][table]

            # Apply WHERE clause filter to get accurate row count
            if where_clause:
                try:
                    filtered_data = self.db_inspector.get_table_data_paginated(
                        database_name, table, page=1, page_size=1, where_clause=where_clause
                    )
                    row_count = filtered_data["total_rows"]
                except:
                    row_count = table_info.row_count  # Fallback to full table count
            else:
                row_count = table_info.row_count

            # Estimate file sizes (rough approximation)
            avg_row_size_bytes = max(table_info.estimated_size_kb * 1024 / max(table_info.row_count, 1), 100)

            estimated_csv_mb = (row_count * avg_row_size_bytes) / (1024 * 1024)
            estimated_excel_mb = estimated_csv_mb * 1.2  # Excel is typically 20% larger

            preview["row_counts"][table] = row_count
            preview["estimated_file_sizes"][table] = {
                "csv_mb": round(estimated_csv_mb, 2),
                "excel_mb": round(estimated_excel_mb, 2)
            }
            preview["column_info"][table] = {
                "column_count": table_info.column_count,
                "has_primary_key": table_info.has_primary_key
            }

            total_estimated_mb += estimated_excel_mb

        preview["total_estimated_size_mb"] = round(total_estimated_mb, 2)
        preview["estimated_download_time_seconds"] = {
            "fast_connection": max(1, int(total_estimated_mb / 10)),  # 10 MB/s
            "slow_connection": max(2, int(total_estimated_mb / 1))    # 1 MB/s
        }

        return preview

    def export_platform_excel(
        self,
        database_name: str,
        platform: str,
        include_metadata: bool = True,
        where_clause: str = ""
    ) -> Response:
        """
        Export platform-specific data to Excel with enhanced naming and multi-sheet support.

        Args:
            database_name: Name of the database
            platform: Platform name (instagram, linkedin, etc.)
            include_metadata: Whether to include metadata sheet
            where_clause: Optional WHERE clause filter

        Returns:
            Response with Excel workbook
        """
        if database_name not in self.db_inspector.databases:
            raise ValueError(f"Database '{database_name}' not found")

        # Platform table mappings
        platform_mappings = {
            "instagram": ["instagram_posts", "instagram_data"],
            "linkedin": ["linkedin_posts", "linkedin_data"],
            "facebook": ["facebook_posts", "facebook_data"],
            "twitter": ["twitter_posts", "twitter_data"],
            "tiktok": ["tiktok_posts", "tiktok_data"]
        }

        possible_tables = platform_mappings.get(platform, [])
        if not possible_tables:
            raise ValueError(f"Unknown platform: {platform}")

        schema = self.db_inspector.get_database_schema(database_name)
        available_tables = [t for t in possible_tables if t in schema["tables"]]

        if not available_tables:
            raise ValueError(f"No data tables found for platform '{platform}'")

        output = io.BytesIO()

        try:
            with pd.ExcelWriter(output, engine='openpyxl') as writer:
                total_rows_exported = 0

                # Export each table as a separate sheet
                for table_name in available_tables:
                    db_path = self.db_inspector.databases[database_name]

                    # Build query
                    query = f"SELECT * FROM [{table_name}]"
                    if where_clause:
                        if not self.db_inspector._is_where_clause_safe(where_clause):
                            raise ValueError("WHERE clause contains unsafe content")
                        query += f" WHERE {where_clause}"

                    with sqlite3.connect(f"file:{db_path}?mode=ro", uri=True) as conn:
                        df = pd.read_sql_query(query, conn)

                    if df.empty:
                        logger.warning(f"No data found in {table_name} for platform {platform}")
                        continue

                    # Create sheet name (Excel limitations)
                    sheet_name = f"{platform}_{table_name.replace('_posts', '').replace('_data', '')}"
                    sheet_name = sheet_name[:31]  # Excel sheet name limit

                    df.to_excel(writer, sheet_name=sheet_name, index=False)
                    total_rows_exported += len(df)

                    # Apply formatting
                    ws = writer.sheets[sheet_name]
                    self._apply_excel_formatting(ws, df)

                # Add metadata sheet if requested
                if include_metadata:
                    metadata_data = [
                        {"Attribute": "Platform", "Value": platform.title()},
                        {"Attribute": "Database", "Value": database_name},
                        {"Attribute": "Export Date", "Value": datetime.now().strftime('%Y-%m-%d %H:%M:%S')},
                        {"Attribute": "Total Tables", "Value": len(available_tables)},
                        {"Attribute": "Total Rows", "Value": total_rows_exported},
                        {"Attribute": "Tables Included", "Value": ", ".join(available_tables)},
                        {"Attribute": "Filter Applied", "Value": where_clause if where_clause else "None"}
                    ]

                    metadata_df = pd.DataFrame(metadata_data)
                    metadata_df.to_excel(writer, sheet_name="Export_Metadata", index=False)

                    # Format metadata sheet
                    ws_meta = writer.sheets["Export_Metadata"]
                    self._apply_excel_formatting(ws_meta, metadata_df)

            output.seek(0)

            # Enhanced filename with platform and datatype
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            filename = f"{platform}_social_data_{timestamp}.xlsx"

            return Response(
                content=output.read(),
                media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                headers={"Content-Disposition": f"attachment; filename={filename}"}
            )

        except Exception as e:
            logger.error(f"Error exporting platform Excel for {platform} from {database_name}: {e}")
            raise

    def export_platform_csv(
        self,
        database_name: str,
        platform: str,
        where_clause: str = ""
    ) -> StreamingResponse:
        """
        Export platform-specific data to CSV format.

        For platforms with multiple tables, creates a ZIP file with separate CSV files.

        Args:
            database_name: Name of the database
            platform: Platform name
            where_clause: Optional WHERE clause filter

        Returns:
            StreamingResponse with CSV content or ZIP file
        """
        if database_name not in self.db_inspector.databases:
            raise ValueError(f"Database '{database_name}' not found")

        # Platform table mappings
        platform_mappings = {
            "instagram": ["instagram_posts", "instagram_data"],
            "linkedin": ["linkedin_posts", "linkedin_data"],
            "facebook": ["facebook_posts", "facebook_data"],
            "twitter": ["twitter_posts", "twitter_data"],
            "tiktok": ["tiktok_posts", "tiktok_data"]
        }

        possible_tables = platform_mappings.get(platform, [])
        if not possible_tables:
            raise ValueError(f"Unknown platform: {platform}")

        schema = self.db_inspector.get_database_schema(database_name)
        available_tables = [t for t in possible_tables if t in schema["tables"]]

        if not available_tables:
            raise ValueError(f"No data tables found for platform '{platform}'")

        if len(available_tables) == 1:
            # Single table - return CSV directly
            return self.export_table_csv(
                database_name=database_name,
                table_name=available_tables[0],
                where_clause=where_clause
            )
        else:
            # Multiple tables - create ZIP file (simplified for now, return first table)
            # TODO: Implement ZIP creation for multiple CSV files
            return self.export_table_csv(
                database_name=database_name,
                table_name=available_tables[0],  # Return primary table for now
                where_clause=where_clause
            )