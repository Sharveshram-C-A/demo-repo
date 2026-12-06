# Ink & Ideas — Django Blog (Vercel-ready starter)

A responsive Django blog with:
- Public blog listing and detail pages
- Account registration, login, and logout using Django's session authentication
- Authenticated users can publish posts
- Authors can delete their own posts; staff users can delete any post
- Django admin
- SQLite for local development and Supabase PostgreSQL through `DATABASE_URL` in production
- WhiteNoise static-file handling

## 1. Run locally

Requires Python 3.10+.

```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
```

Copy `.env.example` to `.env` and set a real `SECRET_KEY`. Django does not automatically load `.env` files, so either export the variables in your shell or install/use a local dotenv loader. For a quick local run, the defaults work with SQLite, but set `DEBUG=True`.

```bash
python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

Open http://127.0.0.1:8000. Anyone can read posts. Visitors can register. Logged-in users can publish; only the author (or a staff account) can delete a post.

## 2. Deploy to Vercel

Vercel has native zero-configuration Django support. It detects `manage.py`, reads `WSGI_APPLICATION` from `blogsite/settings.py`, runs `collectstatic` when `STATIC_ROOT` is configured, and serves static assets through its CDN. This project intentionally does not include a custom `vercel.json` or `/api` wrapper; the native Django detection is the current recommended path.

### Important database note

Vercel functions have an ephemeral filesystem. **Do not use SQLite as your production database on Vercel**: data can disappear and separate function instances do not share the same local database. This project uses **Supabase PostgreSQL** in production. Django stores blog posts, user accounts, and session records in that database. Authentication remains Django's built-in session-based authentication; Supabase Auth is not enabled.

### Push to GitHub and import

1. Create a GitHub repository and upload this project's files (the contents of this ZIP, not the ZIP itself).
2. In Vercel, choose **Add New → Project**, import the repository, and deploy. Keep the project root directory set to the folder containing `manage.py`.
3. Vercel detects Django automatically; no custom routing file is required.
4. In Vercel Project → Settings → Environment Variables, add the variables below.
5. Redeploy after adding/changing environment variables.

### Required Vercel environment variables

| Name | Example / purpose |
|---|---|
| `SECRET_KEY` | A long, unique, random Django secret. Never commit it. |
| `DEBUG` | `False` |
| `ALLOWED_HOSTS` | `your-project.vercel.app,your-custom-domain.com` |
| `CSRF_TRUSTED_ORIGINS` | `https://your-project.vercel.app,https://your-custom-domain.com` |
| `DATABASE_URL` | Supabase PostgreSQL connection string |

Optional:
- `SECURE_SSL_REDIRECT=0` (Vercel terminates HTTPS; set to `1` only if your deployment is configured to support the redirect correctly).

### Get your Supabase database URL

1. Open your Supabase project.
2. Go to **Project Settings → Database**.
3. Find **Connection string**, choose **URI**, and copy the connection string.
4. Replace the password placeholder with your database password. URL-encode special characters in the password.
5. For Vercel/serverless hosting, use the **Session Pooler** connection string if your direct database host is not reachable (for example, due to IPv6 connectivity).
6. Add the full URI to Vercel as `DATABASE_URL`. Never commit it to GitHub.

A Supabase URI commonly looks like:

```text
postgresql://USER:PASSWORD@HOST:5432/DATABASE?sslmode=require
```

Keep the full connection URL and database password private. The app sets `conn_max_age=0` for serverless requests and requires SSL in production.

### Database migrations and first admin user

Django schema migrations must be applied to your Supabase PostgreSQL database. The simplest reliable initial setup is to run these commands from your own computer with the production environment variables set:

```bash
python manage.py migrate
python manage.py createsuperuser
```

For example, in PowerShell:

```powershell
$env:SECRET_KEY="your-production-secret"
$env:DEBUG="False"
$env:ALLOWED_HOSTS="your-project.vercel.app"
$env:CSRF_TRUSTED_ORIGINS="https://your-project.vercel.app"
$env:DATABASE_URL="your-provider-postgres-url"
python manage.py migrate
python manage.py createsuperuser
```

Do not run migrations on every web request. If you change models later, run `python manage.py makemigrations` locally, commit the migration files, then run `python manage.py migrate` against the production database.

### Static files

`STATIC_ROOT` is configured as `staticfiles/`. Vercel's Django integration automatically runs `collectstatic` during the build and serves the collected files through its CDN. You normally do not need to commit the generated `staticfiles/` directory. WhiteNoise is included as an additional static-file middleware.

## 3. Security and behavior

- Passwords are hashed by Django; they are never stored as plain text.
- Login state is maintained with Django's database-backed session framework.
- Logout is a POST form protected by CSRF, not a GET link.
- Add/delete operations require login and CSRF protection.
- A user can delete only their own posts. Staff/superusers can delete any post.
- Set `DEBUG=False` and a strong `SECRET_KEY` in production.
- Use HTTPS and keep Supabase database credentials and Django secret keys out of source control. This server-rendered Django app does not need a Supabase project URL or anon key; it connects to Supabase PostgreSQL from the backend.
- This starter does not include email verification, password-reset email delivery, image uploads, comments, or moderation workflows.

## 4. Main project structure

```text
blogsite/                 Django project settings and URLs
posts/                    Blog model, forms, views, URLs, admin, migration
templates/                HTML templates
static/css/site.css       Responsive styling
.env.example              Environment variable template
```
