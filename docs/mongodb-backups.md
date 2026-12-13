# MongoDB backups

Run the backup from the Docker Compose host. Use a private directory on an encrypted filesystem outside the repository.

```sh
bash scripts/backup-mongodb.sh /var/lib/openlearnx-backups
```

To run it nightly, add a cron entry for the Compose operator. Set both paths to the directories on the deployment host.

```cron
30 2 * * * /usr/bin/env bash /opt/OpenLearnX/scripts/backup-mongodb.sh /var/lib/openlearnx-backups
```

The script publishes a compressed archive after a successful dump. Configure retention and storage monitoring on the backup host, and keep a protected copy outside the deployment. Validate restores against an isolated database before relying on the archive. A dump of a standalone MongoDB instance can span concurrent writes. For a point-in-time backup, use an appropriate MongoDB deployment backup strategy.

See the [MongoDB backup and restore guide](https://www.mongodb.com/docs/manual/tutorial/backup-and-restore-tools/).
