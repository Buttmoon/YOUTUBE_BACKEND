# Video task backend

Django and Celery backend for video task records and worker state.

The backend package defines Celery configuration. The video models track jobs and machine state. Review the task modules before starting workers. Use a disposable broker and database and remove embedded configuration first.
