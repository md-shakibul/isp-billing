from app import create_app, db

app = create_app()

if __name__ == '__main__':

    app.run(debug=True)
```

---

## Step 10 — `Procfile` (for Render)
```
web: gunicorn run:app