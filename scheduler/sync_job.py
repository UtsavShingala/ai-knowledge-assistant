"""
Background sync job.

Responsibilities:
- Periodically re-scan configured data sources (local folders, URLs,
  SharePoint/Confluence/etc.) and re-ingest any new or changed documents.
- Keep the ChromaDB vector store in sync with the source of truth.
- Intended to run as a long-lived process or as a cron/Task Scheduler entry.

Public API (to be implemented):
    def run_once() -> None: ...
    def start_scheduler() -> None: ...   # uses the `schedule` library
"""

# import schedule
# import time
#
# TODO: load source list and sync interval from .env / config.
# TODO: implement run_once() to diff sources against the index and update.
# TODO: implement start_scheduler() to register the job and loop forever.
#
# if __name__ == "__main__":
#     start_scheduler()
