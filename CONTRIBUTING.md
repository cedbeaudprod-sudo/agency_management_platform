# Contributing to Agency Management Platform

Thank you for your interest in contributing to this project! This document provides guidelines and instructions for contributing.

## 📋 Table of Contents

- [Code of Conduct](#code-of-conduct)
- [Getting Started](#getting-started)
- [Development Setup](#development-setup)
- [Making Changes](#making-changes)
- [Pull Request Process](#pull-request-process)
- [Coding Standards](#coding-standards)

## Code of Conduct

Please be respectful and constructive in all interactions. We're all here to build something great together.

## Getting Started

1. Fork the repository
2. Clone your fork locally
3. Set up your development environment
4. Create a feature branch
5. Make your changes
6. Submit a pull request

## Development Setup

### Prerequisites

- Python 3.11 or higher
- Git
- Virtual environment tool (venv, conda, etc.)

### Installation

```bash
# Clone your fork
git clone https://github.com/YOUR_USERNAME/agency-management-platform.git
cd agency-management-platform

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or
.\venv\Scripts\activate   # Windows

# Install dependencies with dev extras
pip install -e ".[dev]"

# Install pre-commit hooks
pre-commit install
```

### Running the Application

```bash
streamlit run app.py
```

### Running Tests

```bash
pytest
```

## Making Changes

### Branch Naming

Use descriptive branch names:

- `feature/add-customer-export` - New features
- `bugfix/fix-policy-filter` - Bug fixes
- `docs/update-readme` - Documentation
- `refactor/cleanup-data-module` - Code refactoring

### Commit Messages

Follow conventional commit format:

```
type(scope): description

[optional body]

[optional footer]
```

Types:
- `feat`: New feature
- `fix`: Bug fix
- `docs`: Documentation
- `style`: Formatting, no code change
- `refactor`: Code restructuring
- `test`: Adding tests
- `chore`: Maintenance

Examples:
```
feat(policies): add bulk export functionality
fix(dashboard): correct KPI calculation for retention rate
docs(readme): update installation instructions
```

## Pull Request Process

1. **Update documentation** if needed
2. **Add tests** for new features
3. **Ensure all tests pass** locally
4. **Update CHANGELOG.md** with your changes
5. **Create a descriptive PR** with:
   - Clear title
   - Description of changes
   - Screenshots (for UI changes)
   - Related issue numbers

### PR Checklist

- [ ] Code follows project style guidelines
- [ ] Self-review completed
- [ ] Documentation updated
- [ ] Tests added/updated
- [ ] All tests passing
- [ ] CHANGELOG updated

## Coding Standards

### Python Style

- Follow PEP 8
- Use type hints
- Maximum line length: 100 characters
- Use Black for formatting
- Use isort for imports

### Streamlit Best Practices

- Use `@st.cache_data` for data loading
- Keep page files focused and modular
- Use session state for complex interactions
- Follow the existing component patterns

### Documentation

- Add docstrings to all functions
- Keep README up to date
- Comment complex logic

### File Structure

```
pages/
├── 2_📋_Feature.py     # Feature pages with emoji prefixes
config/
├── settings.py          # Configuration
data/
├── sample_data.py       # Data generators
```

## Questions?

Open an issue with the `question` label or reach out to the maintainers.

---

Thank you for contributing! 🎉
