"""
Management command: wait_for_db
Blocks until the database is available. Used in Docker entrypoint.
"""

import time

from django.core.management.base import BaseCommand
from django.db import connections
from django.db.utils import OperationalError


class Command(BaseCommand):
    help = "Wait for the database to become available."

    def add_arguments(self, parser):
        parser.add_argument(
            "--max-retries",
            type=int,
            default=30,
            help="Maximum number of retries (default: 30)",
        )
        parser.add_argument(
            "--interval",
            type=float,
            default=2.0,
            help="Seconds between retries (default: 2)",
        )

    def handle(self, *args, **options):
        max_retries = options["max_retries"]
        interval = options["interval"]
        self.stdout.write("Waiting for database...")

        for attempt in range(1, max_retries + 1):
            try:
                connection = connections["default"]
                connection.ensure_connection()
                self.stdout.write(self.style.SUCCESS("Database available!"))
                return
            except OperationalError:
                self.stdout.write(
                    f"  Attempt {attempt}/{max_retries} -- "
                    f"database unavailable, retrying in {interval}s..."
                )
                time.sleep(interval)

        self.stderr.write(
            self.style.ERROR(
                f"Database not available after {max_retries} attempts."
            )
        )
        raise SystemExit(1)
