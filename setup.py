"""
Setup configuration for Mathematical Textbook Analysis Agent
"""

from setuptools import setup, find_packages

with open("README.md", "r", encoding="utf-8") as fh:
    long_description = fh.read()

setup(
    name="math-textbook-agent",
    version="1.0.0",
    author="Your Name",
    author_email="your.email@example.com",
    description="AI-powered mathematical textbook analysis and Q&A system",
    long_description=long_description,
    long_description_content_type="text/markdown",
    url="https://github.com/yourusername/math-textbook-agent",
    packages=find_packages(),
    classifiers=[
        "Development Status :: 4 - Beta",
        "Intended Audience :: Education",
        "Intended Audience :: Science/Research",
        "Topic :: Scientific/Engineering :: Mathematics",
        "Topic :: Education",
        "Topic :: Text Processing :: Linguistic",
        "License :: OSI Approved :: MIT License",
        "Programming Language :: Python :: 3",
        "Programming Language :: Python :: 3.8",
        "Programming Language :: Python :: 3.9",
        "Programming Language :: Python :: 3.10",
        "Programming Language :: Python :: 3.11",
        "Operating System :: OS Independent",
    ],
    python_requires=">=3.8",
    install_requires=[
        "PyPDF2>=3.0.0",
        "pdfplumber>=0.10.0",
    ],
    extras_require={
        "full": [
            "PyMuPDF>=1.23.0",
            "numpy>=1.24.0",
            "pandas>=2.0.0",
            "nltk>=3.8.0",
            "pylatexenc>=2.10",
            "sympy>=1.12",
        ],
        "web": [
            "flask>=2.3.0",
            "flask-cors>=4.0.0",
        ],
        "dev": [
            "pytest>=7.4.0",
            "pytest-cov>=4.1.0",
            "black>=23.0.0",
            "pylint>=2.17.0",
            "mypy>=1.4.0",
        ],
    },
    entry_points={
        "console_scripts": [
            "math-textbook-agent=textbook_interface:main",
        ],
    },
)
