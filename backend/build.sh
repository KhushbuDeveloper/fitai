#!/usr/bin/env bash
# Render runs this on every deploy.
set -o errexit

pip install -r requirements.txt

python manage.py collectstatic --no-input
python manage.py migrate
python manage.py createsuperuser --noinput || true

# python manage.py seed_data              # 6 users, 12 exercises, 10 yoga, 13 diet plans
# python manage.py seed_more_exercises    # +30 exercises
# python manage.py seed_more_yoga         # +40 yoga
# python manage.py tag_diet_types         # veg/non-veg tagging