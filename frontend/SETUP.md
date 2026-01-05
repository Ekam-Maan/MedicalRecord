# Frontend Setup Guide

## Prerequisites

- Node.js 16 or higher
- npm or yarn

## Installation Steps

1. **Install dependencies**:
```bash
npm install
```

2. **Start the development server**:
```bash
npm run dev
```

The application will be available at `http://localhost:3000`

## Build for Production

```bash
npm run build
```

The built files will be in the `dist/` directory.

## Environment Variables

Create a `.env` file in the frontend directory (optional):
```
VITE_API_URL=http://localhost:8000
```

## Notes

- The frontend is configured to proxy API requests to `http://localhost:8000`
- Make sure the backend server is running before using the frontend
- The app uses Tailwind CSS for styling
