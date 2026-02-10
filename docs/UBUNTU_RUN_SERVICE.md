# Run Formy as a systemd service on Ubuntu

The error:

```
python: can't open file '/home/nick/applications/Formy/app.main:app'
```

indicates systemd is trying to execute `app.main:app` as a Python file. That syntax is a Uvicorn app import string, so `ExecStart` needs to call Uvicorn (or `python -m uvicorn`) instead of `python` directly.

## Recommended service file

Update `/etc/systemd/system/formy.service` to use Uvicorn and point to your FastAPI app:

```
[Unit]
Description=Formy FastAPI Application
After=network.target

[Service]
Type=simple
User=app_runner
Group=nick
WorkingDirectory=/home/nick/applications/Formy
EnvironmentFile=/home/nick/applications/Formy/.env
Environment="PATH=/home/nick/environments/formy/bin:/usr/bin:/bin"
ExecStart=/home/nick/environments/formy/bin/uvicorn src.app.main:app --host 0.0.0.0 --port 8004
Restart=on-failure
RestartSec=5

[Install]
WantedBy=multi-user.target
```

Notes:
- Use `src.app.main:app` because your app is in `src/app/main.py`.
- `Environment` includes standard system paths so subprocesses can be found.
- `Restart` is optional but recommended for production uptime.

## Apply changes

```
sudo systemctl daemon-reload
sudo systemctl enable formy.service
sudo systemctl restart formy.service
sudo systemctl status formy.service
```

## If it still fails

Check logs for the real startup error:

```
journalctl -u formy.service -n 200 --no-pager
```

Common follow-ups:
- Missing `.env` variables will cause the app to exit early.
- Ensure the virtualenv has dependencies installed: `pip install -r requirements.txt`.
- Confirm the user `app_runner` can read `/home/nick/applications/Formy` and the `.env` file.
