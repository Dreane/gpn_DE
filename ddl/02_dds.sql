-- =============================================================
-- Слой DDS
-- =============================================================

CREATE SCHEMA IF NOT EXISTS dds;

-- ----------------------------------------------------------------
-- HUB: пост
-- ----------------------------------------------------------------
CREATE TABLE IF NOT EXISTS dds.hub_post (
    post_hk        char(32)     NOT NULL,   -- суррогатный хеш-ключ
    post_bk        integer      NOT NULL,   -- бизнес-ключ (id)
    load_dts       timestamptz  NOT NULL,   -- дата первой загрузки ключа
    record_source  varchar(100) NOT NULL,
    CONSTRAINT pk_hub_post PRIMARY KEY (post_hk),
    CONSTRAINT uq_hub_post_bk UNIQUE (post_bk)
);

-- ----------------------------------------------------------------
-- HUB: пользователь
-- ----------------------------------------------------------------
CREATE TABLE IF NOT EXISTS dds.hub_user (
    user_hk        char(32)     NOT NULL,
    user_bk        integer      NOT NULL,   -- бизнес-ключ (userId)
    load_dts       timestamptz  NOT NULL,
    record_source  varchar(100) NOT NULL,
    CONSTRAINT pk_hub_user PRIMARY KEY (user_hk),
    CONSTRAINT uq_hub_user_bk UNIQUE (user_bk)
);

-- ----------------------------------------------------------------
-- LINK: пост-пользователь
-- ----------------------------------------------------------------
CREATE TABLE IF NOT EXISTS dds.link_post_user (
    link_hk        char(32)     NOT NULL,
    post_hk        char(32)     NOT NULL,
    user_hk        char(32)     NOT NULL,
    load_dts       timestamptz  NOT NULL,
    record_source  varchar(100) NOT NULL,
    CONSTRAINT pk_link_post_user PRIMARY KEY (link_hk),
    CONSTRAINT fk_link_post FOREIGN KEY (post_hk) REFERENCES dds.hub_post (post_hk),
    CONSTRAINT fk_link_user FOREIGN KEY (user_hk) REFERENCES dds.hub_user (user_hk)
);

-- ----------------------------------------------------------------
-- SATELLITE: атрибуты поста
-- ----------------------------------------------------------------
CREATE TABLE IF NOT EXISTS dds.sat_post_details (
    post_hk        char(32)     NOT NULL,
    load_dts       timestamptz  NOT NULL,
    hash_diff      char(32)     NOT NULL,   -- хеш атрибутов для обнаружения изменений
    title          text,
    body           text,
    record_source  varchar(100) NOT NULL,
    CONSTRAINT pk_sat_post_details PRIMARY KEY (post_hk, load_dts),
    CONSTRAINT fk_sat_post FOREIGN KEY (post_hk) REFERENCES dds.hub_post (post_hk)
);

CREATE INDEX IF NOT EXISTS ix_link_post_user_post ON dds.link_post_user (post_hk);
CREATE INDEX IF NOT EXISTS ix_link_post_user_user ON dds.link_post_user (user_hk);

COMMENT ON TABLE dds.hub_post         IS 'DV2.0 Hub: бизнес-ключ поста (id)';
COMMENT ON TABLE dds.hub_user         IS 'DV2.0 Hub: бизнес-ключ пользователя (userId)';
COMMENT ON TABLE dds.link_post_user   IS 'DV2.0 Link: связь пост-автор';
COMMENT ON TABLE dds.sat_post_details IS 'DV2.0 Satellite: атрибуты поста (title, body) с историей изменений';
