[![Django CI](https://github.com/stevetasticsteve/CLA_Hub/actions/workflows/django.yml/badge.svg)](https://github.com/stevetasticsteve/CLA_Hub/actions)

# CLA Hub

A [webapp](https://en.wikipedia.org/wiki/Web_application) for bush teams to collaboratively build and maintain a culture file while learning tribal language and culture. Designed to run on a Raspberry Pi 3 on an internal team network and be accessed through a desktop web browser.

Check out http://stevetasticsteve.pythonanywhere.com to see a showcase version (demo login: `admin` / `clahub`).

![Screenshot](https://raw.githubusercontent.com/stevetasticsteve/CLA_Hub/master/CLAHub/assets/example_data/CLAHub_screenshot.png)

## Quick Start

Create a local `data` directory (and `logs` subdirectory) to store your SQLite database and application logs. If you have an existing database, place it at `./data/CLAHub_database.db` before starting the container:

```bash
mkdir -p ./data/logs
```

### Podman (Rootless)

```bash
podman run -d -p 127.0.0.1:8000:8000 --restart unless-stopped \
  --userns=keep-id \
  -v ./data:/app/data \
  --env-file .env \
  --name clahub docker.io/stevetasticsteve/clahub:latest
```

### Docker

```bash
docker run -d -p 127.0.0.1:8000:8000 --restart unless-stopped \
  -v ./data:/app/data \
  --env-file .env \
  --name clahub stevetasticsteve/clahub:latest
```

*(Note: For local testing over HTTP without HTTPS, you can omit `--env-file .env` and pass `-e DJANGO_DEBUG=true -e DJANGO_HTTPS=false` instead.)*

### Production `.env` Variables

Create a `.env` file in your working directory to run securely in production:

```dotenv
DJANGO_DEBUG=false
DJANGO_HTTPS=true
DJANGO_SECRET_KEY=replace-with-a-long-random-secret
DJANGO_ALLOWED_HOSTS=example.com,127.0.0.1
DJANGO_CSRF_TRUSTED_ORIGINS=https://example.com
```

## Running the Tests

```bash
uv run python manage.py test
```

## Built With

* [Django](https://www.djangoproject.com/) - The web framework used

## License

This project is licensed under [GPL 3.0](https://github.com/stevetasticsteve/CLA_Hub/blob/master/LICENSE.md).