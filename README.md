# FastAPI x JSONB queries - A quick example

## Pre-requisites

- [UV](https://docs.astral.sh/uv/) 0.8+
- [Just](https://github.com/casey/just) 1.41+

## Run the app

```bash
just serve
```

## How to query a fastapi application using json functions ( Sqlite example )

Here is [an interesting discussion](https://claude.ai/public/artifacts/a43a1175-3bb5-4fbf-8fc6-c751b5ed163d) about it

## SQlite JSONB format

You will find informations about the SQLite JSONB format [here](https://sqlite.org/jsonb.html)
The diverse JSON functions to query json paths are well documented [here](https://sqlite.org/json1.html#jptr)

In SQlite, we have to create the column as a BLOB, which will be read as JSONB when queried.
In PostgreSQL, we can use the JSONB data type directly via the sqlalchemy.dialects.postgresql.JSONB.

## Creating Fake data

We used the well-known [Faker library](https://github.com/joke2k/faker) to generate fake data for our application.

## Author

- [CAprogs](https://github.com/CAprogs)
