# SmartShop-AI

## Deploy to Railway

1. Push this repository to GitHub and create a Railway project from the repository.
2. Add a Railway PostgreSQL database to the project. Set the web service's
   `DATABASE_URL` variable to the PostgreSQL service's `DATABASE_URL` reference
   (for example, `${{Postgres.DATABASE_URL}}`).
3. Set these variables on the web service:
   - `SECRET_KEY`: a new, randomly generated secret; do not reuse the development key.
   - `DEBUG`: `False`
   - `ALLOWED_HOSTS`: your Railway domain, such as `your-app.up.railway.app`
   - `CSRF_TRUSTED_ORIGINS`: the HTTPS origin, such as `https://your-app.up.railway.app`
4. Generate a Railway domain and deploy. `railway.json` collects static files
   during the build, applies database migrations at startup, and starts Gunicorn
   on Railway's assigned port.

Uploaded customer documents are stored on the local filesystem by default.
Railway's filesystem is ephemeral, so attach a persistent volume mounted at
`/app/media` and set `MEDIA_ROOT=/app/media` to retain uploads across deploys.
The local SQLite database and `media/` directory are git-ignored; existing local
records and uploads are not included in the deployment.
