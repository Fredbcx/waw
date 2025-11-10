# Contributing to WAW

Thank you for your interest in contributing to the World Agent Web ecosystem!

## Current Status

This project is currently in the **Community Validation Phase**. We are primarily seeking:

1. **Feedback** on design
2. **Use case validation** and suggestions
3. **Technical reviews** of the specification
4. **Bug reports** in the reference implementation

## How to Contribute

### Reporting Issues

- Check existing issues before creating a new one
- Use issue templates when available
- Provide clear reproduction steps for bugs
- Include relevant context and examples

### Suggesting Enhancements

- Open an issue with the `enhancement` label
- Describe the problem you're trying to solve
- Explain how your suggestion addresses the problem
- Consider backwards compatibility

### Code Contributions

#### Before You Start

1. Open an issue to discuss the change
2. Wait for maintainer feedback
3. Fork the repository
4. Create a feature branch

#### Development Setup

```bash
git clone https://github.com/yourusername/waw.git
cd waw
pip install -r requirements.txt
```

#### Coding Standards

- Follow PEP 8 for Python code
- Add docstrings to all public functions/classes
- Include type hints where appropriate
- Write tests for new functionality
- Update documentation as needed

#### Testing

```bash
# Run all tests
python -m pytest tests/

# Test specific functionality
python src/examples/weather_service.py
python src/examples/booking_service.py
```

#### Commit Messages

Use clear, descriptive commit messages:

```
feat: add support for OAuth2 authentication
fix: correct manifest schema validation
docs: update API reference with examples
test: add tests for discovery protocol
```

#### Pull Request Process

1. Update README.md with details of changes if needed
2. Update documentation in `docs/` directory
3. Ensure all tests pass
4. Update CHANGELOG.md (if exists)
5. Request review from maintainers

### Documentation Contributions

Documentation improvements are always welcome:

- Fix typos and grammar
- Improve clarity and examples
- Add missing information
- Translate documentation

### Example Services

We welcome new example services that demonstrate:

- Common use cases
- Integration patterns
- Best practices
- Edge cases

Requirements for example services:

- Well-commented code
- Complete error handling
- Documentation in `docs/EXAMPLES.md`
- Test data/mock implementations

## Areas for Contribution

### High Priority

- [ ] Security analysis and recommendations
- [ ] Additional language implementations (JS, Go, Rust)
- [ ] Production deployment patterns
- [ ] Performance benchmarks

### Medium Priority

- [ ] More realistic service examples
- [ ] Integration with popular frameworks
- [ ] Developer tools (CLI, validators)
- [ ] Tutorial content

### Low Priority

- [ ] UI/dashboard for registry
- [ ] Monitoring and analytics
- [ ] Advanced orchestration patterns

## Changes

Changes require special consideration:

1. Open a detailed RFC (Request for Comments) issue
2. Allow time for community discussion
3. Consider backwards compatibility
4. Update specification document
5. Update reference implementation
6. Update all examples and tests

## Code of Conduct

### Our Standards

- Be respectful and inclusive
- Welcome newcomers
- Focus on constructive feedback
- Respect differing opinions
- Assume good intentions

### Unacceptable Behavior

- Harassment or discrimination
- Trolling or insulting comments
- Personal or political attacks
- Publishing private information
- Spam or off-topic content

### Enforcement

Violations may result in temporary or permanent ban from the project.

## Questions?

- Open a GitHub Discussion for general questions
- Use GitHub Issues for specific bugs or features
- Check existing documentation first

## Recognition

Contributors will be recognized in:

- README.md acknowledgments
- Release notes
- Project website (when available)

## License

By contributing, you agree that your contributions will be licensed under the MIT License.

---

Thank you for helping improve the World Agent Web ecosystem!
