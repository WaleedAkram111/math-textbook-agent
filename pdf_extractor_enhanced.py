"""
Enhanced PDF Math Extractor with Page Range Support
Allows processing specific chapters or page ranges from large textbooks
"""

import os
import re
import json
import logging
from typing import Dict, List, Optional, Tuple, Union
from pathlib import Path
from dataclasses import dataclass

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@dataclass
class PageRange:
    """Represents a range of pages to process"""
    start: int
    end: int
    chapter_name: Optional[str] = None
    
    def __str__(self):
        if self.chapter_name:
            return f"{self.chapter_name} (pages {self.start}-{self.end})"
        return f"Pages {self.start}-{self.end}"

class EnhancedPDFExtractor:
    """Enhanced PDF extractor with page range and chapter support"""
    
    def __init__(self):
        self.libraries_available = {}
        self.try_import_libraries()
    
    def try_import_libraries(self):
        """Try to import PDF processing libraries"""
        try:
            import PyPDF2
            self.libraries_available['PyPDF2'] = True
            self.PyPDF2 = PyPDF2
            logger.info("PyPDF2 available")
        except ImportError:
            self.libraries_available['PyPDF2'] = False
            logger.warning("PyPDF2 not available. Install with: pip install PyPDF2")
        
        try:
            import pdfplumber
            self.libraries_available['pdfplumber'] = True
            self.pdfplumber = pdfplumber
            logger.info("pdfplumber available")
        except ImportError:
            self.libraries_available['pdfplumber'] = False
            logger.warning("pdfplumber not available. Install with: pip install pdfplumber")
        
        try:
            import fitz  # PyMuPDF
            self.libraries_available['pymupdf'] = True
            self.fitz = fitz
            logger.info("PyMuPDF available")
        except ImportError:
            self.libraries_available['pymupdf'] = False
            logger.warning("PyMuPDF not available. Install with: pip install PyMuPDF")
    
    def extract_page_range(self, 
                          pdf_path: str, 
                          start_page: int, 
                          end_page: int,
                          method: str = 'auto') -> Dict:
        """
        Extract text from specific page range in PDF
        
        Args:
            pdf_path: Path to PDF file
            start_page: Starting page number (1-indexed)
            end_page: Ending page number (inclusive)
            method: Extraction method ('pypdf2', 'pdfplumber', 'pymupdf', or 'auto')
        
        Returns:
            Dictionary with extracted text and metadata
        """
        logger.info(f"Extracting pages {start_page}-{end_page} from {pdf_path}")
        
        result = {
            'text': '',
            'pages': [],
            'metadata': {
                'start_page': start_page,
                'end_page': end_page,
                'total_pages_extracted': end_page - start_page + 1
            },
            'extraction_method': None
        }
        
        # Determine extraction method
        if method == 'auto':
            methods = ['pymupdf', 'pdfplumber', 'pypdf2']
            for m in methods:
                if self.libraries_available.get(m, False):
                    method = m
                    break
        
        # Extract based on method
        if method == 'pymupdf' and self.libraries_available.get('pymupdf', False):
            result = self._extract_range_pymupdf(pdf_path, start_page, end_page)
        elif method == 'pdfplumber' and self.libraries_available.get('pdfplumber', False):
            result = self._extract_range_pdfplumber(pdf_path, start_page, end_page)
        elif method == 'pypdf2' and self.libraries_available.get('PyPDF2', False):
            result = self._extract_range_pypdf2(pdf_path, start_page, end_page)
        else:
            logger.error(f"No suitable PDF extraction library available for method: {method}")
            raise ValueError(f"PDF extraction library not available: {method}")
        
        # Clean mathematical text
        result['text'] = self._clean_mathematical_text(result['text'])
        
        logger.info(f"Successfully extracted {len(result['pages'])} pages")
        return result
    
    def _extract_range_pymupdf(self, pdf_path: str, start_page: int, end_page: int) -> Dict:
        """Extract page range using PyMuPDF"""
        result = {
            'text': '',
            'pages': [],
            'metadata': {
                'start_page': start_page,
                'end_page': end_page
            },
            'extraction_method': 'pymupdf'
        }
        
        try:
            doc = self.fitz.open(pdf_path)
            total_pages = len(doc)
            
            # Validate page range
            start_idx = max(0, start_page - 1)  # Convert to 0-indexed
            end_idx = min(total_pages - 1, end_page - 1)
            
            result['metadata']['total_pages_in_pdf'] = total_pages
            result['metadata']['actual_pages_extracted'] = end_idx - start_idx + 1
            
            full_text = []
            for page_num in range(start_idx, end_idx + 1):
                page = doc[page_num]
                page_text = page.get_text()
                
                # Store individual page
                result['pages'].append({
                    'page_number': page_num + 1,  # Convert back to 1-indexed
                    'text': page_text,
                    'char_count': len(page_text)
                })
                
                full_text.append(f"[Page {page_num + 1}]\n{page_text}")
            
            result['text'] = '\n'.join(full_text)
            doc.close()
            
        except Exception as e:
            logger.error(f"Error extracting with PyMuPDF: {e}")
            raise
        
        return result
    
    def _extract_range_pdfplumber(self, pdf_path: str, start_page: int, end_page: int) -> Dict:
        """Extract page range using pdfplumber"""
        result = {
            'text': '',
            'pages': [],
            'metadata': {
                'start_page': start_page,
                'end_page': end_page
            },
            'extraction_method': 'pdfplumber'
        }
        
        try:
            with self.pdfplumber.open(pdf_path) as pdf:
                total_pages = len(pdf.pages)
                
                # Validate page range
                start_idx = max(0, start_page - 1)
                end_idx = min(total_pages - 1, end_page - 1)
                
                result['metadata']['total_pages_in_pdf'] = total_pages
                result['metadata']['actual_pages_extracted'] = end_idx - start_idx + 1
                
                full_text = []
                for page_num in range(start_idx, end_idx + 1):
                    page = pdf.pages[page_num]
                    page_text = page.extract_text() or ''
                    
                    # Check for tables
                    tables = page.extract_tables()
                    
                    result['pages'].append({
                        'page_number': page_num + 1,
                        'text': page_text,
                        'char_count': len(page_text),
                        'has_tables': bool(tables)
                    })
                    
                    full_text.append(f"[Page {page_num + 1}]\n{page_text}")
                
                result['text'] = '\n'.join(full_text)
                
        except Exception as e:
            logger.error(f"Error extracting with pdfplumber: {e}")
            raise
        
        return result
    
    def _extract_range_pypdf2(self, pdf_path: str, start_page: int, end_page: int) -> Dict:
        """Extract page range using PyPDF2"""
        result = {
            'text': '',
            'pages': [],
            'metadata': {
                'start_page': start_page,
                'end_page': end_page
            },
            'extraction_method': 'pypdf2'
        }
        
        try:
            with open(pdf_path, 'rb') as file:
                reader = self.PyPDF2.PdfReader(file)
                total_pages = len(reader.pages)
                
                # Validate page range
                start_idx = max(0, start_page - 1)
                end_idx = min(total_pages - 1, end_page - 1)
                
                result['metadata']['total_pages_in_pdf'] = total_pages
                result['metadata']['actual_pages_extracted'] = end_idx - start_idx + 1
                
                full_text = []
                for page_num in range(start_idx, end_idx + 1):
                    page = reader.pages[page_num]
                    page_text = page.extract_text()
                    
                    result['pages'].append({
                        'page_number': page_num + 1,
                        'text': page_text,
                        'char_count': len(page_text)
                    })
                    
                    full_text.append(f"[Page {page_num + 1}]\n{page_text}")
                
                result['text'] = '\n'.join(full_text)
                
        except Exception as e:
            logger.error(f"Error extracting with PyPDF2: {e}")
            raise
        
        return result
    
    def detect_chapters(self, pdf_path: str, sample_pages: int = 10) -> List[Dict]:
        """
        Automatically detect chapter boundaries in PDF
        
        Args:
            pdf_path: Path to PDF file
            sample_pages: Number of pages to sample for chapter detection
        
        Returns:
            List of detected chapters with page ranges
        """
        chapters = []
        
        try:
            # Extract first few pages to detect pattern
            sample = self.extract_page_range(pdf_path, 1, sample_pages)
            
            # Common chapter patterns
            patterns = [
                r'Chapter\s+(\d+)[:\s]+([^\n]+)',
                r'CHAPTER\s+(\d+)[:\s]+([^\n]+)',
                r'(\d+)\.\s+([A-Z][^\n]+)',  # "1. Introduction"
                r'Part\s+(\d+)[:\s]+([^\n]+)',
            ]
            
            for page in sample['pages']:
                for pattern in patterns:
                    matches = re.finditer(pattern, page['text'], re.MULTILINE)
                    for match in matches:
                        chapter_num = match.group(1)
                        chapter_title = match.group(2).strip()
                        chapters.append({
                            'number': int(chapter_num),
                            'title': chapter_title,
                            'page': page['page_number']
                        })
            
            # Sort by chapter number
            chapters.sort(key=lambda x: x['number'])
            
            # Estimate page ranges
            for i in range(len(chapters)):
                if i < len(chapters) - 1:
                    chapters[i]['end_page'] = chapters[i + 1]['page'] - 1
                else:
                    # For last chapter, we need to check total pages
                    chapters[i]['end_page'] = None  # Will need to be set manually
            
        except Exception as e:
            logger.error(f"Error detecting chapters: {e}")
        
        return chapters
    
    def extract_chapter(self, pdf_path: str, chapter_start: int, chapter_end: int, 
                       chapter_name: Optional[str] = None) -> Dict:
        """
        Extract a specific chapter by page range
        
        Args:
            pdf_path: Path to PDF file
            chapter_start: First page of chapter
            chapter_end: Last page of chapter
            chapter_name: Optional chapter name/title
        
        Returns:
            Extracted chapter content
        """
        logger.info(f"Extracting chapter: {chapter_name if chapter_name else f'pages {chapter_start}-{chapter_end}'}")
        
        result = self.extract_page_range(pdf_path, chapter_start, chapter_end)
        
        if chapter_name:
            result['metadata']['chapter_name'] = chapter_name
        
        return result
    
    def _clean_mathematical_text(self, text: str) -> str:
        """Clean and normalize mathematical notation in extracted text"""
        
        # Common OCR errors and mathematical symbol replacements
        replacements = {
            'ﬁ': 'fi', 'ﬂ': 'fl', 'ﬀ': 'ff',
            '−': '-', '×': '*', '÷': '/',
            '≤': '<=', '≥': '>=', '≠': '!=',
            '∈': 'in', '∉': 'not in',
            '⊂': 'subset', '⊆': 'subseteq',
            '∪': 'union', '∩': 'intersection',
            '∀': 'for all', '∃': 'exists',
            '∅': 'empty set', '∞': 'infinity',
            '∇': 'nabla', '∂': 'partial',
            '∫': 'integral', '∑': 'sum', '∏': 'product',
            '√': 'sqrt',
        }
        
        for old, new in replacements.items():
            text = text.replace(old, new)
        
        # Fix spacing around mathematical operators
        text = re.sub(r'([=<>+\-*/])', r' \1 ', text)
        text = re.sub(r'\s+', ' ', text)
        
        return text
    
    def get_pdf_info(self, pdf_path: str) -> Dict:
        """Get basic information about PDF without extracting all content"""
        info = {
            'total_pages': 0,
            'file_size': os.path.getsize(pdf_path),
            'file_size_mb': round(os.path.getsize(pdf_path) / (1024 * 1024), 2)
        }
        
        try:
            if self.libraries_available.get('pymupdf', False):
                doc = self.fitz.open(pdf_path)
                info['total_pages'] = len(doc)
                doc.close()
            elif self.libraries_available.get('PyPDF2', False):
                with open(pdf_path, 'rb') as file:
                    reader = self.PyPDF2.PdfReader(file)
                    info['total_pages'] = len(reader.pages)
        except Exception as e:
            logger.error(f"Error getting PDF info: {e}")
        
        return info

class ChapterProcessor:
    """Processes specific chapters or page ranges from textbooks"""
    
    def __init__(self):
        self.extractor = EnhancedPDFExtractor()
        self.current_pdf = None
        self.pdf_info = None
    
    def load_pdf_info(self, pdf_path: str) -> Dict:
        """Load PDF and get basic information"""
        self.current_pdf = pdf_path
        self.pdf_info = self.extractor.get_pdf_info(pdf_path)
        
        logger.info(f"PDF loaded: {self.pdf_info['total_pages']} pages, {self.pdf_info['file_size_mb']} MB")
        return self.pdf_info
    
    def process_chapter_range(self, pdf_path: str, start_page: int, end_page: int,
                            output_file: Optional[str] = None) -> Dict:
        """
        Process a specific chapter by page range
        
        Args:
            pdf_path: Path to PDF file
            start_page: Starting page (1-indexed)
            end_page: Ending page (inclusive)
            output_file: Optional file to save extracted text
        
        Returns:
            Processing results
        """
        # Extract the chapter
        chapter_content = self.extractor.extract_chapter(
            pdf_path, start_page, end_page,
            chapter_name=f"Chapter (Pages {start_page}-{end_page})"
        )
        
        # Save to file if requested
        if output_file:
            with open(output_file, 'w', encoding='utf-8') as f:
                f.write(chapter_content['text'])
            logger.info(f"Chapter saved to {output_file}")
        
        # Process with math textbook agent
        from math_textbook_agent import MathTextbookAgent
        
        # Save to temporary file for processing
        temp_file = f"temp_chapter_{start_page}_{end_page}.txt"
        with open(temp_file, 'w', encoding='utf-8') as f:
            f.write(chapter_content['text'])
        
        # Process with agent
        agent = MathTextbookAgent()
        analysis = agent.process_textbook(temp_file)
        
        # Clean up temp file
        os.remove(temp_file)
        
        # Add page range info
        analysis['page_range'] = {
            'start': start_page,
            'end': end_page,
            'total_pages': end_page - start_page + 1
        }
        
        return analysis
    
    def interactive_chapter_selection(self, pdf_path: str) -> List[PageRange]:
        """
        Interactive mode to select chapters to process
        
        Returns:
            List of PageRange objects to process
        """
        info = self.load_pdf_info(pdf_path)
        
        print(f"\n📚 PDF Information:")
        print(f"   Total pages: {info['total_pages']}")
        print(f"   File size: {info['file_size_mb']} MB")
        
        # Try to detect chapters
        print("\n🔍 Attempting to detect chapters...")
        chapters = self.extractor.detect_chapters(pdf_path, sample_pages=20)
        
        if chapters:
            print(f"\n📖 Detected {len(chapters)} chapters:")
            for ch in chapters:
                end_page = ch.get('end_page', '?')
                print(f"   Chapter {ch['number']}: {ch['title']} (page {ch['page']}-{end_page})")
        
        # Get user input
        ranges = []
        print("\n" + "="*50)
        print("Enter page ranges to process (or 'done' to finish):")
        print("Format: start-end [optional name]")
        print("Example: 14-34 Chapter 1")
        print("Example: 35-67")
        print("="*50)
        
        while True:
            user_input = input("\nPage range: ").strip()
            
            if user_input.lower() in ['done', 'quit', 'exit']:
                break
            
            # Parse input
            match = re.match(r'(\d+)-(\d+)\s*(.*)?', user_input)
            if match:
                start = int(match.group(1))
                end = int(match.group(2))
                name = match.group(3).strip() if match.group(3) else None
                
                if start <= end and start > 0 and end <= info['total_pages']:
                    page_range = PageRange(start, end, name)
                    ranges.append(page_range)
                    print(f"✓ Added: {page_range}")
                else:
                    print(f"❌ Invalid range. Must be between 1 and {info['total_pages']}")
            else:
                print("❌ Invalid format. Use: start-end [optional name]")
        
        return ranges

def create_test_script():
    """Create a test script for processing specific chapters"""
    
    test_script = '''#!/usr/bin/env python3
"""
Test Script for Processing Specific Chapters from Large PDFs
"""

import sys
import json
from pathlib import Path

# Import the enhanced extractor
from pdf_extractor_enhanced import ChapterProcessor, PageRange

def test_single_chapter(pdf_path: str, start_page: int, end_page: int):
    """Test processing a single chapter"""
    
    print(f"\\n{'='*60}")
    print(f"Processing Chapter: Pages {start_page}-{end_page}")
    print(f"{'='*60}")
    
    processor = ChapterProcessor()
    
    # Load PDF info
    info = processor.load_pdf_info(pdf_path)
    print(f"\\nPDF: {Path(pdf_path).name}")
    print(f"Total pages: {info['total_pages']}")
    print(f"Processing pages {start_page} to {end_page} ({end_page-start_page+1} pages)")
    
    # Process the chapter
    output_file = f"chapter_{start_page}_{end_page}_extracted.txt"
    results = processor.process_chapter_range(
        pdf_path, 
        start_page, 
        end_page,
        output_file=output_file
    )
    
    # Display results
    print(f"\\n📊 Analysis Results:")
    print(f"   Chapters found: {results.get('total_chapters', 0)}")
    
    if 'chapters' in results:
        for ch_num, ch_info in results['chapters'].items():
            print(f"\\n   Chapter {ch_num}: {ch_info['title']}")
            print(f"      - Definitions: {ch_info['num_definitions']}")
            print(f"      - Theorems: {ch_info['num_theorems']}")
            print(f"      - Key concepts: {', '.join(ch_info['key_concepts'][:3])}")
    
    # Save full analysis
    analysis_file = f"chapter_{start_page}_{end_page}_analysis.json"
    with open(analysis_file, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2)
    
    print(f"\\n✅ Files created:")
    print(f"   - {output_file} (extracted text)")
    print(f"   - {analysis_file} (full analysis)")
    
    return results

def main():
    """Main function for testing"""
    
    print("\\n" + "="*60)
    print("PDF Chapter Processor - Test Mode")
    print("="*60)
    
    # Check command line arguments
    if len(sys.argv) < 2:
        print("\\nUsage:")
        print("  python test_chapter.py <pdf_file> [start_page] [end_page]")
        print("\\nExample:")
        print("  python test_chapter.py textbook.pdf 14 34")
        print("\\nInteractive mode:")
        print("  python test_chapter.py textbook.pdf")
        sys.exit(1)
    
    pdf_path = sys.argv[1]
    
    # Check if file exists
    if not Path(pdf_path).exists():
        print(f"Error: File not found: {pdf_path}")
        sys.exit(1)
    
    if len(sys.argv) >= 4:
        # Direct mode with specified pages
        start_page = int(sys.argv[2])
        end_page = int(sys.argv[3])
        test_single_chapter(pdf_path, start_page, end_page)
    else:
        # Interactive mode
        processor = ChapterProcessor()
        ranges = processor.interactive_chapter_selection(pdf_path)
        
        if ranges:
            print(f"\\n🚀 Processing {len(ranges)} chapter(s)...")
            for page_range in ranges:
                test_single_chapter(pdf_path, page_range.start, page_range.end)
        else:
            print("No chapters selected.")

if __name__ == "__main__":
    main()
'''
    
    return test_script

# Save the test script
if __name__ == "__main__":
    # Create test script file
    test_script = create_test_script()
    with open('test_chapter.py', 'w') as f:
        f.write(test_script)
    
    print("Enhanced PDF Extractor with Chapter Support")
    print("=" * 50)
    print("\nFeatures:")
    print("  ✓ Extract specific page ranges")
    print("  ✓ Automatic chapter detection")
    print("  ✓ Process large PDFs in chunks")
    print("  ✓ Interactive chapter selection")
    print("\nUsage:")
    print("  python test_chapter.py your_textbook.pdf 14 34")
    print("\nOr interactive mode:")
    print("  python test_chapter.py your_textbook.pdf")
