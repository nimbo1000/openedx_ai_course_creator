# Contributing to Curriculum Builder

Thank you for your interest in contributing to Curriculum Builder! This document provides guidelines and information for contributors.

## Table of Contents

- [Code of Conduct](#code-of-conduct)
- [How Can I Contribute?](#how-can-i-contribute)
- [Development Setup](#development-setup)
- [Pull Request Process](#pull-request-process)
- [Code Style](#code-style)
- [Testing](#testing)
- [Reporting Bugs](#reporting-bugs)
- [Feature Requests](#feature-requests)

## Code of Conduct

This project and everyone participating in it is governed by our Code of Conduct. By participating, you are expected to uphold this code.

## How Can I Contribute?

### Reporting Bugs

- Use the GitHub issue tracker
- Include detailed steps to reproduce the bug
- Include your operating system and browser information
- Include any error messages or logs

### Suggesting Enhancements

- Use the GitHub issue tracker
- Describe the enhancement in detail
- Explain why this enhancement would be useful
- Include mockups or examples if applicable

### Pull Requests

- Fork the repository
- Create a feature branch (`git checkout -b feature/amazing-feature`)
- Make your changes
- Add tests if applicable
- Ensure all tests pass
- Submit a pull request

## Development Setup

1. **Fork and clone the repository**
   ```bash
   git clone https://github.com/your-username/curriculum-builder.git
   cd curriculum-builder
   ```

2. **Create a virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Set up environment variables**
   ```bash
   cp env.example .env
   # Edit .env with your configuration
   ```

5. **Run database migrations**
   ```bash
   python manage.py migrate
   ```

6. **Create a superuser (optional)**
   ```bash
   python manage.py createsuperuser
   ```

7. **Run the development server**
   ```bash
   python manage.py runserver
   ```

## Pull Request Process

1. **Update documentation** if you're adding new features or changing existing functionality
2. **Add tests** for new functionality
3. **Ensure all tests pass** before submitting
4. **Update the CHANGELOG.md** with a brief description of your changes
5. **Use conventional commit messages** (e.g., "feat: add new AI model support")
6. **Request review** from maintainers

## Code Style

### Python
- Follow PEP 8 style guidelines
- Use meaningful variable and function names
- Add docstrings for functions and classes
- Keep functions small and focused

### Django
- Follow Django best practices
- Use Django's built-in features when possible
- Write clean, readable views and models
- Use Django forms for data validation

### JavaScript
- Use modern ES6+ syntax
- Follow consistent naming conventions
- Add comments for complex logic
- Use meaningful variable names

### HTML/CSS
- Use semantic HTML
- Follow Bootstrap 5 conventions
- Keep CSS organized and maintainable
- Use consistent indentation

## Testing

### Running Tests
```bash
python manage.py test
```

### Writing Tests
- Write tests for new functionality
- Test both success and error cases
- Use descriptive test names
- Follow the Arrange-Act-Assert pattern

### Test Coverage
- Aim for high test coverage
- Focus on critical business logic
- Test edge cases and error conditions

## Reporting Bugs

When reporting bugs, please include:

1. **Clear description** of the problem
2. **Steps to reproduce** the issue
3. **Expected behavior** vs actual behavior
4. **Environment details** (OS, browser, Python version)
5. **Error messages** or logs
6. **Screenshots** if applicable

## Feature Requests

When suggesting features, please include:

1. **Clear description** of the feature
2. **Use case** and benefits
3. **Implementation suggestions** if you have any
4. **Mockups or examples** if applicable

## Getting Help

- Check existing issues and pull requests
- Search the documentation
- Ask questions in GitHub discussions
- Join our community chat (if available)

## License

By contributing to Curriculum Builder, you agree that your contributions will be licensed under the MIT License.

Thank you for contributing! 🚀 