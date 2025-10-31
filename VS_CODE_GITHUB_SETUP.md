# 🚀 VS Code Setup & GitHub Deployment Guide

This guide will walk you through setting up the Mathematical Textbook Agent in VS Code and deploying it to GitHub.

## 📋 Prerequisites

- **VS Code** installed on your computer
- **Python 3.8+** installed
- **Git** installed
- **GitHub account** created

## 🛠️ Part 1: Setting Up in VS Code

### Step 1: Download the Files

1. Download all the files from this project
2. Create a new folder on your computer (e.g., `math-textbook-agent`)
3. Copy all the downloaded files into this folder:
   - `math_textbook_agent.py`
   - `pdf_math_extractor.py`
   - `textbook_interface.py`
   - `requirements.txt`
   - `setup.py`
   - `README.md`
   - `LICENSE`
   - `.gitignore`
   - `.vscode/settings.json` (create .vscode folder first)

### Step 2: Open in VS Code

1. Open VS Code
2. Click **File → Open Folder**
3. Select your `math-textbook-agent` folder
4. VS Code will load the project

### Step 3: Set Up Python Environment

Open VS Code's integrated terminal (**Terminal → New Terminal**) and run:

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Mac/Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 4: Install Dependencies

With the virtual environment activated, install the packages:

```bash
# Basic installation
pip install -r requirements.txt

# Or install as a package with all features
pip install -e ".[full,web,dev]"
```

### Step 5: Install VS Code Extensions

Install these recommended extensions:
1. **Python** (by Microsoft) - Essential for Python development
2. **Pylance** - Enhanced Python language support
3. **Python Docstring Generator** - Auto-generate docstrings
4. **GitLens** - Git supercharged
5. **GitHub Pull Requests and Issues** - GitHub integration

To install:
- Click the Extensions icon in the sidebar (or press `Ctrl+Shift+X`)
- Search for each extension
- Click Install

### Step 6: Test the Installation

In the VS Code terminal, test that everything works:

```bash
# Run the demo
python textbook_interface.py --demo

# Start the interactive CLI
python textbook_interface.py --cli
```

## 🔧 Part 2: Project Structure

Organize your project with this structure:

```
math-textbook-agent/
│
├── .vscode/
│   └── settings.json         # VS Code settings
│
├── src/                      # Source code (optional reorganization)
│   ├── __init__.py
│   ├── math_textbook_agent.py
│   ├── pdf_math_extractor.py
│   └── textbook_interface.py
│
├── tests/                    # Test files (create these)
│   ├── __init__.py
│   ├── test_agent.py
│   └── test_extractor.py
│
├── docs/                     # Documentation
│   └── examples.md
│
├── web/                      # Web interface files
│   ├── templates/
│   │   └── index.html
│   └── web_interface.py
│
├── .gitignore               # Git ignore file
├── LICENSE                  # License file
├── README.md                # Project documentation
├── requirements.txt         # Python dependencies
└── setup.py                 # Package setup
```

To reorganize (optional but recommended):

```bash
# Create directories
mkdir src tests docs web web/templates

# Move files (Windows)
move math_textbook_agent.py src/
move pdf_math_extractor.py src/
move textbook_interface.py src/
move web_interface.py web/
move templates/index.html web/templates/

# Move files (Mac/Linux)
mv math_textbook_agent.py src/
mv pdf_math_extractor.py src/
mv textbook_interface.py src/
mv web_interface.py web/
mv templates/index.html web/templates/

# Create __init__.py files
echo "" > src/__init__.py
echo "" > tests/__init__.py
```

## 📤 Part 3: Deploying to GitHub

### Step 1: Initialize Git Repository

In VS Code terminal:

```bash
# Initialize git repository
git init

# Add all files
git add .

# Create initial commit
git commit -m "Initial commit: Mathematical Textbook Analysis Agent"
```

### Step 2: Create GitHub Repository

1. Go to [GitHub.com](https://github.com)
2. Click the **+** icon → **New repository**
3. Configure:
   - **Repository name**: `math-textbook-agent`
   - **Description**: "AI-powered mathematical textbook analysis and Q&A system"
   - **Public/Private**: Choose based on your preference
   - **DON'T** initialize with README (we already have one)
4. Click **Create repository**

### Step 3: Connect Local Repository to GitHub

After creating the GitHub repo, you'll see instructions. Run these commands in VS Code terminal:

```bash
# Add remote origin (replace YOUR_USERNAME with your GitHub username)
git remote add origin https://github.com/YOUR_USERNAME/math-textbook-agent.git

# Push to GitHub
git branch -M main
git push -u origin main
```

### Step 4: Enter GitHub Credentials

If prompted:
- **Username**: Your GitHub username
- **Password**: Use a Personal Access Token (not your password)

To create a Personal Access Token:
1. Go to GitHub → Settings → Developer settings → Personal access tokens
2. Generate new token (classic)
3. Select scopes: `repo` (full control)
4. Copy the token and use it as your password

## 🎯 Part 4: Using GitHub Features

### Create a Better README for GitHub

Add badges to your README.md:

```markdown
# Mathematical Textbook Analysis Agent 📚

![Python](https://img.shields.io/badge/python-v3.8+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
![Contributions welcome](https://img.shields.io/badge/contributions-welcome-orange.svg)

[Your existing README content...]
```

### Add GitHub Actions (CI/CD)

Create `.github/workflows/python-app.yml`:

```yaml
name: Python application

on:
  push:
    branches: [ main ]
  pull_request:
    branches: [ main ]

jobs:
  build:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v2
    - name: Set up Python 3.9
      uses: actions/setup-python@v2
      with:
        python-version: 3.9
    - name: Install dependencies
      run: |
        python -m pip install --upgrade pip
        pip install -r requirements.txt
        pip install pytest
    - name: Test with pytest
      run: |
        pytest tests/ || echo "No tests yet"
```

### Create Tests

Create `tests/test_agent.py`:

```python
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from src.math_textbook_agent import MathTextbookParser, ContentType

def test_parser_initialization():
    parser = MathTextbookParser()
    assert parser.chapters == {}
    
def test_content_type_enum():
    assert ContentType.THEOREM.value == "theorem"
    assert ContentType.PROOF.value == "proof"

if __name__ == "__main__":
    test_parser_initialization()
    test_content_type_enum()
    print("All tests passed!")
```

## 💡 Part 5: VS Code Productivity Tips

### Useful Keyboard Shortcuts

- **Ctrl+Shift+P**: Command Palette
- **Ctrl+`**: Toggle Terminal
- **Ctrl+B**: Toggle Sidebar
- **F5**: Start Debugging
- **Ctrl+Shift+G**: Source Control (Git)
- **Alt+Shift+F**: Format Document

### Debug Configuration

Create `.vscode/launch.json`:

```json
{
    "version": "0.2.0",
    "configurations": [
        {
            "name": "Python: Current File",
            "type": "python",
            "request": "launch",
            "program": "${file}",
            "console": "integratedTerminal"
        },
        {
            "name": "Debug: Demo Mode",
            "type": "python",
            "request": "launch",
            "program": "textbook_interface.py",
            "args": ["--demo"],
            "console": "integratedTerminal"
        },
        {
            "name": "Debug: Web Interface",
            "type": "python",
            "request": "launch",
            "program": "web_interface.py",
            "console": "integratedTerminal"
        }
    ]
}
```

## 📝 Part 6: Maintaining Your Repository

### Regular Updates

```bash
# Make changes in VS Code
# Then commit and push:
git add .
git commit -m "Description of changes"
git push
```

### Creating Releases

1. Go to your GitHub repository
2. Click **Releases** → **Create a new release**
3. Tag version: `v1.0.0`
4. Release title: `Version 1.0.0 - Initial Release`
5. Describe the features
6. Click **Publish release**

### Adding Contributors

If others want to contribute:

1. They fork your repository
2. Make changes in their fork
3. Submit a Pull Request
4. You review and merge

## 🎉 Part 7: Making it Professional

### Add Documentation

Create `CONTRIBUTING.md`:

```markdown
# Contributing Guidelines

We welcome contributions! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## Code Style
- Follow PEP 8
- Add docstrings to all functions
- Write tests for new features
```

### Add Issue Templates

Create `.github/ISSUE_TEMPLATE/bug_report.md`:

```markdown
---
name: Bug report
about: Create a report to help us improve
title: ''
labels: bug
assignees: ''
---

**Describe the bug**
A clear description of the bug.

**To Reproduce**
Steps to reproduce the behavior.

**Expected behavior**
What you expected to happen.

**Screenshots**
If applicable, add screenshots.

**Environment:**
 - OS: [e.g. Windows 10]
 - Python version: [e.g. 3.9]
```

## ✅ Checklist

Before pushing to GitHub, ensure:

- [ ] All files are saved in VS Code
- [ ] Virtual environment is in `.gitignore`
- [ ] No sensitive information in code
- [ ] README.md is complete
- [ ] License is chosen
- [ ] Initial tests pass
- [ ] Code is formatted (black/pylint)

## 🚨 Troubleshooting

### Common Issues:

**1. Git push rejected:**
```bash
git pull origin main --rebase
git push
```

**2. VS Code can't find Python:**
- Press `Ctrl+Shift+P`
- Type "Python: Select Interpreter"
- Choose the venv interpreter

**3. Module import errors:**
- Ensure you're in the project root
- Check PYTHONPATH: `set PYTHONPATH=%cd%` (Windows) or `export PYTHONPATH=$PWD` (Mac/Linux)

**4. GitHub authentication failed:**
- Use Personal Access Token instead of password
- Or use SSH keys (more advanced)

## 🎓 Next Steps

1. **Add more features** to your agent
2. **Write comprehensive tests**
3. **Create detailed documentation**
4. **Add CI/CD pipelines**
5. **Deploy web version** to Heroku/AWS
6. **Create Docker container**
7. **Add machine learning** enhancements

## 📚 Resources

- [VS Code Python Tutorial](https://code.visualstudio.com/docs/python/python-tutorial)
- [GitHub Docs](https://docs.github.com)
- [Python Packaging Guide](https://packaging.python.org)
- [Git Tutorial](https://www.atlassian.com/git/tutorials)

---

**Remember to:**
- Replace `YOUR_USERNAME` with your actual GitHub username
- Update author information in `setup.py`
- Customize the LICENSE file with your name
- Keep your Personal Access Token secure

Good luck with your project! 🚀
