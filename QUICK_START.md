# 🚀 QUICK START GUIDE - VS Code to GitHub

## 📦 Step 1: Get All Files Ready

### Download These Files:
All files are available in the output folder. You need:

**Core Files:**
- `math_textbook_agent.py` - Main agent logic
- `pdf_math_extractor.py` - PDF processing
- `textbook_interface.py` - User interface
- `requirements.txt` - Dependencies
- `README.md` - Documentation

**Setup Files:**
- `setup.py` - Package configuration
- `LICENSE` - MIT license
- `.gitignore` - Git ignore rules
- `.vscode/settings.json` - VS Code settings
- `test_installation.py` - Test script

**Quick Setup Scripts:**
- `setup_windows.bat` (for Windows)
- `setup_unix.sh` (for Mac/Linux)

---

## 💻 Step 2: VS Code Setup (5 minutes)

### Windows Users:
1. Create a new folder: `C:\Projects\math-textbook-agent`
2. Copy all files into this folder
3. Double-click `setup_windows.bat`
4. Open VS Code → File → Open Folder → Select your folder

### Mac/Linux Users:
```bash
# Create project folder
mkdir ~/Projects/math-textbook-agent
cd ~/Projects/math-textbook-agent

# Copy all files here, then:
chmod +x setup_unix.sh
./setup_unix.sh

# Open in VS Code
code .
```

---

## 🐙 Step 3: Upload to GitHub (10 minutes)

### A. Prepare Your Code

In VS Code Terminal (`Ctrl+` `):

```bash
# Initialize Git
git init

# Configure Git (one time only)
git config --global user.name "Your Name"
git config --global user.email "your.email@example.com"

# Add all files
git add .

# Create first commit
git commit -m "Initial commit: Mathematical Textbook Analysis Agent"
```

### B. Create GitHub Repository

1. Go to [github.com/new](https://github.com/new)
2. Fill in:
   - **Repository name:** `math-textbook-agent`
   - **Description:** AI-powered mathematical textbook analysis
   - **Public** (or Private if you prefer)
   - ⚠️ **DON'T** check any initialization boxes
3. Click **Create repository**

### C. Push to GitHub

Copy the commands from GitHub's quick setup page, or use:

```bash
# Add GitHub as remote (replace YOUR_USERNAME)
git remote add origin https://github.com/YOUR_USERNAME/math-textbook-agent.git

# Push your code
git branch -M main
git push -u origin main
```

**If asked for password:** Use a [Personal Access Token](https://github.com/settings/tokens), not your password!

---

## ✅ Step 4: Verify Everything Works

### Test Locally:
```bash
# Activate environment
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# Run demo
python textbook_interface.py --demo
```

### Check GitHub:
1. Go to `github.com/YOUR_USERNAME/math-textbook-agent`
2. You should see all your files
3. Click on `README.md` - it should display nicely

---

## 📝 Step 5: Personalize Your Project

### Update These Files:

**1. In `setup.py`:**
```python
author="Your Name",
author_email="your.email@example.com",
url="https://github.com/YOUR_USERNAME/math-textbook-agent",
```

**2. In `LICENSE`:**
```
Copyright (c) 2024 [Your Name]
```

**3. In `README.md` (optional):**
Add badges at the top:
```markdown
![Python](https://img.shields.io/badge/python-v3.8+-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)
[![GitHub stars](https://img.shields.io/github/stars/YOUR_USERNAME/math-textbook-agent.svg)](https://github.com/YOUR_USERNAME/math-textbook-agent/stargazers)
```

### Commit Your Changes:
```bash
git add .
git commit -m "Personalize project information"
git push
```

---

## 🎯 Common Tasks

### Making Changes:
```bash
# After editing files in VS Code
git add .
git commit -m "Describe what you changed"
git push
```

### Adding New Features:
```bash
# Create a branch
git checkout -b new-feature

# Make changes, then:
git add .
git commit -m "Add new feature"
git push origin new-feature

# Create Pull Request on GitHub
```

### Pulling Updates:
```bash
git pull origin main
```

---

## 🔧 Troubleshooting

| Problem | Solution |
|---------|----------|
| "git is not recognized" | Install Git from [git-scm.com](https://git-scm.com) |
| "python is not recognized" | Add Python to PATH or reinstall from [python.org](https://python.org) |
| Can't push to GitHub | Use Personal Access Token, not password |
| Import errors in VS Code | Select correct Python interpreter (Ctrl+Shift+P → "Python: Select Interpreter") |
| Permission denied (Mac/Linux) | Run with `sudo` or check file permissions |

---

## 🎉 Success Checklist

After completing this guide, you should have:

- [ ] All files in a local folder
- [ ] VS Code project working with virtual environment
- [ ] Successful test run (`python test_installation.py`)
- [ ] Git repository initialized
- [ ] Code pushed to GitHub
- [ ] README displaying on GitHub
- [ ] Can run `python textbook_interface.py --demo`

---

## 📚 Next Steps

1. **Star your repository** on GitHub (top-right corner)
2. **Add a description** in GitHub settings
3. **Create issues** for features you want to add
4. **Share your repo** with others who might find it useful
5. **Consider adding:**
   - More test files in `tests/`
   - Examples in `examples/`
   - Documentation in `docs/`
   - GitHub Actions for automated testing

---

## 🆘 Need Help?

1. **Check the docs:** Read `VS_CODE_GITHUB_SETUP.md` for detailed instructions
2. **Test your setup:** Run `python test_installation.py`
3. **Google the error:** Most errors have solutions online
4. **GitHub Docs:** [docs.github.com](https://docs.github.com)
5. **VS Code Docs:** [code.visualstudio.com/docs](https://code.visualstudio.com/docs)

---

**Remember:** 
- Replace `YOUR_USERNAME` with your actual GitHub username
- Keep your Personal Access Token secure
- Commit often, push regularly
- Write good commit messages

Good luck with your project! 🚀
