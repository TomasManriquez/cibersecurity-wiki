# CyberSec Wiki - Simplified Version

A streamlined cybersecurity knowledge management system with AI-powered chat capabilities, document management, and role-based access control.

## 🚀 Features

### Core Features (Simplified Version)
- **🔐 Authentication & Authorization**
  - JWT-based authentication with refresh tokens
  - Role-based access control (Admin, User SEREMI, User Reader)
  - Secure password hashing and session management

- **📚 Document Management**
  - Full CRUD operations for markdown documents
  - Version control and audit trail
  - File attachments support
  - Categories and tagging system
  - Confidentiality levels (Public, Internal, Confidential, Restricted)
  - Export to PDF/Markdown

- **🤖 AI Chat with RAG**
  - Local AI integration using Ollama + LLaMA 3.1 7B
  - Retrieval-Augmented Generation (RAG) system
  - Context-aware responses using document embeddings
  - Chat session management with history
  - User feedback system

- **📊 Dashboard & Analytics**
  - Real-time system metrics
  - Document and user statistics
  - Recent activity overview

### Removed Features (from Full Version)
- ❌ Vulnerability Management (SAST/DAST reports)
- ❌ CIS Controls Audit System
- ❌ Vault Secrets Management
- ❌ Prometheus/Grafana Monitoring
- ❌ Centralized Logging (Loki)

## 🏗️ Architecture

### Technology Stack
- **Backend**: FastAPI (Python 3.11+)
- **Frontend**: React 18.2+ with TypeScript
- **Database**: PostgreSQL 15
- **Cache**: Redis 7
- **AI/ML**: Ollama + LLaMA 3.1 7B, Sentence Transformers
- **Vector DB**: ChromaDB for embeddings
- **Containerization**: Docker & Docker Compose

### System Components
```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   React Frontend│    │   FastAPI       │    │   PostgreSQL    │
│   (Port 3000)   │◄──►│   Backend       │◄──►│   (Port 5432)   │
└─────────────────┘    │   (Port 8000)   │    └─────────────────┘
                       └─────────────────┘
                                │
                       ┌─────────────────┐    ┌─────────────────┐
                       │   Ollama AI     │    │   Redis Cache   │
                       │   (Port 11434)  │    │   (Port 6379)   │
                       └─────────────────┘    └─────────────────┘
```

## 🚀 Quick Start

### Prerequisites
- Docker and Docker Compose
- Git
- At least 8GB RAM (for AI model)

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd cybersec-wiki-simplified
   ```

2. **Start the services**
   ```bash
   docker-compose -f docker-compose-simplified.yml up -d
   ```

3. **Wait for services to start**
   ```bash
   # Check service status
   docker-compose -f docker-compose-simplified.yml ps
   
   # View logs
   docker-compose -f docker-compose-simplified.yml logs -f
   ```

4. **Initialize AI Model (First Time)**
   ```bash
   # Pull the LLaMA model
   docker exec -it cybersec_wiki_ollama ollama pull llama3.1:7b
   ```

5. **Access the Application**
   - Frontend: http://localhost:3000
   - API Documentation: http://localhost:8000/docs
   - Alternative: http://localhost (via Nginx)

### Default Credentials
```
Admin:     admin / admin123
User:      user / user123  
Reader:    reader / reader123
```

## 📋 Usage Guide

### Document Management
1. **Create Document**: Click "New Document" → Fill title, content, tags → Save
2. **Edit Document**: Click edit icon → Modify content → Save
3. **Upload Files**: In document editor → Upload Attachment button
4. **Export**: Download as PDF or Markdown

### AI Chat
1. **Start Chat**: Click "Start New Chat" → Enter optional title
2. **Send Messages**: Type in input box → Press Enter or Send
3. **Provide Feedback**: Use thumbs up/down on AI responses
4. **View Sources**: Click book icon to see referenced documents

### User Roles
- **Admin**: Full system access, user management
- **User SEREMI**: Create/edit documents, use AI chat
- **User Reader**: Read documents, use AI chat

## 🔧 Configuration

### Environment Variables
Create a `.env` file in the backend directory:

```env
# Database
DATABASE_URL=postgresql://wiki_user:wiki_password_2024!@postgres:5432/cybersec_wiki

# Redis
REDIS_URL=redis://redis:6379/0

# Security
SECRET_KEY=your-secret-key-change-in-production
JWT_SECRET=your-jwt-secret-change-in-production

# AI Service
OLLAMA_BASE_URL=http://ollama:11434
```

### Customization
- **AI Model**: Modify `OLLAMA_MODEL` in backend config
- **Authentication**: Adjust token expiration in config
- **File Upload**: Configure size limits in backend settings

## 🔒 Security Features

- JWT tokens with refresh mechanism
- Password hashing with bcrypt
- CORS protection
- Input validation and sanitization
- Role-based access control
- Audit logging
- Confidentiality level enforcement

## 📈 Performance Optimization

- Redis caching for frequent queries
- Database query optimization
- Lazy loading for documents
- Debounced search
- Optimistic UI updates

## 🛠️ Development

### Local Development (without Docker)
1. **Backend Setup**
   ```bash
   cd backend
   pip install -r requirements.txt
   python -m alembic upgrade head
   uvicorn app.main:app --reload
   ```

2. **Frontend Setup**
   ```bash
   cd frontend
   npm install
   npm start
   ```

### Adding New Features
1. Backend: Add API endpoints in `backend/app/api/v1/`
2. Frontend: Create React components in `frontend/src/components/`
3. Update TypeScript types in `frontend/src/types/`
4. Add state management in `frontend/src/stores/`

## 🧪 Testing

```bash
# Backend tests
cd backend
pytest tests/

# Frontend tests
cd frontend
npm test
```

## 📚 API Documentation

Interactive API documentation available at:
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Key Endpoints
- `POST /api/v1/auth/login` - User authentication
- `GET /api/v1/documents` - List documents
- `POST /api/v1/documents` - Create document
- `POST /api/v1/chat/query` - AI chat query
- `GET /api/v1/dashboard/stats` - System statistics

## 🐛 Troubleshooting

### Common Issues

1. **Ollama not starting**
   ```bash
   # Check Ollama logs
   docker logs cybersec_wiki_ollama
   
   # Restart Ollama service
   docker-compose restart ollama
   ```

2. **Database connection failed**
   ```bash
   # Check PostgreSQL logs
   docker logs cybersec_wiki_db
   
   # Reset database volume
   docker-compose down -v
   docker-compose up -d
   ```

3. **Frontend not loading**
   ```bash
   # Check frontend logs
   docker logs cybersec_wiki_frontend
   
   # Rebuild frontend
   docker-compose build frontend
   ```

### Performance Issues
- Increase Docker memory allocation (minimum 8GB)
- Monitor resource usage: `docker stats`
- Scale services if needed

## 📄 License

This project is proprietary software. All rights reserved.

## 🤝 Support

For support and questions:
- Check the troubleshooting section
- Review API documentation
- Check application logs
- Contact system administrator

## 🔄 Migration from Full Version

To migrate from the full CyberSec Wiki version:
1. Backup PostgreSQL database
2. Export document data
3. Install simplified version
4. Import data into new system
5. Verify functionality

The simplified version maintains full compatibility with document data and user accounts from the full version.