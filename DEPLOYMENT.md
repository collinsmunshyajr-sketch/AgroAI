# Deploy AgroAI on Render and Netlify

This project uses Render for the FastAPI backend and Netlify for the static frontend.

## 1. Deploy the backend on Render

1. Push this `agroai` folder to a GitHub repository.
2. In Render, create a new Web Service from the repo.
3. Use these settings if Render does not detect `render.yaml` automatically:
   - Runtime: Python
   - Build command: `pip install -r requirements.txt`
   - Start command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
   - Health check path: `/health`
4. Add environment variables:
   - `APP_ENV=production`
   - `SECRET_KEY=<a long random secret>`
   - `ALLOWED_ORIGINS=https://your-netlify-site.netlify.app`
   - `OPENWEATHERMAP_API_KEY=<optional OpenWeatherMap key>`
   - `DATABASE_URL=<Render Postgres internal connection string>` if you do not use the `render.yaml` blueprint
5. Copy the Render service URL, for example `https://agroai-api.onrender.com`.

## 2. Deploy the frontend on Netlify

1. In Netlify, create a new site from the same repository.
2. If the repository root contains the `agroai` folder, set Base directory to `agroai`.
3. Use these build settings:
   - Build command: `node scripts/write-netlify-config.mjs`
   - Publish directory: `frontend`
4. Add an environment variable:
   - `API_BASE=https://your-render-service.onrender.com`
5. Deploy the site.

## 3. Finish CORS

After Netlify gives you the final site URL, go back to Render and update:

```text
ALLOWED_ORIGINS=https://your-netlify-site.netlify.app
```

Then redeploy the Render service.

## Notes

- The Render blueprint creates a free Postgres database for demo persistence.
- Render free Postgres databases currently expire after 30 days. For production, upgrade Postgres or use another managed database and set `DATABASE_URL` to its connection string.
- Render free web services can sleep after inactivity, so the first API request may be slow.
