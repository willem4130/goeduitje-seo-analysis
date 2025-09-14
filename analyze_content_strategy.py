#!/usr/bin/env python3
"""
Analyze GoedUitje content strategy files to extract key insights for Facebook post generation.
"""

import pandas as pd
import docx
from pathlib import Path
import json
from typing import Dict, List, Any

def read_excel_file(file_path: str) -> Dict[str, Any]:
    """Read and analyze the Excel content strategy file."""
    try:
        # Read all sheets from the Excel file
        excel_data = pd.read_excel(file_path, sheet_name=None)

        analysis = {
            "sheets": list(excel_data.keys()),
            "content": {}
        }

        for sheet_name, df in excel_data.items():
            print(f"\n=== Sheet: {sheet_name} ===")
            print(f"Shape: {df.shape}")
            print(f"Columns: {list(df.columns)}")

            # Store sheet data
            analysis["content"][sheet_name] = {
                "shape": df.shape,
                "columns": list(df.columns),
                "data": df.to_dict('records') if len(df) < 100 else df.head(20).to_dict('records')
            }

            # Display first few rows for inspection
            print("\nFirst few rows:")
            print(df.head())

        return analysis

    except Exception as e:
        return {"error": f"Failed to read Excel file: {str(e)}"}

def read_word_file(file_path: str) -> Dict[str, Any]:
    """Read and analyze the Word document with Facebook post feedback."""
    try:
        doc = docx.Document(file_path)

        analysis = {
            "paragraphs": [],
            "tables": [],
            "total_paragraphs": len(doc.paragraphs)
        }

        # Extract all paragraphs
        for i, paragraph in enumerate(doc.paragraphs):
            if paragraph.text.strip():
                analysis["paragraphs"].append({
                    "index": i,
                    "text": paragraph.text.strip()
                })

        # Extract all tables if any
        for i, table in enumerate(doc.tables):
            table_data = []
            for row in table.rows:
                row_data = []
                for cell in row.cells:
                    row_data.append(cell.text.strip())
                table_data.append(row_data)

            analysis["tables"].append({
                "table_index": i,
                "data": table_data
            })

        return analysis

    except Exception as e:
        return {"error": f"Failed to read Word file: {str(e)}"}

def extract_content_insights(excel_analysis: Dict, word_analysis: Dict) -> Dict[str, Any]:
    """Extract key insights from both files for content strategy."""
    insights = {
        "content_pillars": [],
        "target_audience": [],
        "messaging_themes": [],
        "seasonal_content": [],
        "feedback_patterns": [],
        "post_recommendations": []
    }

    # Analyze Excel data for strategy elements
    if "content" in excel_analysis:
        for sheet_name, sheet_data in excel_analysis["content"].items():
            print(f"\nAnalyzing sheet: {sheet_name}")

            # Look for content pillars, themes, audiences in column names and data
            columns = sheet_data.get("columns", [])
            data_records = sheet_data.get("data", [])

            # Check for common strategy keywords in columns
            strategy_keywords = [
                "content", "pillar", "theme", "audience", "target",
                "message", "topic", "category", "type", "goal"
            ]

            relevant_columns = []
            for col in columns:
                if any(keyword in col.lower() for keyword in strategy_keywords):
                    relevant_columns.append(col)

            if relevant_columns:
                insights["content_pillars"].extend([f"{sheet_name}: {col}" for col in relevant_columns])

    # Analyze Word document for feedback patterns
    if "paragraphs" in word_analysis:
        feedback_text = " ".join([p["text"] for p in word_analysis["paragraphs"]])

        # Look for common feedback themes
        feedback_keywords = [
            "goed", "slecht", "beter", "meer", "minder", "aandacht",
            "engagement", "likes", "comments", "shares", "reach"
        ]

        for keyword in feedback_keywords:
            if keyword.lower() in feedback_text.lower():
                # Find sentences containing this keyword
                sentences = feedback_text.split('.')
                relevant_sentences = [s.strip() for s in sentences if keyword.lower() in s.lower()]
                if relevant_sentences:
                    insights["feedback_patterns"].extend(relevant_sentences[:3])  # Limit to 3 examples

    return insights

def main():
    """Main analysis function."""
    base_path = "/Users/willemvandenberg/Development/GoedUitje/Social_Analyses/Input"

    excel_file = Path(base_path) / "Goeduitje content strategie_2025.09.04.xlsx"
    word_file = Path(base_path) / "Opmerkingen Facebook posts Willem_2025.09.04.docx"

    print("=== GOEDUITJE CONTENT STRATEGY ANALYSIS ===\n")

    # Analyze Excel file
    print("1. Analyzing Excel content strategy file...")
    excel_analysis = read_excel_file(str(excel_file))

    print("\n" + "="*60 + "\n")

    # Analyze Word file
    print("2. Analyzing Word feedback file...")
    word_analysis = read_word_file(str(word_file))

    if "paragraphs" in word_analysis:
        print(f"\nFound {len(word_analysis['paragraphs'])} paragraphs with content")
        print("\nFirst few paragraphs:")
        for p in word_analysis["paragraphs"][:5]:
            print(f"- {p['text'][:100]}...")

    print("\n" + "="*60 + "\n")

    # Extract insights
    print("3. Extracting content strategy insights...")
    insights = extract_content_insights(excel_analysis, word_analysis)

    print("\n=== CONTENT STRATEGY INSIGHTS ===")
    for key, value in insights.items():
        if value:
            print(f"\n{key.upper().replace('_', ' ')}:")
            for item in value[:5]:  # Limit output
                print(f"  - {item}")

    # Save detailed analysis to file
    output_file = "/Users/willemvandenberg/Development/GoedUitje/Social_Analyses/content_strategy_analysis.json"

    full_analysis = {
        "excel_analysis": excel_analysis,
        "word_analysis": word_analysis,
        "insights": insights
    }

    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(full_analysis, f, indent=2, ensure_ascii=False)

    print(f"\n=== ANALYSIS COMPLETE ===")
    print(f"Detailed results saved to: {output_file}")

    return full_analysis

if __name__ == "__main__":
    result = main()