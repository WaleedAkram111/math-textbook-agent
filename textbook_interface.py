"""
Interactive Web Interface for Mathematical Textbook Agent
Provides a user-friendly interface for textbook analysis and Q&A
"""

import os
import json
import argparse
from pathlib import Path
from typing import Optional
import logging

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Import the main modules
from math_textbook_agent import MathTextbookAgent, MathTextbookParser, InteractiveQASystem
from pdf_math_extractor import PDFMathExtractor, LaTeXMathParser, AdvancedMathExtractor

class MathTextbookInterface:
    """Command-line and programmatic interface for the textbook agent"""
    
    def __init__(self):
        self.agent = MathTextbookAgent()
        self.pdf_extractor = PDFMathExtractor()
        self.current_file = None
        self.session_history = []
    
    def load_textbook(self, file_path: str) -> dict:
        """Load and process a textbook file"""
        file_path = Path(file_path)
        
        if not file_path.exists():
            return {"error": f"File not found: {file_path}"}
        
        logger.info(f"Loading textbook: {file_path}")
        
        # Check file type
        if file_path.suffix.lower() == '.pdf':
            # Extract text from PDF first
            logger.info("Extracting text from PDF...")
            pdf_content = self.pdf_extractor.extract_text_from_pdf(str(file_path))
            
            # Save extracted text to temporary file
            temp_file = file_path.parent / f"{file_path.stem}_extracted.txt"
            with open(temp_file, 'w', encoding='utf-8') as f:
                f.write(pdf_content['text'])
            
            # Process with main agent
            result = self.agent.process_textbook(str(temp_file))
            result['source_type'] = 'PDF'
            result['pages'] = pdf_content.get('metadata', {}).get('total_pages', 0)
            
        elif file_path.suffix.lower() in ['.txt', '.tex']:
            # Process text or LaTeX file directly
            result = self.agent.process_textbook(str(file_path))
            result['source_type'] = 'Text'
        else:
            return {"error": f"Unsupported file type: {file_path.suffix}"}
        
        self.current_file = str(file_path)
        self.session_history.append({
            'action': 'load_textbook',
            'file': str(file_path),
            'chapters': result.get('total_chapters', 0)
        })
        
        return result
    
    def get_chapter_analysis(self, chapter_num: int) -> str:
        """Get detailed analysis of a specific chapter"""
        if not self.agent.parser.chapters:
            return "Please load a textbook first."
        
        analysis = self.agent.get_chapter_summary(chapter_num)
        
        # Add advanced analysis
        if chapter_num in self.agent.parser.chapters:
            chapter = self.agent.parser.chapters[chapter_num]
            
            analysis += "\n## Advanced Analysis:\n\n"
            
            # Analyze proof techniques
            proof_techniques = set()
            for thm in chapter.get_all_theorems():
                if thm.proof:
                    structure = AdvancedMathExtractor.extract_proof_structure(thm.proof)
                    proof_techniques.update(structure['techniques'])
            
            if proof_techniques:
                analysis += f"**Proof Techniques Used:** {', '.join(proof_techniques)}\n\n"
            
            # Mathematical classification
            all_text = ' '.join(str(elem.statement) for section in chapter.sections.values() 
                              for elem in section)
            classification = AdvancedMathExtractor.classify_mathematical_content(all_text)
            analysis += f"**Mathematical Area:** {classification}\n\n"
            
            # Dependencies
            dependencies = AdvancedMathExtractor.extract_mathematical_dependencies(all_text)
            if dependencies:
                analysis += "**Key Dependencies:**\n"
                for dep_from, dep_to in dependencies[:5]:
                    analysis += f"- {dep_from} → {dep_to}\n"
        
        self.session_history.append({
            'action': 'analyze_chapter',
            'chapter': chapter_num
        })
        
        return analysis
    
    def ask_interactive(self, question: str, chapter: Optional[int] = None) -> str:
        """Ask an interactive question about the content"""
        if not self.agent.qa_system:
            return "Please load a textbook first."
        
        answer = self.agent.ask_question(question, chapter)
        
        self.session_history.append({
            'action': 'question',
            'question': question,
            'chapter': chapter,
            'answer_preview': answer[:100] + '...' if len(answer) > 100 else answer
        })
        
        return answer
    
    def export_analysis(self, output_dir: str = "./analysis_output"):
        """Export complete analysis to files"""
        output_path = Path(output_dir)
        output_path.mkdir(parents=True, exist_ok=True)
        
        if not self.agent.current_book:
            return "No textbook has been analyzed yet."
        
        # Export main summary
        summary_file = output_path / "textbook_summary.json"
        self.agent.export_summaries(str(summary_file))
        
        # Export detailed chapter analyses
        for chapter_num in self.agent.parser.chapters:
            chapter_file = output_path / f"chapter_{chapter_num}_analysis.md"
            with open(chapter_file, 'w', encoding='utf-8') as f:
                f.write(self.get_chapter_analysis(chapter_num))
        
        # Export session history
        history_file = output_path / "session_history.json"
        with open(history_file, 'w', encoding='utf-8') as f:
            json.dump(self.session_history, f, indent=2)
        
        return f"Analysis exported to {output_path}"
    
    def interactive_cli(self):
        """Run interactive command-line interface"""
        print("\n" + "="*60)
        print("MATHEMATICAL TEXTBOOK ANALYSIS AGENT")
        print("="*60)
        print("\nCommands:")
        print("  load <file>     - Load a textbook (PDF, TXT, or TEX)")
        print("  chapter <n>     - Analyze chapter n")
        print("  ask <question>  - Ask a question about the content")
        print("  search <term>   - Search for a term in the textbook")
        print("  export          - Export analysis to files")
        print("  help            - Show this help message")
        print("  quit            - Exit the program")
        print("="*60 + "\n")
        
        while True:
            try:
                user_input = input(">>> ").strip()
                
                if not user_input:
                    continue
                
                parts = user_input.split(maxsplit=1)
                command = parts[0].lower()
                args = parts[1] if len(parts) > 1 else ""
                
                if command == 'quit' or command == 'exit':
                    print("Goodbye!")
                    break
                
                elif command == 'help':
                    self.interactive_cli()  # Show help again
                
                elif command == 'load':
                    if args:
                        result = self.load_textbook(args)
                        if 'error' in result:
                            print(f"Error: {result['error']}")
                        else:
                            print(f"Successfully loaded: {result['book_title']}")
                            print(f"Total chapters: {result['total_chapters']}")
                    else:
                        print("Usage: load <file_path>")
                
                elif command == 'chapter':
                    try:
                        chapter_num = int(args)
                        analysis = self.get_chapter_analysis(chapter_num)
                        print(analysis)
                    except ValueError:
                        print("Usage: chapter <number>")
                
                elif command == 'ask':
                    if args:
                        # Check if chapter is specified
                        if args.startswith('ch'):
                            parts = args.split(maxsplit=1)
                            try:
                                chapter = int(parts[0][2:])
                                question = parts[1] if len(parts) > 1 else ""
                                answer = self.ask_interactive(question, chapter)
                            except:
                                answer = self.ask_interactive(args)
                        else:
                            answer = self.ask_interactive(args)
                        print(answer)
                    else:
                        print("Usage: ask <question> or ask ch<n> <question>")
                
                elif command == 'search':
                    if args and self.agent.parser.chapters:
                        results = self.agent.search_content(args)
                        if results:
                            print(f"Found {len(results)} matches:")
                            for chapter, section, content in results[:10]:
                                print(f"  Chapter {chapter}, {section}: {content}")
                        else:
                            print("No matches found.")
                    else:
                        print("Usage: search <term>")
                
                elif command == 'export':
                    result = self.export_analysis()
                    print(result)
                
                else:
                    print(f"Unknown command: {command}. Type 'help' for available commands.")
                
            except KeyboardInterrupt:
                print("\nUse 'quit' to exit.")
            except Exception as e:
                print(f"Error: {e}")
                logger.error(f"Command error: {e}", exc_info=True)

def create_web_interface():
    """Create a Flask web interface for the agent"""
    
    web_interface_code = '''"""
Flask Web Interface for Mathematical Textbook Agent
Run with: python web_interface.py
"""

from flask import Flask, render_template, request, jsonify, send_file
from flask_cors import CORS
import os
import json
from werkzeug.utils import secure_filename
from pathlib import Path

# Import the main interface
from textbook_interface import MathTextbookInterface

app = Flask(__name__)
CORS(app)
app.config['MAX_CONTENT_LENGTH'] = 50 * 1024 * 1024  # 50MB max file size
app.config['UPLOAD_FOLDER'] = './uploads'

# Create upload folder
Path(app.config['UPLOAD_FOLDER']).mkdir(exist_ok=True)

# Global interface instance
interface = MathTextbookInterface()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400
    
    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400
    
    filename = secure_filename(file.filename)
    filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(filepath)
    
    # Process the textbook
    result = interface.load_textbook(filepath)
    return jsonify(result)

@app.route('/chapter/<int:chapter_num>')
def get_chapter(chapter_num):
    analysis = interface.get_chapter_analysis(chapter_num)
    return jsonify({'analysis': analysis})

@app.route('/ask', methods=['POST'])
def ask_question():
    data = request.json
    question = data.get('question', '')
    chapter = data.get('chapter', None)
    
    answer = interface.ask_interactive(question, chapter)
    return jsonify({'answer': answer})

@app.route('/search', methods=['POST'])
def search():
    data = request.json
    term = data.get('term', '')
    
    if interface.agent.parser.chapters:
        results = interface.agent.search_content(term)
        return jsonify({'results': results[:20]})
    else:
        return jsonify({'error': 'No textbook loaded'}), 400

@app.route('/export')
def export():
    result = interface.export_analysis()
    return jsonify({'message': result})

if __name__ == '__main__':
    app.run(debug=True, port=5000)
'''
    
    # Save the web interface code
    with open('/home/claude/web_interface.py', 'w') as f:
        f.write(web_interface_code)
    
    # Create HTML template
    html_template = '''<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Math Textbook Analyzer</title>
    <style>
        * { margin: 0; padding: 0; box-sizing: border-box; }
        body { 
            font-family: 'Segoe UI', system-ui, sans-serif; 
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            min-height: 100vh;
            padding: 20px;
        }
        .container { 
            max-width: 1200px; 
            margin: 0 auto;
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0,0,0,0.3);
            overflow: hidden;
        }
        .header {
            background: linear-gradient(135deg, #764ba2 0%, #667eea 100%);
            color: white;
            padding: 30px;
            text-align: center;
        }
        .header h1 { 
            font-size: 2.5em; 
            margin-bottom: 10px;
            text-shadow: 2px 2px 4px rgba(0,0,0,0.2);
        }
        .content { padding: 30px; }
        .upload-area {
            border: 3px dashed #667eea;
            border-radius: 15px;
            padding: 40px;
            text-align: center;
            margin-bottom: 30px;
            background: #f8f9ff;
            transition: all 0.3s ease;
        }
        .upload-area:hover {
            border-color: #764ba2;
            background: #f0f2ff;
        }
        .upload-area input[type="file"] {
            margin: 20px 0;
            padding: 10px;
        }
        .btn {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border: none;
            padding: 12px 30px;
            border-radius: 25px;
            cursor: pointer;
            font-size: 16px;
            transition: transform 0.2s;
            box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
        }
        .btn:hover { 
            transform: translateY(-2px);
            box-shadow: 0 6px 20px rgba(102, 126, 234, 0.5);
        }
        .section {
            margin: 30px 0;
            padding: 25px;
            background: #f8f9ff;
            border-radius: 15px;
            border-left: 4px solid #667eea;
        }
        .section h2 {
            color: #764ba2;
            margin-bottom: 15px;
            font-size: 1.8em;
        }
        .chapter-list {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
            gap: 15px;
            margin-top: 20px;
        }
        .chapter-card {
            padding: 15px;
            background: white;
            border-radius: 10px;
            border: 2px solid #e0e5ff;
            cursor: pointer;
            transition: all 0.3s ease;
        }
        .chapter-card:hover {
            border-color: #667eea;
            transform: translateY(-3px);
            box-shadow: 0 5px 15px rgba(102, 126, 234, 0.3);
        }
        .qa-section {
            display: flex;
            gap: 15px;
            margin: 20px 0;
        }
        .qa-section input {
            flex: 1;
            padding: 12px;
            border: 2px solid #e0e5ff;
            border-radius: 10px;
            font-size: 16px;
        }
        .qa-section input:focus {
            outline: none;
            border-color: #667eea;
        }
        .result-box {
            margin-top: 20px;
            padding: 20px;
            background: white;
            border-radius: 10px;
            border: 1px solid #e0e5ff;
            max-height: 400px;
            overflow-y: auto;
        }
        .loading {
            text-align: center;
            color: #667eea;
            font-size: 18px;
            padding: 20px;
        }
        .math-content {
            font-family: 'Courier New', monospace;
            background: #f5f5f5;
            padding: 15px;
            border-radius: 5px;
            margin: 10px 0;
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📚 Mathematical Textbook Analyzer</h1>
            <p>AI-powered analysis and Q&A for mathematics textbooks</p>
        </div>
        
        <div class="content">
            <div class="upload-area">
                <h3>📤 Upload a Textbook</h3>
                <p>Supported formats: PDF, TXT, TEX</p>
                <input type="file" id="fileInput" accept=".pdf,.txt,.tex">
                <br>
                <button class="btn" onclick="uploadFile()">Process Textbook</button>
            </div>
            
            <div id="bookInfo" class="section" style="display:none;">
                <h2>📖 Book Information</h2>
                <div id="bookDetails"></div>
                <div class="chapter-list" id="chapterList"></div>
            </div>
            
            <div id="qaSection" class="section" style="display:none;">
                <h2>❓ Ask Questions</h2>
                <div class="qa-section">
                    <input type="text" id="questionInput" placeholder="Ask about theorems, proofs, concepts...">
                    <button class="btn" onclick="askQuestion()">Ask</button>
                </div>
                <div id="answerBox" class="result-box" style="display:none;"></div>
            </div>
            
            <div id="searchSection" class="section" style="display:none;">
                <h2>🔍 Search Content</h2>
                <div class="qa-section">
                    <input type="text" id="searchInput" placeholder="Search for terms, theorems, concepts...">
                    <button class="btn" onclick="searchContent()">Search</button>
                </div>
                <div id="searchResults" class="result-box" style="display:none;"></div>
            </div>
        </div>
    </div>
    
    <script>
        let currentBook = null;
        
        function uploadFile() {
            const fileInput = document.getElementById('fileInput');
            const file = fileInput.files[0];
            
            if (!file) {
                alert('Please select a file');
                return;
            }
            
            const formData = new FormData();
            formData.append('file', file);
            
            // Show loading
            document.getElementById('bookInfo').style.display = 'block';
            document.getElementById('bookDetails').innerHTML = '<div class="loading">Processing textbook...</div>';
            
            fetch('/upload', {
                method: 'POST',
                body: formData
            })
            .then(response => response.json())
            .then(data => {
                if (data.error) {
                    alert('Error: ' + data.error);
                    return;
                }
                
                currentBook = data;
                displayBookInfo(data);
                document.getElementById('qaSection').style.display = 'block';
                document.getElementById('searchSection').style.display = 'block';
            })
            .catch(error => {
                alert('Error uploading file: ' + error);
            });
        }
        
        function displayBookInfo(book) {
            const details = `
                <p><strong>Title:</strong> ${book.book_title}</p>
                <p><strong>Chapters:</strong> ${book.total_chapters}</p>
                <p><strong>Source Type:</strong> ${book.source_type || 'Text'}</p>
            `;
            document.getElementById('bookDetails').innerHTML = details;
            
            // Display chapters
            const chapterList = document.getElementById('chapterList');
            chapterList.innerHTML = '';
            
            for (let num in book.chapters) {
                const chapter = book.chapters[num];
                const card = document.createElement('div');
                card.className = 'chapter-card';
                card.onclick = () => viewChapter(num);
                card.innerHTML = `
                    <h4>Chapter ${num}</h4>
                    <p>${chapter.title}</p>
                    <small>${chapter.num_definitions} definitions, ${chapter.num_theorems} theorems</small>
                `;
                chapterList.appendChild(card);
            }
        }
        
        function viewChapter(num) {
            fetch(`/chapter/${num}`)
                .then(response => response.json())
                .then(data => {
                    const answerBox = document.getElementById('answerBox');
                    answerBox.style.display = 'block';
                    answerBox.innerHTML = '<div class="math-content">' + 
                        data.analysis.replace(/\\n/g, '<br>') + '</div>';
                });
        }
        
        function askQuestion() {
            const question = document.getElementById('questionInput').value;
            if (!question) return;
            
            const answerBox = document.getElementById('answerBox');
            answerBox.style.display = 'block';
            answerBox.innerHTML = '<div class="loading">Thinking...</div>';
            
            fetch('/ask', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({question: question})
            })
            .then(response => response.json())
            .then(data => {
                answerBox.innerHTML = '<div class="math-content">' + 
                    data.answer.replace(/\\n/g, '<br>') + '</div>';
            });
        }
        
        function searchContent() {
            const term = document.getElementById('searchInput').value;
            if (!term) return;
            
            const resultsBox = document.getElementById('searchResults');
            resultsBox.style.display = 'block';
            resultsBox.innerHTML = '<div class="loading">Searching...</div>';
            
            fetch('/search', {
                method: 'POST',
                headers: {'Content-Type': 'application/json'},
                body: JSON.stringify({term: term})
            })
            .then(response => response.json())
            .then(data => {
                if (data.error) {
                    resultsBox.innerHTML = '<p>' + data.error + '</p>';
                    return;
                }
                
                let html = '<h4>Search Results:</h4>';
                for (let result of data.results) {
                    html += `<div class="math-content">
                        Chapter ${result[0]}, ${result[1]}: ${result[2]}
                    </div>`;
                }
                resultsBox.innerHTML = html;
            });
        }
    </script>
</body>
</html>'''
    
    # Create templates directory and save HTML
    os.makedirs('/home/claude/templates', exist_ok=True)
    with open('/home/claude/templates/index.html', 'w') as f:
        f.write(html_template)
    
    print("Web interface created successfully!")
    print("Files created:")
    print("  - web_interface.py (Flask backend)")
    print("  - templates/index.html (Frontend)")

# Main script
def main():
    parser = argparse.ArgumentParser(
        description='Mathematical Textbook Analysis Agent',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  python textbook_interface.py --cli                    # Start interactive CLI
  python textbook_interface.py --load book.pdf          # Load and analyze a textbook
  python textbook_interface.py --web                    # Create web interface files
  python textbook_interface.py --demo                   # Run with sample data
        """
    )
    
    parser.add_argument('--cli', action='store_true', help='Start interactive CLI')
    parser.add_argument('--load', type=str, help='Load and analyze a textbook file')
    parser.add_argument('--chapter', type=int, help='Analyze specific chapter (requires --load)')
    parser.add_argument('--ask', type=str, help='Ask a question (requires --load)')
    parser.add_argument('--export', type=str, help='Export analysis to directory')
    parser.add_argument('--web', action='store_true', help='Create web interface files')
    parser.add_argument('--demo', action='store_true', help='Run demonstration with sample data')
    
    args = parser.parse_args()
    
    interface = MathTextbookInterface()
    
    if args.web:
        create_web_interface()
        print("\nTo run the web interface:")
        print("  1. Install Flask: pip install flask flask-cors")
        print("  2. Run: python web_interface.py")
        print("  3. Open browser to http://localhost:5000")
        
    elif args.cli:
        interface.interactive_cli()
        
    elif args.load:
        result = interface.load_textbook(args.load)
        print(json.dumps(result, indent=2))
        
        if args.chapter:
            print("\n" + "="*60)
            print(interface.get_chapter_analysis(args.chapter))
            
        if args.ask:
            print("\n" + "="*60)
            print("Q:", args.ask)
            print("A:", interface.ask_interactive(args.ask))
            
        if args.export:
            print(interface.export_analysis(args.export))
            
    elif args.demo:
        # Create sample textbook content for demonstration
        sample_content = """
Chapter 1: Introduction to Abstract Algebra

Section 1.1: Groups and Subgroups

Definition 1.1 (Group). A group is a set G together with a binary operation * : G × G → G 
satisfying the following axioms:
1. Associativity: For all a, b, c in G, (a * b) * c = a * (b * c)
2. Identity: There exists an element e in G such that e * a = a * e = a for all a in G
3. Inverse: For every a in G, there exists b in G such that a * b = b * a = e

Theorem 1.1 (Uniqueness of Identity). The identity element in a group is unique.

Proof. Suppose e and e' are both identity elements. Then e = e * e' = e' since e' is an 
identity and e is an identity. Therefore, the identity is unique. □

Example 1.1. The integers Z under addition form a group with identity 0.

Section 1.2: Homomorphisms

Definition 1.2 (Homomorphism). Let (G, *) and (H, ·) be groups. A function f : G → H 
is called a homomorphism if f(a * b) = f(a) · f(b) for all a, b in G.

Theorem 1.2 (Kernel is a Subgroup). Let f : G → H be a homomorphism. Then 
ker(f) = {g in G : f(g) = e_H} is a subgroup of G.

Proof. We need to show ker(f) is closed under the group operation and contains inverses.
Let a, b in ker(f). Then f(a * b) = f(a) · f(b) = e_H · e_H = e_H, so a * b in ker(f).
For inverses, if a in ker(f), then f(a^(-1)) = f(a)^(-1) = e_H^(-1) = e_H.
Therefore ker(f) is a subgroup. □

Chapter 2: Ring Theory

Section 2.1: Basic Definitions

Definition 2.1 (Ring). A ring is a set R with two binary operations + and × such that:
1. (R, +) is an abelian group
2. × is associative
3. The distributive laws hold

Theorem 2.1. In any ring R, 0 · r = r · 0 = 0 for all r in R.

Proof. Note that 0 · r = (0 + 0) · r = 0 · r + 0 · r. Adding -(0 · r) to both sides 
gives 0 = 0 · r. Similarly for r · 0. □
"""
        
        # Save sample content
        sample_file = '/home/claude/sample_textbook.txt'
        with open(sample_file, 'w') as f:
            f.write(sample_content)
        
        print("Loading sample textbook...")
        result = interface.load_textbook(sample_file)
        print(f"\nLoaded: {result['book_title']}")
        print(f"Chapters: {result['total_chapters']}")
        
        print("\n" + "="*60)
        print("CHAPTER 1 ANALYSIS:")
        print(interface.get_chapter_analysis(1))
        
        print("\n" + "="*60)
        print("INTERACTIVE Q&A EXAMPLES:")
        
        questions = [
            "What is a group?",
            "Explain the proof that the identity element is unique",
            "What proof techniques are used in Chapter 1?",
            "What is a homomorphism?",
            "Give me an example of a group"
        ]
        
        for q in questions:
            print(f"\nQ: {q}")
            print(f"A: {interface.ask_interactive(q, 1)}")
            
    else:
        parser.print_help()

if __name__ == "__main__":
    main()
