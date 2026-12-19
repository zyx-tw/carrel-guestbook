# carrel-guestbook

A one-page guestbook that keeps its messages in PostgreSQL. It is the app of the `guestbook` stack in
[Carrel](https://github.com/zyx-tw/carrel): one web machine, one database machine and one HTTPS name.

## Run

The app needs Python 3 and `psycopg` 3 (`apt install python3-psycopg` on Debian 13).

```sh
DATABASE_URL=postgresql://... PORT=8080 python3 app.py
```

Without `DATABASE_URL`, it reads the first `~/database-*.env` file, which Carrel's
`database_access_update` writes on the machine.

## Deploy on Carrel

Ask your agent: "Install the guestbook stack on Carrel." The agent follows the `guestbook` skill.

## License

MIT
