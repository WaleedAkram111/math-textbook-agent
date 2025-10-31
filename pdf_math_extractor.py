"""
PDF Processing Module for Mathematical Textbooks
Handles PDF extraction, OCR for mathematical content, and LaTeX parsing
"""

import os
import re
import json
from typing import Dict, List, Optional, Tuple
from pathlib import Path
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class PDFMathExtractor:
    """Extract mathematical content from PDF files"""
    
    def __init__(self):
        self.try_import_libraries()
    
    def try_import_libraries(self):
        """Try to import PDF processing libraries"""
        self.libraries_available = {}
        
        try:
            import PyPDF2
            self.libraries_available['PyPDF2'] = True
            self.PyPDF2 = PyPDF2
        except ImportError:
            self.libraries_available['PyPDF2'] = False
            logger.warning("PyPDF2 not available. Install with: pip install PyPDF2")
        
        try:
            import pdfplumber
            self.libraries_available['pdfplumber'] = True
            self.pdfplumber = pdfplumber
        except ImportError:
            self.libraries_available['pdfplumber'] = False
            logger.warning("pdfplumber not available. Install with: pip install pdfplumber")
        
        try:
            import fitz  # PyMuPDF
            self.libraries_available['pymupdf'] = True
            self.fitz = fitz
        except ImportError:
            self.libraries_available['pymupdf'] = False
            logger.warning("PyMuPDF not available. Install with: pip install PyMuPDF")
    
    def extract_text_from_pdf(self, pdf_path: str, method: str = 'auto') -> Dict:
        """
        Extract text from PDF using available libraries
        
        Args:
            pdf_path: Path to the PDF file
            method: Extraction method ('pypdf2', 'pdfplumber', 'pymupdf', or 'auto')
        
        Returns:
            Dictionary with extracted text and metadata
        """
        result = {
            'text': '',
            'pages': [],
            'metadata': {},
            'extraction_method': None
        }
        
        if method == 'auto':
            # Try methods in order of quality for mathematical content
            methods = ['pymupdf', 'pdfplumber', 'pypdf2']
            for m in methods:
                if self.libraries_available.get(m, False):
                    method = m
                    break
        
        if method == 'pymupdf' and self.libraries_available.get('pymupdf', False):
            result = self._extract_with_pymupdf(pdf_path)
        elif method == 'pdfplumber' and self.libraries_available.get('pdfplumber', False):
            result = self._extract_with_pdfplumber(pdf_path)
        elif method == 'pypdf2' and self.libraries_available.get('PyPDF2', False):
            result = self._extract_with_pypdf2(pdf_path)
        else:
            logger.error(f"No suitable PDF extraction library available for method: {method}")
            result['text'] = self._fallback_extraction(pdf_path)
        
        # Post-process mathematical notation
        result['text'] = self._clean_mathematical_text(result['text'])
        
        return result
    
    def _extract_with_pymupdf(self, pdf_path: str) -> Dict:
        """Extract using PyMuPDF (best for mathematical content)"""
        result = {
            'text': '',
            'pages': [],
            'metadata': {},
            'extraction_method': 'pymupdf'
        }
        
        try:
            doc = self.fitz.open(pdf_path)
            result['metadata']['total_pages'] = len(doc)
            
            full_text = []
            for page_num, page in enumerate(doc, 1):
                page_text = page.get_text()
                result['pages'].append({
                    'page_number': page_num,
                    'text': page_text
                })
                full_text.append(f"[Page {page_num}]\n{page_text}")
            
            result['text'] = '\n'.join(full_text)
            doc.close()
            
        except Exception as e:
            logger.error(f"Error extracting with PyMuPDF: {e}")
        
        return result
    
    def _extract_with_pdfplumber(self, pdf_path: str) -> Dict:
        """Extract using pdfplumber (good for tables and structure)"""
        result = {
            'text': '',
            'pages': [],
            'metadata': {},
            'extraction_method': 'pdfplumber'
        }
        
        try:
            with self.pdfplumber.open(pdf_path) as pdf:
                result['metadata']['total_pages'] = len(pdf.pages)
                
                full_text = []
                for page_num, page in enumerate(pdf.pages, 1):
                    page_text = page.extract_text() or ''
                    
                    # Also try to extract tables
                    tables = page.extract_tables()
                    if tables:
                        page_text += '\n[Tables found on this page]\n'
                    
                    result['pages'].append({
                        'page_number': page_num,
                        'text': page_text,
                        'tables': tables if tables else None
                    })
                    full_text.append(f"[Page {page_num}]\n{page_text}")
                
                result['text'] = '\n'.join(full_text)
                
        except Exception as e:
            logger.error(f"Error extracting with pdfplumber: {e}")
        
        return result
    
    def _extract_with_pypdf2(self, pdf_path: str) -> Dict:
        """Extract using PyPDF2 (basic extraction)"""
        result = {
            'text': '',
            'pages': [],
            'metadata': {},
            'extraction_method': 'pypdf2'
        }
        
        try:
            with open(pdf_path, 'rb') as file:
                reader = self.PyPDF2.PdfReader(file)
                result['metadata']['total_pages'] = len(reader.pages)
                
                full_text = []
                for page_num, page in enumerate(reader.pages, 1):
                    page_text = page.extract_text()
                    result['pages'].append({
                        'page_number': page_num,
                        'text': page_text
                    })
                    full_text.append(f"[Page {page_num}]\n{page_text}")
                
                result['text'] = '\n'.join(full_text)
                
        except Exception as e:
            logger.error(f"Error extracting with PyPDF2: {e}")
        
        return result
    
    def _fallback_extraction(self, pdf_path: str) -> str:
        """Fallback method using system commands"""
        try:
            # Try using pdftotext if available
            import subprocess
            result = subprocess.run(
                ['pdftotext', pdf_path, '-'],
                capture_output=True,
                text=True
            )
            if result.returncode == 0:
                return result.stdout
        except:
            pass
        
        return "Unable to extract text from PDF. Please install one of: PyMuPDF, pdfplumber, or PyPDF2"
    
    def _clean_mathematical_text(self, text: str) -> str:
        """Clean and normalize mathematical notation in extracted text"""
        
        # Fix common OCR errors in mathematical text
        replacements = {
            'ﬁ': 'fi',
            'ﬂ': 'fl',
            'ﬀ': 'ff',
            '−': '-',
            '×': '*',
            '÷': '/',
            '≤': '<=',
            '≥': '>=',
            '≠': '!=',
            '∈': 'in',
            '∉': 'not in',
            '⊂': 'subset',
            '⊆': 'subseteq',
            '∪': 'union',
            '∩': 'intersection',
            '∀': 'for all',
            '∃': 'exists',
            '∄': 'not exists',
            '∴': 'therefore',
            '∵': 'because',
            '∅': 'empty set',
            '∞': 'infinity',
            '∇': 'nabla',
            '∂': 'partial',
            '∫': 'integral',
            '∑': 'sum',
            '∏': 'product',
            '√': 'sqrt',
            'α': 'alpha',
            'β': 'beta',
            'γ': 'gamma',
            'δ': 'delta',
            'ε': 'epsilon',
            'θ': 'theta',
            'λ': 'lambda',
            'μ': 'mu',
            'π': 'pi',
            'σ': 'sigma',
            'φ': 'phi',
            'ω': 'omega',
        }
        
        for old, new in replacements.items():
            text = text.replace(old, new)
        
        # Fix spacing around mathematical operators
        text = re.sub(r'([=<>+\-*/])', r' \1 ', text)
        text = re.sub(r'\s+', ' ', text)
        
        # Fix common LaTeX commands that might appear
        text = re.sub(r'\\(alpha|beta|gamma|delta|epsilon|theta|lambda|mu|pi|sigma|phi|omega)', r'\1', text)
        
        return text

class LaTeXMathParser:
    """Parser for LaTeX mathematical expressions"""
    
    @staticmethod
    def parse_latex_document(latex_content: str) -> Dict:
        """Parse a LaTeX document and extract mathematical content"""
        result = {
            'theorems': [],
            'definitions': [],
            'equations': [],
            'sections': {}
        }
        
        # Extract theorem environments
        theorem_envs = ['theorem', 'lemma', 'proposition', 'corollary', 'claim']
        for env in theorem_envs:
            pattern = r'\\begin\{' + env + r'\}(?:\[(.*?)\])?(.*?)\\end\{' + env + r'\}'
            matches = re.finditer(pattern, latex_content, re.DOTALL)
            for match in matches:
                result['theorems'].append({
                    'type': env,
                    'label': match.group(1) if match.group(1) else None,
                    'content': match.group(2).strip()
                })
        
        # Extract definitions
        def_pattern = r'\\begin\{definition\}(?:\[(.*?)\])?(.*?)\\end\{definition\}'
        matches = re.finditer(def_pattern, latex_content, re.DOTALL)
        for match in matches:
            result['definitions'].append({
                'label': match.group(1) if match.group(1) else None,
                'content': match.group(2).strip()
            })
        
        # Extract equations
        eq_patterns = [
            (r'\\begin\{equation\}(.*?)\\end\{equation\}', 'equation'),
            (r'\\begin\{align\}(.*?)\\end\{align\}', 'align'),
            (r'\$\$(.*?)\$\$', 'display'),
            (r'\$(.*?)\$', 'inline')
        ]
        
        for pattern, eq_type in eq_patterns:
            matches = re.finditer(pattern, latex_content, re.DOTALL)
            for match in matches:
                result['equations'].append({
                    'type': eq_type,
                    'content': match.group(1).strip()
                })
        
        # Extract sections and subsections
        section_pattern = r'\\(section|subsection|subsubsection)\{(.*?)\}'
        matches = re.finditer(section_pattern, latex_content)
        for match in matches:
            section_type = match.group(1)
            section_title = match.group(2)
            if section_type not in result['sections']:
                result['sections'][section_type] = []
            result['sections'][section_type].append(section_title)
        
        return result
    
    @staticmethod
    def latex_to_text(latex_expr: str) -> str:
        """Convert LaTeX mathematical expression to readable text"""
        # Basic LaTeX to text conversions
        conversions = {
            r'\\frac\{(.*?)\}\{(.*?)\}': r'(\1)/(\2)',
            r'\\sqrt\{(.*?)\}': r'sqrt(\1)',
            r'\\sum_\{(.*?)\}\^\{(.*?)\}': r'sum from \1 to \2',
            r'\\int_\{(.*?)\}\^\{(.*?)\}': r'integral from \1 to \2',
            r'\\lim_\{(.*?)\}': r'limit as \1',
            r'\\infty': 'infinity',
            r'\\partial': 'partial',
            r'\\nabla': 'nabla',
            r'\\cdot': '·',
            r'\\times': '×',
            r'\\pm': '±',
            r'\\mp': '∓',
            r'\\leq': '≤',
            r'\\geq': '≥',
            r'\\neq': '≠',
            r'\\approx': '≈',
            r'\\equiv': '≡',
            r'\\in': '∈',
            r'\\notin': '∉',
            r'\\subset': '⊂',
            r'\\subseteq': '⊆',
            r'\\cup': '∪',
            r'\\cap': '∩',
            r'\\forall': '∀',
            r'\\exists': '∃',
            r'\\emptyset': '∅',
            r'\\mathbb\{R\}': 'ℝ',
            r'\\mathbb\{C\}': 'ℂ',
            r'\\mathbb\{N\}': 'ℕ',
            r'\\mathbb\{Z\}': 'ℤ',
            r'\\mathbb\{Q\}': 'ℚ',
        }
        
        result = latex_expr
        for pattern, replacement in conversions.items():
            result = re.sub(pattern, replacement, result)
        
        # Remove remaining backslashes and braces
        result = re.sub(r'\\([a-zA-Z]+)', r'\1', result)
        result = result.replace('{', '').replace('}', '')
        
        return result

class AdvancedMathExtractor:
    """Advanced extraction for specific mathematical content types"""
    
    @staticmethod
    def extract_proof_structure(proof_text: str) -> Dict:
        """Extract the logical structure of a proof"""
        structure = {
            'steps': [],
            'assumptions': [],
            'conclusions': [],
            'techniques': [],
            'citations': []
        }
        
        # Split proof into sentences/steps
        sentences = re.split(r'[.!?]\s+', proof_text)
        
        for i, sentence in enumerate(sentences, 1):
            step = {'number': i, 'text': sentence.strip()}
            
            # Identify assumptions
            if any(word in sentence.lower() for word in ['assume', 'suppose', 'let']):
                structure['assumptions'].append(sentence.strip())
                step['type'] = 'assumption'
            
            # Identify conclusions
            elif any(word in sentence.lower() for word in ['therefore', 'thus', 'hence', 'conclude']):
                structure['conclusions'].append(sentence.strip())
                step['type'] = 'conclusion'
            
            # Identify technique indicators
            elif 'contradiction' in sentence.lower():
                structure['techniques'].append('proof by contradiction')
                step['type'] = 'technique'
            elif 'induction' in sentence.lower():
                structure['techniques'].append('mathematical induction')
                step['type'] = 'technique'
            elif 'case' in sentence.lower():
                structure['techniques'].append('proof by cases')
                step['type'] = 'technique'
            else:
                step['type'] = 'reasoning'
            
            # Check for citations
            citations = re.findall(r'\[(\d+)\]|\(.*?\d{4}\)', sentence)
            if citations:
                structure['citations'].extend(citations)
            
            structure['steps'].append(step)
        
        # Remove duplicates from techniques
        structure['techniques'] = list(set(structure['techniques']))
        
        return structure
    
    @staticmethod
    def extract_mathematical_dependencies(content: str) -> List[Tuple[str, str]]:
        """Extract dependencies between mathematical objects"""
        dependencies = []
        
        # Pattern for "A depends on B", "A follows from B", etc.
        patterns = [
            r'(\w+)\s+(?:depends on|relies on|follows from|is based on|requires)\s+(\w+)',
            r'(?:Using|By|From)\s+(\w+)[,\s]+(?:we have|we get|we obtain)\s+(\w+)',
            r'(\w+)\s+(?:implies|yields|gives)\s+(\w+)',
        ]
        
        for pattern in patterns:
            matches = re.finditer(pattern, content, re.IGNORECASE)
            for match in matches:
                dependencies.append((match.group(1), match.group(2)))
        
        return dependencies
    
    @staticmethod
    def classify_mathematical_content(text: str) -> str:
        """Classify the type of mathematical content"""
        text_lower = text.lower()
        
        # Check for different areas of mathematics
        if any(word in text_lower for word in ['group', 'ring', 'field', 'homomorphism']):
            return "Abstract Algebra"
        elif any(word in text_lower for word in ['topology', 'open set', 'closed set', 'continuous']):
            return "Topology"
        elif any(word in text_lower for word in ['measure', 'integral', 'lebesgue', 'borel']):
            return "Measure Theory"
        elif any(word in text_lower for word in ['manifold', 'differential', 'tangent', 'bundle']):
            return "Differential Geometry"
        elif any(word in text_lower for word in ['hilbert', 'banach', 'operator', 'spectrum']):
            return "Functional Analysis"
        elif any(word in text_lower for word in ['probability', 'random', 'expectation', 'variance']):
            return "Probability Theory"
        elif any(word in text_lower for word in ['graph', 'vertex', 'edge', 'path', 'cycle']):
            return "Graph Theory"
        elif any(word in text_lower for word in ['prime', 'divisibility', 'congruence', 'modular']):
            return "Number Theory"
        elif any(word in text_lower for word in ['matrix', 'eigenvalue', 'vector space', 'linear map']):
            return "Linear Algebra"
        elif any(word in text_lower for word in ['derivative', 'limit', 'continuity', 'convergence']):
            return "Analysis"
        else:
            return "General Mathematics"

# Example usage function
def process_pdf_textbook(pdf_path: str, output_dir: str = "./output"):
    """Complete pipeline for processing a PDF mathematics textbook"""
    
    # Create output directory
    Path(output_dir).mkdir(parents=True, exist_ok=True)
    
    # Initialize extractor
    extractor = PDFMathExtractor()
    
    # Extract text from PDF
    logger.info(f"Extracting text from {pdf_path}")
    pdf_content = extractor.extract_text_from_pdf(pdf_path)
    
    # Save extracted text
    text_file = Path(output_dir) / "extracted_text.txt"
    with open(text_file, 'w', encoding='utf-8') as f:
        f.write(pdf_content['text'])
    
    logger.info(f"Extracted text saved to {text_file}")
    
    # Save page-by-page content
    pages_file = Path(output_dir) / "pages.json"
    with open(pages_file, 'w', encoding='utf-8') as f:
        json.dump(pdf_content['pages'], f, indent=2)
    
    logger.info(f"Page content saved to {pages_file}")
    
    return pdf_content

if __name__ == "__main__":
    print("PDF Mathematics Extractor Module")
    print("=" * 50)
    print("\nCapabilities:")
    print("- Extract text from PDF textbooks")
    print("- Parse LaTeX mathematical expressions")
    print("- Analyze proof structures")
    print("- Identify mathematical dependencies")
    print("- Classify mathematical content areas")
