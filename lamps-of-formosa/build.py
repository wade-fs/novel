#!/usr/bin/env python3
import os
import re
import subprocess
import sys
from pathlib import Path

# Paths
base_dir = Path(__file__).parent.resolve()
chapter_dir = base_dir / "chapter"
content_file = chapter_dir / "Content.md"
book_file = base_dir / "book.md"
pdf_file = base_dir / "lamps-of-formosa.pdf"
css_file = base_dir / "style.css"

def compile_book_markdown():
    print("Step 1: Reading chapter/Content.md...")
    if not content_file.exists():
        print(f"Error: Content file not found at {content_file}", file=sys.stderr)
        return False
        
    content = content_file.read_text(encoding="utf-8")
    
    # Parse all links in order to find the chapter files
    # Link pattern is [display text](relative path)
    links = re.findall(r'\[([^\]]+)\]\(([^)]+)\)', content)
    print(f"Found {len(links)} chapter links in Content.md")
    
    resolved_paths = []
    for display, rel_path in links:
        abs_path = (chapter_dir / rel_path).resolve()
        if not abs_path.exists():
            print(f"Error: Chapter file not found: {abs_path}", file=sys.stderr)
            return False
        resolved_paths.append((display, abs_path))
        
    # Reconstruct Content.md replacing link targets with #anchor-N
    toc_lines = []
    anchor_counter = 0
    for line in content.splitlines():
        # Check if line contains a markdown link
        m = re.search(r'\[([^\]]+)\]\(([^)]+)\)', line)
        if m:
            anchor_counter += 1
            # Replace target with #anchor-anchor_counter
            new_line = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', rf'[\1](#anchor-{anchor_counter})', line)
            toc_lines.append(new_line)
        else:
            toc_lines.append(line)
            
    new_toc = "\n".join(toc_lines)
    
    # Concatenate all chapter contents with anchor labels and page breaks
    compiled_parts = []
    cover_file = base_dir / "cover.jpg"
    if cover_file.exists():
        cover_markdown = '<div class="cover-page">\n\n![Cover](cover.jpg)\n\n</div>'
        compiled_parts.append(cover_markdown)
    new_toc_wrapped = f'<div class="toc-list">\n\n{new_toc}\n\n</div>'
    compiled_parts.append(new_toc_wrapped)
    nav_start_marker = "<!-- START_NAV -->"
    nav_end_marker = "<!-- END_NAV -->"
    nav_pattern = re.compile(rf"\n*\s*---\s*\n*\s*{re.escape(nav_start_marker)}.*?{re.escape(nav_end_marker)}\s*\n*", re.DOTALL)
    
    for i, (display, path) in enumerate(resolved_paths, 1):
        file_content = path.read_text(encoding="utf-8").strip()
        
        # Clean navigation links for PDF
        file_content = nav_pattern.sub("", file_content).strip()
        
        # Fix image paths: replace relative traversal (e.g. ../../docs/) with root-relative docs/
        file_content = re.sub(r'!\[([^\]]*)\]\((?:\.\./)+docs/', r'![\1](docs/', file_content)
        
        # Inject the Pandoc attribute target {#anchor-N} into the first H1 header
        # to ensure TOC links jump directly to the chapter page in PDF
        match = re.search(r'^#\s+(.+)$', file_content, flags=re.MULTILINE)
        if match:
            # Replace only the first occurrence of H1 header
            file_content = re.sub(
                r'^#\s+(.+)$', 
                rf'# \1 {{#anchor-{i}}}', 
                file_content, 
                count=1, 
                flags=re.MULTILINE
            )
            part = f"{file_content}\n\n<div style=\"page-break-after: always;\"></div>"
        else:
            # Fallback: Prepend a raw HTML anchor if no H1 header exists
            part = f"<a name=\"anchor-{i}\"></a>\n\n{file_content}\n\n<div style=\"page-break-after: always;\"></div>"
            
        compiled_parts.append(part)
        
    final_content = "\n\n".join(compiled_parts) + "\n"
    
    print(f"Writing compiled book to {book_file}...")
    book_file.write_text(final_content, encoding="utf-8")
    print("book.md successfully compiled!")
    return True

def compile_pdf():
    print("Step 2: Compiling book.md to PDF via Pandoc/WeasyPrint...")
    
    # Command arguments for Pandoc with WeasyPrint engine
    cmd = [
        "pandoc",
        str(book_file),
        "-o", str(pdf_file),
        "--pdf-engine=weasyprint",
        "--css", str(css_file)
    ]
    
    try:
        # Run command
        result = subprocess.run(cmd, check=True, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        print("PDF compilation completed successfully!")
        print(f"Output saved to: {pdf_file}")
        return True
    except subprocess.CalledProcessError as e:
        print("Error compiling PDF:", file=sys.stderr)
        print(e.stderr, file=sys.stderr)
        return False

def main():
    if compile_book_markdown():
        compile_pdf()

if __name__ == "__main__":
    main()
