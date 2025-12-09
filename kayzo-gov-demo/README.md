# KayzoGov Secure Document Intelligence Demo

A working demo for a government agency that provides secure document upload, automatic text extraction, and question answering using AI.

## Features

- Secure document upload (PDF, TXT, Excel files)
- Automatic text extraction (PDF + OCR for scanned docs, Excel)
- Question answering over documents using OpenAI API
- Simple RBAC login (Admin, Analyst, Viewer)
- Fully functional frontend + backend system

## Tech Stack

- **Frontend**: Next.js / React / TypeScript
- **Backend**: FastAPI / Python
- **Authentication**: JWT with RBAC
- **Document Processing**: PyPDF, pytesseract (OCR), openpyxl (Excel)
- **AI**: OpenAI API

## Setup

### Backend

1. Navigate to the backend directory:
```bash
cd kayzo-gov-demo/backend
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Create a `.env` file from `.env.example`:
```bash
cp .env.example .env
```

5. Create a `.env` file (copy from `.env.example` if it exists) and update with your configuration:
   - `JWT_SECRET`: Secret key for JWT tokens
   - `OPENAI_API_KEY`: Your OpenAI API key (required for question answering)
   - `OPENAI_MODEL`: OpenAI model to use (default: gpt-3.5-turbo)

6. Run the backend:
```bash
uvicorn main:app --reload --port 8000
```

### Frontend

1. Navigate to the frontend directory:
```bash
cd kayzo-gov-demo/frontend
```

2. Install dependencies:
```bash
npm install
```

3. Run the development server:
```bash
npm run dev
```

4. Open [http://localhost:3000](http://localhost:3000) in your browser

## Demo Users

- **Admin**: username: `admin`, password: `admin123`
- **Analyst**: username: `analyst`, password: `analyst123`
- **Viewer**: username: `viewer`, password: `viewer123`

## Role Permissions

| Action | Admin | Analyst | Viewer |
|--------|-------|---------|--------|
| Upload docs | ✔️ | ✔️ | ❌ |
| Ask questions | ✔️ | ✔️ | ✔️ |
| View documents | ✔️ | ✔️ | ✔️ |

## API Endpoints

- `POST /login` - Authenticate and receive JWT token
- `POST /upload` - Upload document (Admin/Analyst only)
- `GET /documents` - List user's documents
- `GET /documents/{id}` - Get document details
- `POST /ask` - Ask a question about a document

## Notes

- This is a demo application. For production use, implement proper security measures, database persistence, and error handling.
- OCR functionality requires tesseract-ocr to be installed on the system.
- OpenAI API key is required for question answering functionality. Set `OPENAI_API_KEY` in your `.env` file.
- Supported file formats: PDF, TXT, XLSX, XLS

