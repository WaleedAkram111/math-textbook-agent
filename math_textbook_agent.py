"""
Mathematical Textbook Analysis Agent
A comprehensive system for parsing, summarizing, and interacting with mathematical textbooks
"""

import os
import re
import json
import logging
from typing import Dict, List, Optional, Tuple, Any
from dataclasses import dataclass, field
from enum import Enum
import hashlib
from pathlib import Path

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class ContentType(Enum):
    """Types of mathematical content"""
    DEFINITION = "definition"
    THEOREM = "theorem"
    LEMMA = "lemma"
    COROLLARY = "corollary"
    PROPOSITION = "proposition"
    PROOF = "proof"
    EXAMPLE = "example"
    REMARK = "remark"
    EXERCISE = "exercise"
    ALGORITHM = "algorithm"
    AXIOM = "axiom"
    NOTATION = "notation"
    TEXT = "text"

@dataclass
class MathematicalElement:
    """Represents a mathematical element like theorem, proof, etc."""
    content_type: ContentType
    label: Optional[str] = None
    statement: str = ""
    proof: Optional[str] = None
    examples: List[str] = field(default_factory=list)
    remarks: List[str] = field(default_factory=list)
    dependencies: List[str] = field(default_factory=list)
    page_number: Optional[int] = None
    section: Optional[str] = None
    
    def to_dict(self) -> Dict:
        """Convert to dictionary for JSON serialization"""
        return {
            'type': self.content_type.value,
            'label': self.label,
            'statement': self.statement,
            'proof': self.proof,
            'examples': self.examples,
            'remarks': self.remarks,
            'dependencies': self.dependencies,
            'page': self.page_number,
            'section': self.section
        }

@dataclass
class Chapter:
    """Represents a book chapter"""
    number: int
    title: str
    sections: Dict[str, List[MathematicalElement]] = field(default_factory=dict)
    summary: str = ""
    key_concepts: List[str] = field(default_factory=list)
    prerequisites: List[str] = field(default_factory=list)
    
    def add_element(self, section: str, element: MathematicalElement):
        """Add a mathematical element to a section"""
        if section not in self.sections:
            self.sections[section] = []
        self.sections[section].append(element)
    
    def get_all_theorems(self) -> List[MathematicalElement]:
        """Get all theorems in the chapter"""
        theorems = []
        for section_elements in self.sections.values():
            theorems.extend([e for e in section_elements 
                           if e.content_type in [ContentType.THEOREM, ContentType.LEMMA, 
                                                ContentType.COROLLARY, ContentType.PROPOSITION]])
        return theorems
    
    def get_all_definitions(self) -> List[MathematicalElement]:
        """Get all definitions in the chapter"""
        definitions = []
        for section_elements in self.sections.values():
            definitions.extend([e for e in section_elements 
                              if e.content_type == ContentType.DEFINITION])
        return definitions

class MathTextbookParser:
    """Parser for mathematical textbooks"""
    
    # Common theorem environment patterns
    THEOREM_PATTERNS = {
        ContentType.THEOREM: r'(?:Theorem|THEOREM)\s*(?:(\d+\.?\d*\.?\d*))?\s*(?:\((.*?)\))?\s*[:\.]?\s*(.*?)(?=(?:Proof|Theorem|Lemma|Corollary|Definition|Example|Remark|\Z))',
        ContentType.LEMMA: r'(?:Lemma|LEMMA)\s*(?:(\d+\.?\d*\.?\d*))?\s*(?:\((.*?)\))?\s*[:\.]?\s*(.*?)(?=(?:Proof|Theorem|Lemma|Corollary|Definition|Example|Remark|\Z))',
        ContentType.COROLLARY: r'(?:Corollary|COROLLARY)\s*(?:(\d+\.?\d*\.?\d*))?\s*(?:\((.*?)\))?\s*[:\.]?\s*(.*?)(?=(?:Proof|Theorem|Lemma|Corollary|Definition|Example|Remark|\Z))',
        ContentType.PROPOSITION: r'(?:Proposition|PROPOSITION)\s*(?:(\d+\.?\d*\.?\d*))?\s*(?:\((.*?)\))?\s*[:\.]?\s*(.*?)(?=(?:Proof|Theorem|Lemma|Corollary|Definition|Example|Remark|\Z))',
        ContentType.DEFINITION: r'(?:Definition|DEFINITION)\s*(?:(\d+\.?\d*\.?\d*))?\s*(?:\((.*?)\))?\s*[:\.]?\s*(.*?)(?=(?:Proof|Theorem|Lemma|Corollary|Definition|Example|Remark|\Z))',
        ContentType.PROOF: r'(?:Proof|PROOF)\s*[:\.]?\s*(.*?)(?:□|∎|QED|\Z)',
        ContentType.EXAMPLE: r'(?:Example|EXAMPLE)\s*(?:(\d+\.?\d*\.?\d*))?\s*[:\.]?\s*(.*?)(?=(?:Example|Theorem|Lemma|Corollary|Definition|Proof|Remark|\Z))',
        ContentType.REMARK: r'(?:Remark|REMARK|Note|NOTE)\s*(?:(\d+\.?\d*\.?\d*))?\s*[:\.]?\s*(.*?)(?=(?:Theorem|Lemma|Corollary|Definition|Example|Proof|Remark|\Z))',
    }
    
    def __init__(self):
        self.chapters: Dict[int, Chapter] = {}
        self.current_chapter = None
        self.current_section = None
    
    def parse_text(self, text: str) -> Dict[int, Chapter]:
        """Parse mathematical text and extract structured content"""
        # Split into chapters
        chapter_pattern = r'(?:Chapter|CHAPTER)\s+(\d+)\s*[:\.]?\s*([^\n]+)'
        chapter_matches = re.finditer(chapter_pattern, text, re.MULTILINE | re.DOTALL)
        
        chapters_boundaries = []
        for match in chapter_matches:
            chapters_boundaries.append((match.start(), match.group(1), match.group(2)))
        
        # Process each chapter
        for i, (start, chapter_num, chapter_title) in enumerate(chapters_boundaries):
            end = chapters_boundaries[i+1][0] if i+1 < len(chapters_boundaries) else len(text)
            chapter_text = text[start:end]
            
            chapter = Chapter(number=int(chapter_num), title=chapter_title.strip())
            self.current_chapter = chapter
            
            # Parse chapter content
            self._parse_chapter_content(chapter_text, chapter)
            
            # Generate chapter summary
            chapter.summary = self._generate_chapter_summary(chapter)
            chapter.key_concepts = self._extract_key_concepts(chapter)
            
            self.chapters[int(chapter_num)] = chapter
        
        return self.chapters
    
    def _parse_chapter_content(self, text: str, chapter: Chapter):
        """Parse the content of a chapter"""
        # Find sections
        section_pattern = r'(?:Section|\d+\.)\s*(\d+\.?\d*)\s*[:\.]?\s*([^\n]+)'
        section_matches = re.finditer(section_pattern, text, re.MULTILINE)
        
        sections = []
        for match in section_matches:
            sections.append((match.start(), match.group(1), match.group(2)))
        
        # Process each section
        for i, (start, section_num, section_title) in enumerate(sections):
            end = sections[i+1][0] if i+1 < len(sections) else len(text)
            section_text = text[start:end]
            section_name = f"{section_num}. {section_title.strip()}"
            
            # Extract mathematical elements from section
            self._extract_mathematical_elements(section_text, chapter, section_name)
    
    def _extract_mathematical_elements(self, text: str, chapter: Chapter, section: str):
        """Extract theorems, definitions, proofs, etc. from text"""
        elements_found = []
        
        # Find all mathematical elements
        for content_type, pattern in self.THEOREM_PATTERNS.items():
            matches = re.finditer(pattern, text, re.MULTILINE | re.DOTALL | re.IGNORECASE)
            for match in matches:
                element = self._create_mathematical_element(content_type, match, section)
                elements_found.append((match.start(), element))
        
        # Sort by position in text
        elements_found.sort(key=lambda x: x[0])
        
        # Link proofs to theorems
        current_theorem = None
        for _, element in elements_found:
            if element.content_type == ContentType.PROOF and current_theorem:
                current_theorem.proof = element.statement
            elif element.content_type in [ContentType.THEOREM, ContentType.LEMMA, 
                                         ContentType.COROLLARY, ContentType.PROPOSITION]:
                current_theorem = element
                chapter.add_element(section, element)
            else:
                chapter.add_element(section, element)
    
    def _create_mathematical_element(self, content_type: ContentType, 
                                    match: re.Match, section: str) -> MathematicalElement:
        """Create a mathematical element from regex match"""
        groups = match.groups()
        
        element = MathematicalElement(
            content_type=content_type,
            section=section
        )
        
        if content_type == ContentType.PROOF:
            element.statement = groups[0].strip() if groups[0] else ""
        else:
            element.label = groups[0] if len(groups) > 0 and groups[0] else None
            if len(groups) > 2:
                element.statement = groups[2].strip() if groups[2] else ""
            elif len(groups) > 1:
                element.statement = groups[1].strip() if groups[1] else ""
        
        return element
    
    def _generate_chapter_summary(self, chapter: Chapter) -> str:
        """Generate a comprehensive summary of the chapter"""
        theorems = chapter.get_all_theorems()
        definitions = chapter.get_all_definitions()
        
        summary = f"Chapter {chapter.number}: {chapter.title}\n\n"
        summary += f"This chapter contains {len(definitions)} definitions and {len(theorems)} theorems/lemmas/corollaries.\n\n"
        
        if definitions:
            summary += "Key Definitions:\n"
            for i, defn in enumerate(definitions[:5], 1):  # Top 5 definitions
                summary += f"{i}. {defn.statement[:100]}...\n" if len(defn.statement) > 100 else f"{i}. {defn.statement}\n"
            summary += "\n"
        
        if theorems:
            summary += "Main Results:\n"
            for i, thm in enumerate(theorems[:5], 1):  # Top 5 theorems
                label = f"({thm.label}) " if thm.label else ""
                summary += f"{i}. {label}{thm.statement[:100]}...\n" if len(thm.statement) > 100 else f"{i}. {label}{thm.statement}\n"
        
        return summary
    
    def _extract_key_concepts(self, chapter: Chapter) -> List[str]:
        """Extract key mathematical concepts from chapter"""
        concepts = set()
        
        # Extract from definitions
        for defn in chapter.get_all_definitions():
            # Simple extraction of mathematical terms (can be enhanced with NLP)
            words = re.findall(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b', defn.statement)
            concepts.update(words)
        
        # Common mathematical concepts patterns
        math_terms = re.findall(r'\b(?:space|group|ring|field|manifold|topology|measure|function|operator|matrix|vector|tensor)\b', 
                                str(chapter.sections), re.IGNORECASE)
        concepts.update([term.capitalize() for term in math_terms])
        
        return list(concepts)[:10]  # Return top 10 concepts

class InteractiveQASystem:
    """Interactive Q&A system for mathematical content"""
    
    def __init__(self, parser: MathTextbookParser):
        self.parser = parser
        self.context_history = []
        self.current_focus = None
    
    def answer_question(self, question: str, chapter_num: Optional[int] = None) -> str:
        """Answer questions about the mathematical content"""
        question_lower = question.lower()
        
        # Determine question type
        if any(word in question_lower for word in ['explain', 'what is', 'define']):
            return self._explain_concept(question, chapter_num)
        elif any(word in question_lower for word in ['prove', 'proof', 'why']):
            return self._explain_proof(question, chapter_num)
        elif any(word in question_lower for word in ['example', 'instance', 'application']):
            return self._provide_examples(question, chapter_num)
        elif any(word in question_lower for word in ['trick', 'technique', 'method']):
            return self._explain_techniques(question, chapter_num)
        elif any(word in question_lower for word in ['depend', 'require', 'prerequisite']):
            return self._explain_dependencies(question, chapter_num)
        else:
            return self._general_search(question, chapter_num)
    
    def _explain_concept(self, question: str, chapter_num: Optional[int]) -> str:
        """Explain a mathematical concept"""
        chapters = [self.parser.chapters[chapter_num]] if chapter_num else self.parser.chapters.values()
        
        response = "Based on the textbook content:\n\n"
        found_definitions = []
        
        for chapter in chapters:
            for defn in chapter.get_all_definitions():
                if self._is_relevant(question, defn.statement):
                    found_definitions.append((chapter.number, defn))
        
        if found_definitions:
            for chapter_num, defn in found_definitions[:3]:  # Top 3 relevant definitions
                response += f"Chapter {chapter_num}: {defn.statement}\n\n"
        else:
            response += "No specific definitions found for this concept. Try rephrasing your question."
        
        return response
    
    def _explain_proof(self, question: str, chapter_num: Optional[int]) -> str:
        """Explain proof techniques or specific proofs"""
        chapters = [self.parser.chapters[chapter_num]] if chapter_num else self.parser.chapters.values()
        
        response = "Proof explanation:\n\n"
        found_proofs = []
        
        for chapter in chapters:
            for thm in chapter.get_all_theorems():
                if thm.proof and self._is_relevant(question, thm.statement + (thm.proof or "")):
                    found_proofs.append((chapter.number, thm))
        
        if found_proofs:
            for chapter_num, thm in found_proofs[:2]:  # Top 2 relevant proofs
                response += f"Chapter {chapter_num} - {thm.content_type.value.capitalize()}"
                if thm.label:
                    response += f" {thm.label}"
                response += f":\n{thm.statement}\n\n"
                if thm.proof:
                    response += f"Proof technique: {self._analyze_proof_technique(thm.proof)}\n\n"
                    response += f"Key steps: {thm.proof[:500]}...\n\n" if len(thm.proof) > 500 else f"Proof: {thm.proof}\n\n"
        else:
            response += "No relevant proofs found. Try being more specific about the theorem or technique."
        
        return response
    
    def _provide_examples(self, question: str, chapter_num: Optional[int]) -> str:
        """Provide examples related to the question"""
        chapters = [self.parser.chapters[chapter_num]] if chapter_num else self.parser.chapters.values()
        
        response = "Relevant examples:\n\n"
        found_examples = []
        
        for chapter in chapters:
            for section_elements in chapter.sections.values():
                for element in section_elements:
                    if element.content_type == ContentType.EXAMPLE and self._is_relevant(question, element.statement):
                        found_examples.append((chapter.number, element))
        
        if found_examples:
            for chapter_num, example in found_examples[:3]:
                response += f"Chapter {chapter_num}: {example.statement}\n\n"
        else:
            response += "No specific examples found. The textbook might cover this topic without explicit examples."
        
        return response
    
    def _explain_techniques(self, question: str, chapter_num: Optional[int]) -> str:
        """Explain mathematical techniques and tricks"""
        chapters = [self.parser.chapters[chapter_num]] if chapter_num else self.parser.chapters.values()
        
        response = "Mathematical techniques and insights:\n\n"
        
        # Analyze proof techniques
        techniques = set()
        for chapter in chapters:
            for thm in chapter.get_all_theorems():
                if thm.proof:
                    technique = self._analyze_proof_technique(thm.proof)
                    if technique and self._is_relevant(question, technique):
                        techniques.add(technique)
        
        if techniques:
            for i, technique in enumerate(techniques, 1):
                response += f"{i}. {technique}\n"
        else:
            response += "Common techniques in this area include:\n"
            response += "- Direct proof\n- Proof by contradiction\n- Proof by induction\n"
            response += "- Construction of counterexamples\n- Use of limiting arguments\n"
        
        return response
    
    def _explain_dependencies(self, question: str, chapter_num: Optional[int]) -> str:
        """Explain dependencies and prerequisites"""
        if chapter_num and chapter_num in self.parser.chapters:
            chapter = self.parser.chapters[chapter_num]
            response = f"Chapter {chapter_num} Dependencies:\n\n"
            
            if chapter.prerequisites:
                response += "Prerequisites:\n"
                for prereq in chapter.prerequisites:
                    response += f"- {prereq}\n"
            else:
                response += "This chapter builds on fundamental mathematical concepts.\n"
            
            response += f"\nKey concepts introduced: {', '.join(chapter.key_concepts[:5])}"
        else:
            response = "Please specify a chapter number to see its dependencies."
        
        return response
    
    def _general_search(self, question: str, chapter_num: Optional[int]) -> str:
        """General search through the content"""
        chapters = [self.parser.chapters[chapter_num]] if chapter_num else self.parser.chapters.values()
        
        response = "Search results:\n\n"
        matches = []
        
        for chapter in chapters:
            # Search in chapter summary
            if self._is_relevant(question, chapter.summary):
                matches.append(f"Chapter {chapter.number} summary mentions relevant content.")
            
            # Search in all elements
            for section, elements in chapter.sections.items():
                for element in elements:
                    if self._is_relevant(question, element.statement):
                        matches.append(f"Chapter {chapter.number}, {section}: {element.content_type.value} - {element.statement[:100]}...")
        
        if matches:
            for match in matches[:5]:
                response += f"- {match}\n"
        else:
            response += "No specific matches found. Try rephrasing your question or being more specific."
        
        return response
    
    def _is_relevant(self, question: str, content: str) -> bool:
        """Check if content is relevant to the question"""
        # Simple keyword matching (can be enhanced with semantic similarity)
        question_words = set(re.findall(r'\b\w+\b', question.lower()))
        content_words = set(re.findall(r'\b\w+\b', content.lower()))
        
        # Remove common words
        common_words = {'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for', 'of', 'with', 'by', 'is', 'was', 'are', 'were'}
        question_words -= common_words
        content_words -= common_words
        
        # Check overlap
        overlap = question_words & content_words
        return len(overlap) >= min(2, len(question_words) // 2)
    
    def _analyze_proof_technique(self, proof_text: str) -> str:
        """Analyze and identify proof techniques"""
        proof_lower = proof_text.lower()
        
        techniques = []
        
        if 'contradiction' in proof_lower or 'suppose not' in proof_lower or 'assume' in proof_lower:
            techniques.append("Proof by contradiction")
        if 'induction' in proof_lower or 'base case' in proof_lower or 'inductive step' in proof_lower:
            techniques.append("Mathematical induction")
        if 'case' in proof_lower and proof_lower.count('case') > 1:
            techniques.append("Proof by cases")
        if 'construct' in proof_lower or 'define' in proof_lower:
            techniques.append("Constructive proof")
        if 'limit' in proof_lower or 'epsilon' in proof_lower or 'delta' in proof_lower:
            techniques.append("Epsilon-delta argument")
        if 'pigeonhole' in proof_lower:
            techniques.append("Pigeonhole principle")
        
        if not techniques:
            techniques.append("Direct proof")
        
        return ", ".join(techniques)

class MathTextbookAgent:
    """Main agent for textbook processing and interaction"""
    
    def __init__(self):
        self.parser = MathTextbookParser()
        self.qa_system = None
        self.current_book = None
        self.summaries = {}
    
    def process_textbook(self, file_path: str) -> Dict:
        """Process a complete textbook"""
        logger.info(f"Processing textbook: {file_path}")
        
        # Read the file
        with open(file_path, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Parse the content
        chapters = self.parser.parse_text(content)
        
        # Initialize Q&A system
        self.qa_system = InteractiveQASystem(self.parser)
        
        # Generate book summary
        book_summary = self._generate_book_summary(chapters)
        
        # Save results
        results = {
            'book_title': Path(file_path).stem,
            'total_chapters': len(chapters),
            'book_summary': book_summary,
            'chapters': {}
        }
        
        for chapter_num, chapter in chapters.items():
            results['chapters'][chapter_num] = {
                'title': chapter.title,
                'summary': chapter.summary,
                'key_concepts': chapter.key_concepts,
                'num_definitions': len(chapter.get_all_definitions()),
                'num_theorems': len(chapter.get_all_theorems()),
                'sections': list(chapter.sections.keys())
            }
        
        self.current_book = results
        return results
    
    def _generate_book_summary(self, chapters: Dict[int, Chapter]) -> str:
        """Generate a comprehensive book summary"""
        summary = "Textbook Overview:\n\n"
        
        total_definitions = sum(len(ch.get_all_definitions()) for ch in chapters.values())
        total_theorems = sum(len(ch.get_all_theorems()) for ch in chapters.values())
        
        summary += f"This textbook contains {len(chapters)} chapters with a total of:\n"
        summary += f"- {total_definitions} definitions\n"
        summary += f"- {total_theorems} theorems, lemmas, corollaries, and propositions\n\n"
        
        summary += "Chapter Overview:\n"
        for chapter_num, chapter in chapters.items():
            summary += f"\nChapter {chapter_num}: {chapter.title}\n"
            summary += f"  Key topics: {', '.join(chapter.key_concepts[:5])}\n"
        
        return summary
    
    def get_chapter_summary(self, chapter_num: int) -> str:
        """Get detailed summary of a specific chapter"""
        if chapter_num not in self.parser.chapters:
            return f"Chapter {chapter_num} not found."
        
        chapter = self.parser.chapters[chapter_num]
        summary = f"# Chapter {chapter_num}: {chapter.title}\n\n"
        summary += chapter.summary + "\n\n"
        
        # Add detailed content breakdown
        summary += "## Detailed Content:\n\n"
        
        for section, elements in chapter.sections.items():
            summary += f"### {section}\n\n"
            
            # Group by type
            by_type = {}
            for element in elements:
                if element.content_type not in by_type:
                    by_type[element.content_type] = []
                by_type[element.content_type].append(element)
            
            for content_type, items in by_type.items():
                if items:
                    summary += f"**{content_type.value.capitalize()}s:**\n"
                    for item in items[:3]:  # Show first 3 of each type
                        if item.label:
                            summary += f"- {item.label}: {item.statement[:150]}...\n"
                        else:
                            summary += f"- {item.statement[:150]}...\n"
                    if len(items) > 3:
                        summary += f"  (and {len(items) - 3} more)\n"
                    summary += "\n"
        
        return summary
    
    def ask_question(self, question: str, chapter_num: Optional[int] = None) -> str:
        """Interactive Q&A interface"""
        if not self.qa_system:
            return "Please process a textbook first using process_textbook()"
        
        return self.qa_system.answer_question(question, chapter_num)
    
    def export_summaries(self, output_path: str):
        """Export all summaries to a file"""
        if not self.current_book:
            return "No textbook has been processed yet."
        
        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(self.current_book, f, indent=2)
        
        return f"Summaries exported to {output_path}"
    
    def search_content(self, search_term: str) -> List[Tuple[int, str, str]]:
        """Search for specific content across all chapters"""
        results = []
        
        for chapter_num, chapter in self.parser.chapters.items():
            for section, elements in chapter.sections.items():
                for element in elements:
                    if search_term.lower() in element.statement.lower():
                        results.append((
                            chapter_num,
                            section,
                            f"{element.content_type.value}: {element.statement[:100]}..."
                        ))
        
        return results

def main():
    """Example usage of the Math Textbook Agent"""
    
    # Initialize the agent
    agent = MathTextbookAgent()
    
    print("Mathematical Textbook Analysis Agent")
    print("=" * 50)
    print("\nThis agent can:")
    print("1. Parse and analyze mathematical textbooks")
    print("2. Generate chapter-by-chapter summaries")
    print("3. Extract all definitions, theorems, proofs, and examples")
    print("4. Answer interactive questions about the content")
    print("5. Explain proof techniques and mathematical tricks")
    print("\nExample usage:")
    print("  agent.process_textbook('path/to/textbook.txt')")
    print("  agent.get_chapter_summary(1)")
    print("  agent.ask_question('What is a Banach space?')")
    print("  agent.ask_question('Explain the proof technique for Theorem 3.2', chapter_num=3)")
    
    return agent

if __name__ == "__main__":
    agent = main()
