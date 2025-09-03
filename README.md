# school_managment_system

Final year project on school management system

## Documentation
- GradeClass filtering: see docs/GradeClassFilter.md

## Entity Relationship Diagram (ERD)

This project already includes an interactive database schema viewer via `django-schema-viewer`.

How to view the ERD/schema:

1. Ensure dependencies are installed and the database schema exists:
   - Create/activate your virtual environment and install requirements:
     - pip install -r requirements.txt
   - Apply migrations so the database has all tables:
     - python manage.py migrate
2. Run the development server:
   - python manage.py runserver
3. Open your browser at:
   - http://127.0.0.1:8000/schema-viewer/

What you get:
- An interactive view of your database tables and their relationships across all installed apps in this project.
- You can inspect models, fields, and foreign-key relationships directly from the browser.

Notes:
- If you’re running with a non-default host/port, adjust the URL accordingly.
- The viewer works with the currently configured database in `config/settings.py` and reflects the schema produced by your migrations.

Optional: Export a diagram image
- The built-in viewer is interactive in the browser. If you need a static image (PNG/SVG) programmatically, a common approach is to use `django-extensions` + `graphviz` locally:
  1) pip install django-extensions graphviz
  2) Add `django_extensions` to `INSTALLED_APPS` (locally) and ensure Graphviz is installed on your system (`dot` command available).
  3) Generate a diagram, for example:
     - python manage.py graph_models -a -g -o erd_all_apps.png
  This optional step is not required for browsing the schema in this project, but can be useful for documentation exports.
