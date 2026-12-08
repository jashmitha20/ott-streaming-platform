USE ott_streaming_db;
SHOW TABLES;

SELECT COUNT(*) AS users_count FROM `user`;
SELECT COUNT(*) AS content_count FROM Content;
SELECT COUNT(*) AS genres_count FROM Genre;
SELECT COUNT(*) AS watch_history_count FROM Watch_History;
