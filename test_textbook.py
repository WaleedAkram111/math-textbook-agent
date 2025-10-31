#!/usr/bin/env python3
"""
Easy Test Script for Processing Specific Chapters from Your Textbook
This script makes it simple to test the agent with just one chapter at a time
"""

import sys
import os
import json
from pathlib import Path
import time

# Add current directory to path for imports
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

def print_banner(text):
    """Print a nice banner"""
    print("\n" + "="*60)
    print(f" {text}")
    print("="*60)

def process_chapter(pdf_path, start_page, end_page, chapter_name=None):
    """Process a single chapter from a PDF"""
    
    try:
        # Import the modules
        from pdf_extractor_enhanced import EnhancedPDFExtractor
        from math_textbook_agent import MathTextbookAgent
        
        print_banner(f"Processing {chapter_name or f'Pages {start_page}-{end_page}'}")
        
        # Initialize extractor
        print("\n📖 Extracting pages from PDF...")
        extractor = EnhancedPDFExtractor()
        
        # Get PDF info first
        info = extractor.get_pdf_info(pdf_path)
        print(f"   PDF has {info['total_pages']} total pages")
        print(f"   Extracting pages {start_page} to {end_page}")
        
        # Extract the specified pages
        start_time = time.time()
        chapter_content = extractor.extract_page_range(pdf_path, start_page, end_page)
        extract_time = time.time() - start_time
        
        print(f"   ✓ Extracted {len(chapter_content['pages'])} pages in {extract_time:.2f} seconds")
        
        # Save extracted text to a temporary file
        temp_filename = f"temp_chapter_{start_page}_{end_page}.txt"
        with open(temp_filename, 'w', encoding='utf-8') as f:
            f.write(chapter_content['text'])
        
        print(f"\n🤖 Analyzing mathematical content...")
        
        # Process with the math agent
        agent = MathTextbookAgent()
        start_time = time.time()
        analysis = agent.process_textbook(temp_filename)
        analyze_time = time.time() - start_time
        
        print(f"   ✓ Analysis complete in {analyze_time:.2f} seconds")
        
        # Clean up temp file
        os.remove(temp_filename)
        
        # Display results
        print(f"\n📊 Results for {chapter_name or 'Chapter'}:")
        print(f"   Pages processed: {start_page}-{end_page}")
        
        if 'chapters' in analysis and analysis['chapters']:
            total_defs = 0
            total_thms = 0
            all_concepts = []
            
            for ch_num, ch_info in analysis['chapters'].items():
                total_defs += ch_info.get('num_definitions', 0)
                total_thms += ch_info.get('num_theorems', 0)
                all_concepts.extend(ch_info.get('key_concepts', []))
            
            print(f"   Definitions found: {total_defs}")
            print(f"   Theorems/Lemmas found: {total_thms}")
            
            if all_concepts:
                unique_concepts = list(set(all_concepts))[:10]
                print(f"   Key concepts: {', '.join(unique_concepts)}")
        
        # Save outputs
        output_dir = Path("chapter_analysis")
        output_dir.mkdir(exist_ok=True)
        
        # Save extracted text
        text_file = output_dir / f"{chapter_name or 'chapter'}_{start_page}_{end_page}.txt"
        with open(text_file, 'w', encoding='utf-8') as f:
            f.write(chapter_content['text'])
        
        # Save analysis
        analysis_file = output_dir / f"{chapter_name or 'chapter'}_{start_page}_{end_page}_analysis.json"
        with open(analysis_file, 'w', encoding='utf-8') as f:
            json.dump(analysis, f, indent=2)
        
        # Save summary
        summary_file = output_dir / f"{chapter_name or 'chapter'}_{start_page}_{end_page}_summary.md"
        with open(summary_file, 'w', encoding='utf-8') as f:
            f.write(f"# {chapter_name or 'Chapter'} Summary\n\n")
            f.write(f"**Pages:** {start_page}-{end_page}\n\n")
            
            if analysis.get('book_summary'):
                f.write("## Overview\n")
                f.write(analysis['book_summary'])
                f.write("\n\n")
            
            # Get detailed summary if available
            if agent.parser.chapters:
                for ch_num in agent.parser.chapters:
                    ch_summary = agent.get_chapter_summary(ch_num)
                    f.write(ch_summary)
        
        print(f"\n✅ Files saved in '{output_dir}' folder:")
        print(f"   - {text_file.name} (extracted text)")
        print(f"   - {analysis_file.name} (detailed analysis)")
        print(f"   - {summary_file.name} (readable summary)")
        
        # Interactive Q&A option
        print(f"\n💬 Interactive Q&A Ready!")
        print(f"   The agent is now ready to answer questions about this chapter.")
        
        return agent, analysis
        
    except ImportError as e:
        print(f"\n❌ Error: Missing required module: {e}")
        print("   Please ensure all files are in the same directory:")
        print("   - pdf_extractor_enhanced.py")
        print("   - math_textbook_agent.py")
        print("   - pdf_math_extractor.py")
        return None, None
    
    except Exception as e:
        print(f"\n❌ Error processing chapter: {e}")
        import traceback
        traceback.print_exc()
        return None, None

def interactive_qa(agent):
    """Interactive Q&A session with the processed chapter"""
    
    if not agent:
        print("No agent available for Q&A")
        return
    
    print_banner("Interactive Q&A Session")
    print("Ask questions about the chapter (type 'quit' to exit)")
    print("\nExample questions:")
    print("  - What is the main theorem in this chapter?")
    print("  - Explain the proof technique used")
    print("  - Give me an example of [concept]")
    print("  - What are the key definitions?")
    
    while True:
        question = input("\n❓ Your question: ").strip()
        
        if question.lower() in ['quit', 'exit', 'q']:
            break
        
        if not question:
            continue
        
        try:
            answer = agent.ask_question(question)
            print("\n📚 Answer:")
            print(answer)
        except Exception as e:
            print(f"Error: {e}")

def main():
    """Main function"""
    
    print_banner("📚 TEXTBOOK CHAPTER PROCESSOR")
    print("\nThis tool processes specific chapters from large PDF textbooks")
    print("Perfect for testing without processing the entire book!\n")
    
    # Check command line arguments
    if len(sys.argv) < 2:
        print("Usage:")
        print("  python test_textbook.py <pdf_file> [start_page] [end_page] [chapter_name]")
        print("\nExamples:")
        print("  python test_textbook.py textbook.pdf 14 34 Chapter1")
        print("  python test_textbook.py textbook.pdf 14 34")
        print("  python test_textbook.py textbook.pdf  (interactive mode)")
        sys.exit(1)
    
    pdf_path = sys.argv[1]
    
    # Check if file exists
    if not Path(pdf_path).exists():
        print(f"❌ Error: File not found: {pdf_path}")
        sys.exit(1)
    
    # Check file size
    file_size_mb = os.path.getsize(pdf_path) / (1024 * 1024)
    print(f"📄 PDF File: {Path(pdf_path).name}")
    print(f"   Size: {file_size_mb:.2f} MB")
    
    if len(sys.argv) >= 4:
        # Direct mode - process specified pages
        start_page = int(sys.argv[2])
        end_page = int(sys.argv[3])
        chapter_name = sys.argv[4] if len(sys.argv) > 4 else f"Chapter_{start_page}_{end_page}"
        
        agent, analysis = process_chapter(pdf_path, start_page, end_page, chapter_name)
        
        if agent and analysis:
            # Ask if user wants Q&A
            response = input("\n\nWould you like to ask questions about this chapter? (y/n): ")
            if response.lower() == 'y':
                interactive_qa(agent)
    
    else:
        # Interactive mode - let user choose pages
        print("\n" + "-"*40)
        print("INTERACTIVE MODE")
        print("-"*40)
        
        # First, get basic PDF info
        try:
            from pdf_extractor_enhanced import EnhancedPDFExtractor
            extractor = EnhancedPDFExtractor()
            info = extractor.get_pdf_info(pdf_path)
            print(f"\n📖 Your PDF has {info['total_pages']} pages total")
            
            # Try to detect chapters (optional)
            print("\n🔍 Attempting to detect chapter boundaries...")
            print("   (This may take a moment...)")
            
            try:
                chapters = extractor.detect_chapters(pdf_path, sample_pages=30)
                if chapters:
                    print(f"\n📑 Detected chapters:")
                    for ch in chapters[:10]:  # Show first 10
                        print(f"   Chapter {ch['number']}: {ch['title']} (starts at page {ch['page']})")
                else:
                    print("   No clear chapter structure detected")
            except:
                print("   Could not auto-detect chapters")
            
            # Get user input for page range
            print("\n" + "-"*40)
            print("Enter the page range you want to process:")
            print("(For example, for Chapter 1 on pages 14-34, enter those numbers)")
            
            while True:
                try:
                    start_input = input("\n📄 Start page: ").strip()
                    if not start_input:
                        print("Exiting...")
                        sys.exit(0)
                    start_page = int(start_input)
                    
                    end_input = input("📄 End page: ").strip()
                    end_page = int(end_input)
                    
                    if start_page < 1 or end_page > info['total_pages'] or start_page > end_page:
                        print(f"❌ Invalid range. Must be between 1 and {info['total_pages']}")
                        continue
                    
                    chapter_name = input("📝 Chapter name (optional, press Enter to skip): ").strip()
                    if not chapter_name:
                        chapter_name = f"Pages_{start_page}_{end_page}"
                    
                    # Confirm
                    print(f"\n📋 Will process: {chapter_name} (pages {start_page}-{end_page})")
                    confirm = input("   Continue? (y/n): ")
                    
                    if confirm.lower() == 'y':
                        agent, analysis = process_chapter(pdf_path, start_page, end_page, chapter_name)
                        
                        if agent and analysis:
                            # Ask if user wants Q&A
                            response = input("\n\nWould you like to ask questions about this chapter? (y/n): ")
                            if response.lower() == 'y':
                                interactive_qa(agent)
                        
                        # Ask if they want to process another chapter
                        another = input("\n\nProcess another chapter? (y/n): ")
                        if another.lower() != 'y':
                            break
                    
                except ValueError:
                    print("❌ Please enter valid page numbers")
                except KeyboardInterrupt:
                    print("\n\nExiting...")
                    sys.exit(0)
            
        except ImportError as e:
            print(f"\n Error: Missing required module: {e}")
            print("Please install: pip install PyPDF2 pdfplumber PyMuPDF")
    
    print("\n✨ Done! Check the 'chapter_analysis' folder for your results.")

if __name__ == "__main__":
    main()
