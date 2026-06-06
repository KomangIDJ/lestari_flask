# Lestari Flask

Flask starter project with a best-practice app factory structure and Jinja2 templates.

## Structure

- `app/` application package
- `app/templates/` Jinja2 templates
- `app/static/` CSS, JavaScript, and images
- `instance/` local-only configuration and runtime files
- `wsgi.py` production entry point

## Quick start

1. Create and activate a virtual environment.
2. Install dependencies:

```bash
pip install -r requirements.txt
```

3. Copy `.env.example` to `.env` and adjust values if needed.
4. Run the app:

```bash
flask --app wsgi run
```

## Notes

- Use blueprints for feature modules.
- Keep reusable Jinja2 layout pieces in `app/templates/partials/`.
- Put configuration in `app/config.py` and environment-specific overrides in `.env`.

