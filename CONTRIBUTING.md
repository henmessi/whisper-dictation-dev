# Contributing to Whisper Dictation

Thank you for your interest in contributing! This document provides guidelines for contributing to the project.

## Getting Started

1. **Fork the repository** on GitHub
2. **Clone your fork** locally:
   ```bash
   git clone https://github.com/YOUR_USERNAME/whisper-dictation.git
   cd whisper-dictation
   ```
3. **Set up development environment**:
   ```bash
   python -m venv venv
   venv\Scripts\activate
   pip install -r requirements.txt
   ```
4. **Create a branch** for your changes:
   ```bash
   git checkout -b feature/your-feature-name
   ```

## Development Guidelines

### Code Style

- Follow **PEP 8** Python style guide
- Use **type hints** for function parameters and returns
- Write **docstrings** for all classes and functions
- Keep functions focused and single-purpose

Example:
```python
def transcribe_audio(self, file_path: str) -> str:
    """
    Transcribe audio file using Whisper API.

    Args:
        file_path: Path to audio file

    Returns:
        Transcribed text string

    Raises:
        APIError: If API call fails
    """
    pass
```

### Testing

Before submitting:

- [ ] Test manually with the app running
- [ ] Verify all features still work
- [ ] Test edge cases
- [ ] Run on Windows 10 and/or 11
- [ ] Check for console errors

### Commit Messages

Write clear, descriptive commit messages:

**Format:**
```
<type>: <description>

[optional body]
```

**Types:**
- `feat` - New feature
- `fix` - Bug fix
- `docs` - Documentation changes
- `refactor` - Code refactoring
- `test` - Adding tests
- `chore` - Maintenance tasks

**Examples:**
```bash
git commit -m "feat: Add auto-paste functionality with win32api"
git commit -m "fix: Prevent button from disappearing after recording"
git commit -m "docs: Update setup instructions for Python 3.11"
```

## Pull Request Process

1. **Update documentation** if needed
2. **Test thoroughly** on Windows
3. **Push to your fork**:
   ```bash
   git push origin feature/your-feature-name
   ```
4. **Create Pull Request** on GitHub
5. **Describe your changes** clearly in the PR description
6. **Wait for review** - maintainers will review your code
7. **Address feedback** if requested
8. **Merge** - Once approved, maintainers will merge

### PR Description Template

```markdown
## Description
Brief description of what this PR does

## Type of Change
- [ ] Bug fix
- [ ] New feature
- [ ] Documentation update
- [ ] Refactoring

## Testing
How was this tested?

## Screenshots (if applicable)
Add screenshots for UI changes

## Checklist
- [ ] Code follows project style guidelines
- [ ] Self-reviewed my own code
- [ ] Commented complex code sections
- [ ] Updated documentation
- [ ] Tested on Windows 10/11
- [ ] No breaking changes
```

## Areas for Contribution

### High Priority

See [Roadmap](docs/ROADMAP.md) for planned features:

- **Auto-Paste** - Automatic paste at cursor position
- **Sound Alerts** - Audio feedback for recording events
- **Hebrew Nikud** - Improved Hebrew vowel marks

### Medium Priority

- **MP3 Compression** - Enable and test MP3 compression
- **Custom Vocabulary** - Refine vocabulary list
- **UI Improvements** - Polish interface

### Documentation

- Improve setup instructions
- Add more troubleshooting tips
- Create video tutorials
- Translate documentation

### Bug Fixes

Check [GitHub Issues](https://github.com/henmessi/whisper-dictation/issues) for open bugs.

## Development Tips

### Before Making Changes

1. Create a commit of stable state
2. Test that everything works
3. Work on one feature at a time

### While Developing

1. Change one file at a time
2. Test immediately after changes
3. Commit frequently
4. If something breaks, revert immediately

### Debugging

Run with console output:
```bash
python whisper_dictation.py
```

Enable debug mode in [config.py](config.py):
```python
DEBUG_MODE = True
```

## Code Review Checklist

Reviewers will check for:

- [ ] Code quality and style
- [ ] Proper error handling
- [ ] No hardcoded credentials
- [ ] Documentation updated
- [ ] No breaking changes
- [ ] Performance considerations
- [ ] Security best practices

## Reporting Bugs

### Before Reporting

1. Check [existing issues](https://github.com/henmessi/whisper-dictation/issues)
2. Try latest version from `main` branch
3. Check [Troubleshooting Guide](docs/TROUBLESHOOTING.md)

### Bug Report Template

```markdown
**Describe the bug**
Clear description of what the bug is

**To Reproduce**
Steps to reproduce:
1. Go to '...'
2. Click on '...'
3. See error

**Expected behavior**
What should happen

**Actual behavior**
What actually happens

**Environment:**
- OS: Windows 10/11
- Python version: 3.x
- App version: x.x.x

**Error messages**
Paste any error messages or logs

**Screenshots**
If applicable, add screenshots
```

## Feature Requests

### Feature Request Template

```markdown
**Feature description**
Clear description of the feature

**Problem it solves**
What problem does this solve?

**Proposed solution**
How would you implement this?

**Alternatives considered**
What other solutions did you consider?

**Additional context**
Any other information
```

## Questions?

- Read [Development Guide](docs/DEVELOPMENT.md)
- Check [Discussions](https://github.com/henmessi/whisper-dictation/discussions)
- Open an issue for clarification

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

## Recognition

Contributors will be:
- Listed in project README
- Mentioned in release notes
- Credited in commit history

Thank you for contributing to Whisper Dictation!
