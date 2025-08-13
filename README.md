# Curriculum Builder

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python](https://img.shields.io/badge/python-3.8+-blue.svg)](https://www.python.org/downloads/)
[![Django](https://img.shields.io/badge/django-5.0+-green.svg)](https://www.djangoproject.com/)

An AI-powered Django web application for creating comprehensive course curricula with intelligent content generation, hierarchical visualization, and Open edX export capabilities.

## 🌟 Features

### 🤖 AI-Powered Generation
- **Smart Curriculum Creation**: Generate complete course structures using any OpenAI-compatible AI service
- **Context-Aware Content**: AI considers existing course structure to avoid duplicates and ensure logical progression
- **Service-Agnostic**: Works with OpenAI, DeepSeek, Anthropic, Azure OpenAI, local models, and more
- **Intelligent Modifications**: Use natural language to modify and improve existing curricula

### 📚 Course Management
- **Hierarchical Visualization**: View course content in an organized, expandable tree structure
- **JSON Editor**: Direct JSON editing for advanced users and precise control
- **Course Settings**: Comprehensive metadata management for Open edX compatibility
- **Database Storage**: Reliable JSONField-based storage with ACID compliance

### 🎓 Open edX Integration
- **One-Click Export**: Export courses as Open edX-compatible tarballs
- **Full Compatibility**: Generates proper XML structure, HTML content, and course policies
- **Ready to Import**: Direct import into Open edX Studio or LMS
- **Customizable Settings**: Configure organization, course run, dates, and policies

### 🎨 Modern Interface
- **Responsive Design**: Beautiful Bootstrap 5 interface that works on all devices
- **Interactive Elements**: Expandable content, collapsible sections, and smooth animations
- **User-Friendly**: Intuitive navigation and clear visual hierarchy
- **Accessibility**: Designed with accessibility best practices

## 🚀 Quick Start

### Prerequisites
- Python 3.8 or higher
- pip package manager
- AI service API key (OpenAI, DeepSeek, Anthropic, etc.)

### Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/your-username/curriculum-builder.git
   cd curriculum-builder
   ```

2. **Create virtual environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment**
   ```bash
   cp env.example .env
   # Edit .env with your AI service credentials
   ```

5. **Run migrations**
   ```bash
   python manage.py migrate
   ```

6. **Start the server**
   ```bash
   python manage.py runserver
   ```

7. **Access the application**
   Open your browser and go to `http://localhost:8000`

## ⚙️ Configuration

### Environment Variables

Create a `.env` file in the project root:

```env
# Required: Your AI service API key
AI_API_KEY=your_api_key_here

# Optional: AI service base URL (defaults to OpenAI)
AI_BASE_URL=https://api.openai.com/v1

# Optional: AI model name (defaults to gpt-3.5-turbo)
AI_MODEL=gpt-3.5-turbo

# Django settings
SECRET_KEY=your-secret-key-here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1
```

### Supported AI Services

| Service | API Key Format | Base URL | Example Model |
|---------|----------------|----------|---------------|
| OpenAI | `sk-...` | `https://api.openai.com/v1` | `gpt-4` |
| DeepSeek | `sk-...` | `https://api.deepseek.com` | `deepseek-chat` |
| Anthropic | `sk-ant-...` | `https://api.anthropic.com` | `claude-3-sonnet-20240229` |
| Azure OpenAI | `your-key` | `https://your-resource.openai.azure.com/openai/deployments/your-deployment` | `gpt-35-turbo` |
| Local/Self-hosted | `sk-local-key` | `http://localhost:1234/v1` | `llama2` |

## 📖 Usage

### Creating a Course

1. **Navigate to Course Creation**
   - Click "Create New Course" from the main page
   - Ensure your AI service is properly configured

2. **Fill Course Details**
   - **Title**: Main topic of your course
   - **Description**: Optional course description
   - **Topic Description**: Goals and target audience
   - **Max Depth**: Curriculum depth (1-5 levels)
   - **Importance Threshold**: Stop at topics with importance ≤ this value (1-10)

3. **Generate Curriculum**
   - Click "Generate Course" and wait for AI processing
   - The AI will create a hierarchical curriculum structure
   - Content is generated with context awareness

### Managing Courses

#### Hierarchical View
- **Expandable Sections**: Click to expand/collapse course sections
- **Content Preview**: See truncated content with "Show more" options
- **Visual Hierarchy**: Color-coded borders indicate depth levels
- **Quick Navigation**: Jump to specific sections easily

#### JSON Editor
- **Direct Editing**: Modify curriculum structure directly in JSON format
- **Syntax Validation**: Automatic JSON validation before saving
- **Version Control**: Track changes through the interface
- **Advanced Control**: Precise control over curriculum structure

#### AI Assistant
- **Natural Language**: Describe desired changes in plain English
- **Smart Modifications**: AI understands context and makes appropriate changes
- **Multiple Actions**: Modify, expand, reorganize, or improve content
- **Real-time Processing**: See changes applied immediately

### Exporting to Open edX

1. **From Course Detail Page**
   - Click "Export to Open edX" button
   - Download the generated `.tar.gz` file

2. **Import to Open edX**
   - Upload the tarball to Open edX Studio
   - Or use the management command: `python manage.py cms import /path/to/course.tar.gz`

3. **Customize Settings**
   - Configure organization, course run, and dates
   - Set grading policies and course features
   - Adjust advanced modules and benefits

## 🏗️ Architecture

### Technology Stack
- **Backend**: Django 5.0.2
- **Database**: SQLite (production: PostgreSQL/MySQL)
- **Frontend**: Bootstrap 5, jQuery
- **AI Integration**: OpenAI-compatible API client
- **Storage**: JSONField for curriculum data

### Project Structure
```
curriculum_builder/
├── curriculum_builder/     # Django project settings
├── courses/               # Main application
│   ├── models.py         # Course and curriculum models
│   ├── views.py          # Web views and API endpoints
│   ├── services.py       # AI integration and business logic
│   ├── exporters.py      # Open edX export functionality
│   └── templates/        # HTML templates
├── static/               # CSS, JavaScript, and assets
├── requirements.txt      # Python dependencies
└── manage.py            # Django management script
```

## 🔧 Development

### Running Tests
```bash
python manage.py test
```

### Code Style
- Python: PEP 8
- Django: Django best practices
- JavaScript: ES6+ with consistent naming
- HTML/CSS: Semantic HTML with Bootstrap 5

### Contributing
See [CONTRIBUTING.md](CONTRIBUTING.md) for detailed guidelines.

## 📋 Limitations

### Current Limitations
- **AI Service Dependency**: Requires external AI service API key
- **Single User**: No multi-user authentication system
- **No Version Control**: No built-in curriculum versioning
- **Limited Media**: No support for images, videos, or files
- **Basic Authentication**: No user registration or roles

### Known Issues
- Large curricula may have performance issues
- AI service rate limits may affect generation speed
- Open edX export requires manual date configuration
- No automatic backup system

## 🚀 Future Enhancements

### Planned Features
- **Multi-User Support**: User authentication and role-based access
- **Version Control**: Curriculum versioning and history
- **Collaboration**: Real-time collaborative editing
- **Media Support**: Image, video, and file uploads
- **Templates**: Pre-built curriculum templates
- **Analytics**: Usage statistics and insights
- **API**: RESTful API for external integrations
- **Mobile App**: Native mobile application

### Technical Improvements
- **Performance**: Caching and optimization
- **Testing**: Comprehensive test coverage
- **Documentation**: API documentation and guides
- **Deployment**: Docker and cloud deployment guides
- **Monitoring**: Error tracking and performance monitoring

## 🤝 Contributing

We welcome contributions! Please see our [Contributing Guidelines](CONTRIBUTING.md) for details.

### Ways to Contribute
- 🐛 Report bugs
- 💡 Suggest new features
- 📝 Improve documentation
- 🔧 Submit pull requests
- 🌟 Star the repository

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- Django community for the excellent web framework
- OpenAI and other AI service providers
- Bootstrap team for the responsive UI framework
- Open edX community for the learning platform
- All contributors and users of this project

## 📞 Support

- 📧 **Issues**: [GitHub Issues](https://github.com/your-username/curriculum-builder/issues)
- 📖 **Documentation**: [Wiki](https://github.com/your-username/curriculum-builder/wiki)
- 💬 **Discussions**: [GitHub Discussions](https://github.com/your-username/curriculum-builder/discussions)

---

**Made with ❤️ for the education community** 