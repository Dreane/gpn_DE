# Тестовое задание на инженера данных

## Структура

```
ddl/
  01_stg.sql
  02_dds.sql
elt/
  config.py
  db.py
  init_db.py
  elt1_load_stg.py
  elt2_load_dds.py
requirements.txt
docker-compose.yml
```

## Структура БД

Схема `stg`:

```
stg.posts
  id, user_id, title, body
  record_source, load_dts
  hk_post, hk_user, hk_link, hash_diff
```

Схема `dds`:

```
dds.hub_post          PK post_hk,  UQ post_bk
dds.hub_user          PK user_hk,  UQ user_bk
dds.link_post_user    PK link_hk,  FK post_hk, user_hk
dds.sat_post_details  PK (post_hk, load_dts), FK post_hk
                      title, body, hash_diff, record_source
```

Связи: `link_post_user` → `hub_post`, `hub_user`; `sat_post_details` → `hub_post`.

## Запуск

```powershell
docker compose up -d
python -m pip install -r requirements.txt

cd elt
python init_db.py
python elt1_load_stg.py
python elt2_load_dds.py
```
