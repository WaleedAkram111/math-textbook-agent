"""
Simple test file for Mathematical Textbook Agent
Run this to verify your installation is working correctly
"""

import sys
import os

# Add parent directory to path for imports
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

def test_imports():
    """Test that all modules can be imported"""
    print("Testing imports...")
    
    try:
        import math_textbook_agent
        print("✓ math_textbook_agent imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import math_textbook_agent: {e}")
        return False
    
    try:
        import pdf_math_extractor
        print("✓ pdf_math_extractor imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import pdf_math_extractor: {e}")
        return False
    
    try:
        import textbook_interface
        print("✓ textbook_interface imported successfully")
    except ImportError as e:
        print(f"✗ Failed to import textbook_interface: {e}")
        return False
    
    return True

def test_basic_functionality():
    """Test basic agent functionality"""
    print("\nTesting basic functionality...")
    
    try:
        from math_textbook_agent import MathTextbookAgent, ContentType
        
        # Create agent
        agent = MathTextbookAgent()
        print("✓ Agent created successfully")
        
        # Check ContentType enum
        assert ContentType.THEOREM.value == "theorem"
        print("✓ ContentType enum working")
        
        # Test parser
        from math_textbook_agent import MathTextbookParser
        parser = MathTextbookParser()
        assert parser.chapters == {}
        print("✓ Parser initialized correctly")
        
        return True
        
    except Exception as e:
        print(f"✗ Error during functionality test: {e}")
        return False

def test_sample_content():
    """Test with sample mathematical content"""
    print("\nTesting with sample content...")
    
    try:
        from math_textbook_agent import MathTextbookAgent
        
        # Create sample content
        sample = """
        Chapter 1: Introduction
        
        Definition 1.1. A set is a collection of distinct objects.
        
        Theorem 1.1. The empty set is a subset of every set.
        
        Proof. Let A be any set. We need to show ∅ ⊆ A. 
        By definition of subset, we need to show that every element of ∅ is in A.
        Since ∅ has no elements, this is vacuously true. □
        """
        
        # Save to temporary file
        temp_file = "test_sample.txt"
        with open(temp_file, 'w') as f:
            f.write(sample)
        
        # Process with agent
        agent = MathTextbookAgent()
        result = agent.process_textbook(temp_file)
        
        # Check results
        assert 'book_title' in result
        assert result['total_chapters'] == 1
        print("✓ Sample content processed successfully")
        print(f"  Found {result['total_chapters']} chapter(s)")
        
        # Clean up
        import os
        os.remove(temp_file)
        
        return True
        
    except Exception as e:
        print(f"✗ Error processing sample content: {e}")
        return False

def main():
    """Run all tests"""
    print("=" * 50)
    print("Mathematical Textbook Agent - Installation Test")
    print("=" * 50)
    
    all_passed = True
    
    # Test imports
    if not test_imports():
        all_passed = False
        print("\n⚠️  Import test failed. Check your Python path and file locations.")
    
    # Test functionality
    if not test_basic_functionality():
        all_passed = False
        print("\n⚠️  Functionality test failed. Check module contents.")
    
    # Test with sample
    if not test_sample_content():
        all_passed = False
        print("\n⚠️  Sample content test failed.")
    
    print("\n" + "=" * 50)
    if all_passed:
        print("✅ All tests passed! Your installation is working correctly.")
        print("\nNext steps:")
        print("1. Try the demo: python textbook_interface.py --demo")
        print("2. Start the CLI: python textbook_interface.py --cli")
        print("3. Process a real textbook: python textbook_interface.py --load your_book.pdf")
    else:
        print("❌ Some tests failed. Please check the error messages above.")
        print("\nTroubleshooting:")
        print("1. Ensure all .py files are in the same directory")
        print("2. Check that you've activated your virtual environment")
        print("3. Install requirements: pip install -r requirements.txt")
    
    return all_passed

if __name__ == "__main__":
    sys.exit(0 if main() else 1)
