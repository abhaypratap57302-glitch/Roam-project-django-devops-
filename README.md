# Roam

A travel booking website built with Django. Visitors can browse destinations, search them, and send a trip request. The owner manages everything from the Django admin.

> Practice project for learning Django and DevOps: local development, deployment on AWS EC2, and (next) containers.

## Tech stack

| Part | Technology |
|---|---|
| Backend | Python 3.12+, Django 6.1 |
| Database | SQLite (file: `db.sqlite3`) |
| Production server | gunicorn behind nginx, started by systemd |
| Static files | WhiteNoise |
| Hosting | AWS EC2 (Ubuntu 24.04) |

## Project structure

The Django project lives in the `roam/` folder of this repository.

```
roam/
├── manage.py
├── requirements.txt
├── wander/                      project settings
│   ├── settings.py
│   ├── urls.py
│   ├── wsgi.py                  entry point used by gunicorn
│   └── asgi.py
└── travel/                      the app
    ├── models.py                Destination, Package, Booking
    ├── views.py                 home (with search) and book
    ├── forms.py                 BookingForm
    ├── urls.py
    ├── admin.py
    ├── tests.py
    ├── migrations/              database change history
    ├── management/commands/
    │   └── seed.py              adds sample data: python manage.py seed
    ├── templates/travel/        base.html, home.html, book.html
    └── static/travel/
        ├── style.css
        └── img/                 SVG scenes (sea, mountain, beach, heritage, paris, agra)
```

## Run it locally

You need Python 3.12 or newer.

**Windows (PowerShell):**

```powershell
git clone https://github.com/<your-username>/Roam-project-django-devops-.git
cd Roam-project-django-devops-\roam
python -m venv venv
venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python manage.py migrate
python manage.py seed
python manage.py createsuperuser
python manage.py runserver
```

**Linux / macOS:** the same, except activate with `source venv/bin/activate`.

Then open <http://127.0.0.1:8000> for the site and <http://127.0.0.1:8000/admin/> for the admin.

If PowerShell blocks the activate script, run `Set-ExecutionPolicy -Scope Process -ExecutionPolicy RemoteSigned` first.

## Using the admin

- **Destinations:** add a name, region, tagline, starting price, rating, and choose a **Theme**. The theme decides which drawing the card shows.
- **Packages:** the two cards in the "Tour packages" section.
- **Bookings:** every trip request sent through the booking form.
- **Image url:** optional. Paste a link to a photo to replace the drawing on a card.

### Adding a new drawing (theme)

1. Save the SVG in `travel/static/travel/img/`, for example `tokyo.svg`.
2. Add a CSS rule in `travel/static/travel/style.css`:
   ```css
   .t-tokyo { background-image: url("img/tokyo.svg"); background-color: #cccccc; }
   ```
3. Add the theme to `THEMES` in `travel/models.py`: `("tokyo", "Tokyo")`
4. Run `python manage.py makemigrations travel` and `python manage.py migrate`.
5. In the admin, set the destination's **Theme** to Tokyo.

The theme name must match the CSS class: theme `tokyo` uses the class `t-tokyo`.

## Configuration

`wander/settings.py` reads these environment variables:

| Variable | Purpose | Default if missing |
|---|---|---|
| `DJANGO_SECRET_KEY` | Signing key. Keep it private | A placeholder, for development only |
| `DJANGO_DEBUG` | `1` = debug on, `0` = off | `1` (**on**) |
| `DJANGO_ALLOWED_HOSTS` | Comma-separated host names the site answers to | `localhost,127.0.0.1` |

**Always set `DJANGO_DEBUG=0` and a real `DJANGO_SECRET_KEY` in production.** The defaults are only safe on your own laptop.

Generate a key with:

```bash
python3 -c "import secrets; print(secrets.token_urlsafe(50))"
```

## Deploy on AWS EC2

```
Browser -> security group (port 80) -> nginx -> gunicorn (127.0.0.1:8000) -> wsgi.py -> Django
```

**Prerequisites:** an Ubuntu 24.04 instance (Python 3.12) with a security group that allows SSH (22) from your IP and HTTP (80) from anywhere.

1. Install the programs and get the code:
   ```bash
   sudo apt update
   sudo apt install -y python3-venv nginx git
   git clone https://github.com/<your-username>/Roam-project-django-devops-.git
   cd Roam-project-django-devops-/roam
   python3 -m venv venv
   source venv/bin/activate
   pip install -r requirements.txt
   ```
2. Create `/etc/roam.env` (for example with `sudo vi /etc/roam.env`):
   ```
   DJANGO_SECRET_KEY=<your-long-random-key>
   DJANGO_DEBUG=0
   DJANGO_ALLOWED_HOSTS=<your-public-ip-or-domain>
   ```
   Then lock it down:
   ```bash
   sudo chown root:ubuntu /etc/roam.env
   sudo chmod 640 /etc/roam.env
   ```
3. Prepare the database and static files:
   ```bash
   set -a; source /etc/roam.env; set +a
   python manage.py migrate
   python manage.py seed
   python manage.py collectstatic --noinput
   python manage.py createsuperuser
   ```
4. Create the systemd service `/etc/systemd/system/roam.service`. Replace `<PROJECT_DIR>` with the full path of the `roam/` folder (run `pwd` inside it):
   ```ini
   [Unit]
   Description=Roam gunicorn
   After=network.target

   [Service]
   User=ubuntu
   WorkingDirectory=<PROJECT_DIR>
   EnvironmentFile=/etc/roam.env
   ExecStart=<PROJECT_DIR>/venv/bin/gunicorn --workers 2 --bind 127.0.0.1:8000 wander.wsgi:application
   Restart=always

   [Install]
   WantedBy=multi-user.target
   ```
   ```bash
   sudo systemctl daemon-reload
   sudo systemctl enable --now roam
   sudo systemctl status roam --no-pager
   ```
5. Create the nginx site `/etc/nginx/sites-available/roam`:
   ```nginx
   server {
       listen 80;
       server_name _;
       location / {
           proxy_pass http://127.0.0.1:8000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
           proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
       }
   }
   ```
   ```bash
   sudo ln -s /etc/nginx/sites-available/roam /etc/nginx/sites-enabled/
   sudo rm /etc/nginx/sites-enabled/default
   sudo nginx -t
   sudo systemctl restart nginx
   ```
6. Open `http://<your-public-ip>`.

