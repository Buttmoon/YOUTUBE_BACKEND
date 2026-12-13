# Video task backend

## Deployment change on this branch

Rotate previously committed credentials before use. The names in deployment.env.example are intentionally empty. Set the required values in the deployment secret store and inject them into the process environment. Never commit a populated file. Compose interpolates PRIVATE_KEY from its caller. Check the rendered configuration privately with docker compose config --quiet before starting services.

Django and Celery backend for video task records and worker state.

The backend package defines Celery configuration. The video models track jobs and machine state. Review the task modules before starting workers. Use a disposable broker and database and remove embedded configuration first.
