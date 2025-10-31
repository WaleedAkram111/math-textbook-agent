# 📚 Testing Guide for Large PDF Textbooks

## Quick Start - Testing Chapter 1 of Your 346-Page Textbook

### Step 1: Update Your Project

Add these new files to your existing project:
- `pdf_extractor_enhanced.py` - Enhanced PDF extractor with page range support
- `test_textbook.py` - Simple testing script

### Step 2: Test with Chapter 1 (Pages 14-34)

```bash
# Activate your virtual environment first
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Process just Chapter 1
python test_textbook.py your_textbook.pdf 14 34 Chapter1
```

This will:
1. Extract only pages 14-34 from your PDF
2. Analyze the mathematical content
3. Save results in a `chapter_analysis` folder
4. Optionally let you ask questions about the chapter

### Step 3: Interactive Mode (Recommended for First Time)

```bash
python test_textbook.py your_textbook.pdf
```

This will:
1. Show you total pages in your PDF
2. Try to detect chapter boundaries
3. Let you choose which pages to process
4. Guide you through the process step-by-step

---

## 📊 Understanding Processing Time

For a typical mathematics textbook:
- **Extraction**: ~0.5-2 seconds per page
- **Analysis**: ~1-3 seconds per page
- **Memory usage**: ~50-100 MB for 20 pages

So for your Chapter 1 (20 pages):
- Expected time: 30-60 seconds total
- Memory usage: Minimal (~100 MB)

Compare to full book (346 pages):
- Would take: 10-20 minutes
- Memory usage: 1-2 GB

---

## 🎯 Recommended Testing Strategy

### Phase 1: Test One Chapter
```bash
# Test with a single chapter first
python test_textbook.py textbook.pdf 14 34 Chapter1
```

### Phase 2: Test Multiple Chapters
```python
# Create a batch processing script
chapters = [
    (14, 34, "Chapter1"),
    (35, 56, "Chapter2"),
    (57, 78, "Chapter3")
]

for start, end, name in chapters:
    process_chapter("textbook.pdf", start, end, name)
```

### Phase 3: Interactive Q&A Testing
After processing, test the Q&A:
- "What are the main theorems in this chapter?"
- "Explain the proof of Theorem 1.2"
- "What is the definition of [concept]?"
- "Give me examples of [topic]"

---

## 💡 Performance Tips

### 1. Choose the Right PDF Library

Test which works best for your PDF:
```python
# In test_textbook.py, the extractor auto-selects, but you can force one:

# For high-quality text PDFs:
extractor.extract_page_range(pdf_path, 14, 34, method='pymupdf')

# For PDFs with tables:
extractor.extract_page_range(pdf_path, 14, 34, method='pdfplumber')

# For simple PDFs:
extractor.extract_page_range(pdf_path, 14, 34, method='pypdf2')
```

### 2. Process Chapters in Parallel (Advanced)

```python
from concurrent.futures import ProcessPoolExecutor
import multiprocessing

def process_chapters_parallel(pdf_path, chapter_list):
    with ProcessPoolExecutor(max_workers=multiprocessing.cpu_count()) as executor:
        futures = []
        for start, end, name in chapter_list:
            future = executor.submit(process_chapter, pdf_path, start, end, name)
            futures.append(future)
        
        # Wait for all to complete
        for future in futures:
            result = future.result()
```

### 3. Memory Management for Large PDFs

```python
# Process in smaller chunks if memory is an issue
def process_large_chapter(pdf_path, start_page, end_page, chunk_size=10):
    results = []
    for chunk_start in range(start_page, end_page + 1, chunk_size):
        chunk_end = min(chunk_start + chunk_size - 1, end_page)
        result = process_chapter(pdf_path, chunk_start, chunk_end)
        results.append(result)
    return combine_results(results)
```

---

## 📈 Testing Different Chapter Types

### For Theory-Heavy Chapters
Focus on theorem extraction:
```python
# After processing
theorems = agent.parser.chapters[1].get_all_theorems()
for thm in theorems:
    print(f"Theorem: {thm.statement[:100]}...")
    if thm.proof:
        print(f"Has proof: Yes")
```

### For Definition-Heavy Chapters
Focus on concept extraction:
```python
definitions = agent.parser.chapters[1].get_all_definitions()
for defn in definitions:
    print(f"Definition: {defn.statement[:100]}...")
```

### For Example-Heavy Chapters
Look for practical applications:
```python
# Ask the agent
answer = agent.ask_question("What examples are provided in this chapter?")
```

---

## 🐛 Troubleshooting Common Issues

### Issue: "PyMuPDF not found"
```bash
# Install the best PDF library
pip install PyMuPDF
```

### Issue: "Memory Error" on large chapters
```python
# Process smaller page ranges
# Instead of 14-100, try:
process_chapter(pdf_path, 14, 34)  # Part 1
process_chapter(pdf_path, 35, 55)  # Part 2
process_chapter(pdf_path, 56, 100) # Part 3
```

### Issue: "Poor text extraction"
```python
# Try different extraction methods
# Edit test_textbook.py line where extract_page_range is called:
chapter_content = extractor.extract_page_range(
    pdf_path, start_page, end_page, 
    method='pdfplumber'  # or 'pymupdf' or 'pypdf2'
)
```

### Issue: "Can't find chapter boundaries"
```python
# Manually specify based on your table of contents
chapters = {
    "Chapter 1: Introduction": (14, 34),
    "Chapter 2: Linear Algebra": (35, 67),
    "Chapter 3: Calculus": (68, 102)
}
```

---

## 📁 Output Files Explained

After processing Chapter 1 (pages 14-34), you'll get:

```
chapter_analysis/
├── Chapter1_14_34.txt           # Raw extracted text
├── Chapter1_14_34_analysis.json # Structured analysis data
└── Chapter1_14_34_summary.md    # Human-readable summary
```

### The Analysis JSON Contains:
```json
{
  "book_title": "Chapter1",
  "total_chapters": 1,
  "page_range": {
    "start": 14,
    "end": 34,
    "total_pages": 21
  },
  "chapters": {
    "1": {
      "title": "...",
      "num_definitions": 5,
      "num_theorems": 3,
      "key_concepts": ["vector space", "linear map", ...],
      "sections": ["1.1 Introduction", "1.2 Basics", ...]
    }
  }
}
```

### The Summary Markdown Contains:
- Overview of the chapter
- List of all definitions
- List of all theorems with labels
- Proof techniques identified
- Key concepts and dependencies

---

## 🚀 Next Steps After Testing

### 1. Validate Results
Check if the agent correctly identified:
- [ ] Main theorems
- [ ] Key definitions
- [ ] Proof structures
- [ ] Mathematical notation

### 2. Fine-Tune for Your Textbook
If results aren't perfect:
```python
# In math_textbook_agent.py, adjust patterns:
THEOREM_PATTERNS = {
    ContentType.THEOREM: r'your_custom_pattern_here',
    # Add patterns specific to your textbook's format
}
```

### 3. Process More Chapters
Once satisfied with Chapter 1:
```bash
python test_textbook.py textbook.pdf 35 67 Chapter2
python test_textbook.py textbook.pdf 68 102 Chapter3
# etc.
```

### 4. Build a Chapter Index
```python
# Create a master index of all chapters
all_chapters = {
    1: {"pages": (14, 34), "title": "Introduction"},
    2: {"pages": (35, 67), "title": "Linear Algebra"},
    # ... add all chapters
}

# Save for future use
import json
with open("textbook_index.json", "w") as f:
    json.dump(all_chapters, f, indent=2)
```

---

## 💬 Example Q&A Session

After processing Chapter 1, try these questions:

```
❓ What is the main theorem in this chapter?
❓ Explain the proof technique for Theorem 1.3
❓ What are the prerequisites for understanding this material?
❓ Give me an example of a vector space
❓ What is the difference between a lemma and a theorem?
❓ How many definitions are in this chapter?
❓ What mathematical notation is introduced?
```

---

## 📞 Getting Help

If you encounter issues:

1. **Check the error message** - It usually indicates what's wrong
2. **Verify your PDF** - Ensure it's not corrupted or password-protected
3. **Test with fewer pages** - Try just 2-3 pages first
4. **Check memory usage** - Use Task Manager/Activity Monitor
5. **Update your code** - Pull latest changes from GitHub

Remember: Processing 20 pages is much more manageable than 346 pages, and gives you results in under a minute instead of 20+ minutes!
