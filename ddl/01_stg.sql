-- =============================================================
-- Слой STG
-- =============================================================

CREATE SCHEMA IF NOT EXISTS stg;

DROP TABLE IF EXISTS stg.posts;

CREATE TABLE stg.posts (
    user_id        integer,                 -- бизнес-ключ пользователя (userId)
    id             integer,                 -- бизнес-ключ поста (id)
    title          text,
    body           text,

    record_source  varchar(100) NOT NULL,   -- система-источник
    load_dts       timestamptz  NOT NULL,   -- момент загрузки в STG

    hk_post        char(32)     NOT NULL,   -- hash(id)
    hk_user        char(32)     NOT NULL,   -- hash(userId)
    hk_link        char(32)     NOT NULL,   -- hash(id || userId)
    hash_diff      char(32)     NOT NULL    -- hash(title || body) для сателлита
);

COMMENT ON TABLE  stg.posts          IS 'Staging-таблица для данных REST /posts с предрассчитанными хешами DV2.0';
COMMENT ON COLUMN stg.posts.hk_post  IS 'Хеш-ключ хаба поста = MD5(UPPER(TRIM(id)))';
COMMENT ON COLUMN stg.posts.hk_user  IS 'Хеш-ключ хаба пользователя = MD5(UPPER(TRIM(userId)))';
COMMENT ON COLUMN stg.posts.hk_link  IS 'Хеш-ключ линка = MD5(post_bk || ^^ || user_bk)';
COMMENT ON COLUMN stg.posts.hash_diff IS 'Хеш изменяемых атрибутов сателлита = MD5(title || ^^ || body)';
