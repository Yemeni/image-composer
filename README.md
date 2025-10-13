# image-composer

## Running the development server

1. Copy `.env.example` to `.env` and update the superuser credentials.
2. Run `./runserver_with_superuser.sh` to provision the Wagtail superuser from the
   `.env` file and start the Django development server.

You can also provision the user directly with the management command. It will load
the same environment file automatically (searching up from the current directory)
or you can point to a specific file:

```bash
python manage.py create_wagtail_user
python manage.py create_wagtail_user --env-file ../.env
```
