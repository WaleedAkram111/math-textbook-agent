# Mathematical Textbook Analysis Agent 📚

An advanced AI-powered system for analyzing, summarizing, and interacting with mathematical textbooks. This agent can parse complex mathematical content, extract theorems, proofs, definitions, and examples, and provide intelligent Q&A capabilities.

## 🌟 Features

### Core Capabilities
- **Comprehensive Textbook Parsing**: Extract and structure mathematical content from PDF, TXT, and LaTeX files
- **Chapter-by-Chapter Summaries**: Generate detailed summaries for each chapter including:
  - All definitions with complete statements
  - Theorems, lemmas, corollaries, and propositions
  - Complete proof structures and techniques
  - Examples and applications
  - Key concepts and dependencies

### Advanced Analysis
- **Proof Technique Identification**: Automatically identify proof methods (induction, contradiction, construction, etc.)
- **Mathematical Classification**: Categorize content by mathematical area (algebra, topology, analysis, etc.)
- **Dependency Extraction**: Map relationships between mathematical concepts
- **Interactive Q&A System**: Ask questions about:
  - Concept explanations
  - Proof techniques and tricks
  - Examples and applications
  - Prerequisites and dependencies

### Output Formats
- JSON structured data
- Markdown formatted summaries
- Web-based interactive interface
- Exportable analysis reports

## 🚀 Quick Start

### Installation

1. Clone or download the agent files:
```bash
# Create a project directory
mkdir math-textbook-agent
cd math-textbook-agent

# Copy the provided files
# - math_textbook_agent.py
# - pdf_math_extractor.py
# - textbook_interface.py
# - requirements.txt
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

For minimal installation (text files only):
```bash
pip install PyPDF2  # Just for basic PDF support
```

### Basic Usage

#### Command Line Interface
```bash
# Start interactive CLI
python textbook_interface.py --cli

# Process a textbook directly
python textbook_interface.py --load "linear_algebra.pdf"

# Run with sample data
python textbook_interface.py --demo
```

#### Python Script
```python
from math_textbook_agent import MathTextbookAgent

# Initialize agent
agent = MathTextbookAgent()

# Process a textbook
results = agent.process_textbook('path/to/textbook.pdf')

# Get chapter summary
chapter_summary = agent.get_chapter_summary(1)
print(chapter_summary)

# Ask questions
answer = agent.ask_question("What is a Banach space?")
print(answer)

# Ask about specific chapter
answer = agent.ask_question("Explain the proof of Theorem 3.2", chapter_num=3)
print(answer)
```

## 🖥️ Web Interface

### Setup Web Interface
```bash
# Create web interface files
python textbook_interface.py --web

# Install Flask
pip install flask flask-cors

# Run the web server
python web_interface.py
```

Then open your browser to: `http://localhost:5000`

### Web Interface Features
- Drag-and-drop file upload
- Interactive chapter navigation
- Real-time Q&A system
- Content search functionality
- Export capabilities

## 📖 Detailed Usage Examples

### 1. Loading and Processing a Textbook

```python
from textbook_interface import MathTextbookInterface

# Create interface
interface = MathTextbookInterface()

# Load a PDF textbook
result = interface.load_textbook('real_analysis.pdf')

print(f"Loaded: {result['book_title']}")
print(f"Total chapters: {result['total_chapters']}")

# Get overview
for chapter_num, chapter_info in result['chapters'].items():
    print(f"Chapter {chapter_num}: {chapter_info['title']}")
    print(f"  - {chapter_info['num_definitions']} definitions")
    print(f"  - {chapter_info['num_theorems']} theorems")
```

### 2. Analyzing Specific Chapters

```python
# Get detailed analysis of Chapter 3
analysis = interface.get_chapter_analysis(3)
print(analysis)

# This includes:
# - Complete chapter summary
# - All definitions and theorems
# - Proof techniques used
# - Mathematical classification
# - Key dependencies
```

### 3. Interactive Q&A

```python
# General questions
answer = interface.ask_interactive("What is the definition of continuity?")
print(answer)

# Chapter-specific questions
answer = interface.ask_interactive(
    "Explain the proof technique for the fundamental theorem", 
    chapter=5
)
print(answer)

# Search for specific content
results = interface.agent.search_content("Cauchy sequence")
for chapter, section, content in results:
    print(f"Found in Chapter {chapter}, {section}: {content}")
```

### 4. Exporting Analysis

```python
# Export complete analysis to files
interface.export_analysis('./output')

# This creates:
# - textbook_summary.json (overall summary)
# - chapter_1_analysis.md (for each chapter)
# - session_history.json (Q&A history)
```

## 🔧 Advanced Configuration

### Customizing Parsing Patterns

Edit `math_textbook_agent.py` to add custom theorem patterns:

```python
THEOREM_PATTERNS = {
    ContentType.CUSTOM: r'YourPattern.*?',
    # Add your patterns here
}
```

### PDF Extraction Methods

Choose extraction method based on your PDF type:

```python
from pdf_math_extractor import PDFMathExtractor

extractor = PDFMathExtractor()

# For scanned PDFs with math (best quality)
result = extractor.extract_text_from_pdf('file.pdf', method='pymupdf')

# For PDFs with tables
result = extractor.extract_text_from_pdf('file.pdf', method='pdfplumber')

# For simple text PDFs
result = extractor.extract_text_from_pdf('file.pdf', method='pypdf2')
```

## 📊 Understanding the Output

### JSON Structure
```json
{
  "book_title": "Linear Algebra",
  "total_chapters": 12,
  "book_summary": "Comprehensive overview...",
  "chapters": {
    "1": {
      "title": "Vector Spaces",
      "summary": "This chapter introduces...",
      "key_concepts": ["Vector Space", "Subspace", "Linear Independence"],
      "num_definitions": 15,
      "num_theorems": 8,
      "sections": ["1.1 Basic Definitions", "1.2 Examples"]
    }
  }
}
```

### Mathematical Elements
Each extracted element contains:
- **Type**: definition, theorem, lemma, proof, example, etc.
- **Label**: Numbering (e.g., "Theorem 3.2")
- **Statement**: Complete mathematical statement
- **Proof**: Associated proof (if applicable)
- **Dependencies**: Related concepts
- **Section**: Location in the textbook

## 🎯 Best Practices

### For Optimal Results

1. **PDF Quality**: Use text-based PDFs rather than scanned images when possible
2. **LaTeX Files**: Provide original LaTeX source for best mathematical parsing
3. **Structured Content**: Works best with well-structured textbooks using standard theorem/definition environments

### Memory Management

For large textbooks (>500 pages):
```python
# Process in chunks
extractor = PDFMathExtractor()
for start_page in range(0, total_pages, 100):
    partial_result = extractor.extract_pages(
        'large_book.pdf', 
        start=start_page, 
        end=start_page+100
    )
    # Process partial result
```

## 🐛 Troubleshooting

### Common Issues and Solutions

1. **PDF Extraction Errors**
   - Try different extraction methods (pymupdf, pdfplumber, pypdf2)
   - For scanned PDFs, consider OCR preprocessing

2. **Mathematical Symbols Not Recognized**
   - The agent includes symbol mapping for common mathematical notation
   - Add custom mappings in `_clean_mathematical_text()` method

3. **Memory Issues with Large Files**
   - Process chapters individually
   - Use streaming mode for very large files

4. **Web Interface Not Loading**
   - Ensure Flask is installed: `pip install flask flask-cors`
   - Check firewall settings for port 5000

## 📚 Example Textbooks

The agent has been tested with:
- Abstract Algebra textbooks
- Real Analysis texts
- Linear Algebra books
- Topology manuscripts
- Differential Geometry texts
- Functional Analysis materials

## 🤝 Contributing

To extend the agent's capabilities:

1. **Add New Content Types**: Modify `ContentType` enum in `math_textbook_agent.py`
2. **Improve Pattern Recognition**: Enhance regex patterns for theorem detection
3. **Add NLP Features**: Integrate with spaCy or NLTK for semantic analysis
4. **Extend Q&A System**: Add more question types and response strategies

## 📄 License

This Mathematical Textbook Analysis Agent is provided as-is for educational and research purposes.

## 🙏 Acknowledgments

This agent leverages several powerful libraries:
- PyPDF2, pdfplumber, and PyMuPDF for PDF processing
- Flask for web interface
- Regular expressions for pattern matching

## 📧 Support

For questions or issues:
1. Check the troubleshooting section
2. Review the example code
3. Ensure all dependencies are correctly installed

---

**Note**: This agent is designed for mathematical content analysis and should be used in accordance with copyright laws and academic integrity guidelines when processing textbooks.
