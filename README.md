# SmartShop-AI

## Deploy a free demo on PythonAnywhere

This guide is for a demo, not for storing real customer information. The free
account has limits, and this project handles customer records and documents.
Do not upload real customer documents or sensitive data.

1. Push the project to GitHub, then create a PythonAnywhere Beginner account.
2. In PythonAnywhere, open a Bash console and clone your repository:

   ```bash
   git clone <your-repository-url>
   cd <your-repository-folder>
   ```

3. Create a virtual environment using a Python version available on
   PythonAnywhere. Use that same version when creating the web app, then
   install the project dependencies:

   ```bash
   mkvirtualenv --python=/usr/bin/python3.13 smartshop-venv
   pip install -r requirements.txt
   python manage.py migrate
   python manage.py collectstatic --no-input
   ```

   Replace `python3.13` with the Python version available in your account.
   If your free account cannot fit the dependencies, you can reuse its system
   packages with `mkvirtualenv --system-site-packages` only after verifying
   that all required imports and the saved ML model work with those versions.
   For that fallback, do not run `pip install -r requirements.txt`. Before
   migrating or collecting static files, run:

   ```bash
   export WHITENOISE_ENABLED=False
   unset DATABASE_URL
   python manage.py migrate
   python manage.py collectstatic --no-input
   ```

   Also set `WHITENOISE_ENABLED=False` in the WSGI file and use
   PythonAnywhere's `/static/` mapping below. System packages may differ from
   the versions in `requirements.txt`.
4. From the **Web** tab, add a web app using **Manual configuration** and the
   same Python version. Set its virtualenv to
   `/home/<your-username>/.virtualenvs/smartshop-venv`.
5. Edit the WSGI file linked from the Web tab. Set the project path and
   environment variables before creating the Django application:

   ```python
   import os
   import sys

   project_path = "/home/<your-username>/<your-repository-folder>"
   sys.path.insert(0, project_path)

   os.environ["DJANGO_SETTINGS_MODULE"] = "smartshop_ai.settings"
   os.environ["DEBUG"] = "False"
   # Set this to False only when using PythonAnywhere's built-in static mapping
   # instead of installing WhiteNoise.
   os.environ["WHITENOISE_ENABLED"] = "False"
   os.environ["SECRET_KEY"] = "<paste-a-new-random-secret-here>"
   os.environ["ALLOWED_HOSTS"] = "<your-username>.pythonanywhere.com"
   os.environ["CSRF_TRUSTED_ORIGINS"] = "https://<your-username>.pythonanywhere.com"

   from django.core.wsgi import get_wsgi_application
   application = get_wsgi_application()
   ```

   Generate the secret locally with
   `python -c "import secrets; print(secrets.token_urlsafe(50))"`. Keep it out
   of GitHub. Replace each placeholder with your actual username, folder, and
   generated secret.
6. In the Web tab's **Static files** section, map `/static/` to
   `/home/<your-username>/<your-repository-folder>/staticfiles`.
   Save the configuration and click **Reload**.

The app will create a fresh SQLite database when you run migrations; the
git-ignored local database and existing uploads are not copied. Do not map
`/media/` as a public static directory: uploaded customer documents should not
be exposed to anyone who knows a file URL. The free demo setup does not configure
protected document storage.
