# FitAI Coach — Admin Frontend (React + Vite + Tailwind)

Connects to the Django backend — every API call goes through `src/lib/api.ts`, pointing at `http://localhost:8000/api`. No Prisma anywhere; this is a pure frontend client calling Django REST Framework endpoints.

## Setup
```bash
npm install
npm run dev
```
Opens at http://localhost:5173. Make sure the Django backend (see ../fitai-backend) is running on port 8000 first, or the pages will show a connection error.

## Pages
- **Dashboard** (`/`) — live stats: user count, premium split, content counts, recent users table
- **Users** (`/users`) — list + create form, calls `GET/POST /api/users/`
- **Content Library** (`/content`) — tabbed view of Exercises / Yoga / Diet Plans, calls the respective `/api/*/` endpoints

## Changing the API URL
Edit `API_BASE_URL` in `src/lib/api.ts` — e.g. point it at your deployed Django server instead of localhost when you go live.

## Build for production
```bash
npm run build
```
Outputs to `dist/` — deploy to Vercel, Netlify, or serve as static files from your Django/Nginx server.
