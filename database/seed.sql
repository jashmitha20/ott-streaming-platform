USE ott_streaming_db;

SET FOREIGN_KEY_CHECKS = 0;
TRUNCATE TABLE user_payments;
TRUNCATE TABLE payment;
TRUNCATE TABLE active_subscriptions;
TRUNCATE TABLE User_Subscription;
TRUNCATE TABLE Watch_History;
TRUNCATE TABLE Episode;
TRUNCATE TABLE Content_Genre;
TRUNCATE TABLE Content;
TRUNCATE TABLE Genre;
TRUNCATE TABLE Subscription_Plan;
SET FOREIGN_KEY_CHECKS = 1;

INSERT INTO Genre (id, name) VALUES
(1, 'Action'),
(2, 'Drama'),
(3, 'Sci-Fi'),
(4, 'Comedy'),
(5, 'Thriller');

INSERT INTO Content (id, title, description, content_type, release_year, thumbnail_url, video_url) VALUES
(1, 'Galaxy Protocol', 'A sci-fi thriller where an elite crew uncovers a planetary conspiracy.', 'movie', 2024, 'https://images.unsplash.com/photo-1489599849927-2ee91cede3ba', 'https://www.w3schools.com/html/mov_bbb.mp4'),
(2, 'Campus Legends', 'College students investigate myths hidden in old campus archives.', 'series', 2023, 'https://images.unsplash.com/photo-1517602302552-471fe67acf66', 'https://www.w3schools.com/html/movie.mp4'),
(3, 'Midnight Pursuit', 'An action-packed cat-and-mouse chase across neon-lit streets.', 'movie', 2022, 'https://images.unsplash.com/photo-1536440136628-849c177e76a1', 'https://www.w3schools.com/html/mov_bbb.mp4'),
(4, 'Laugh Department', 'A workplace comedy set inside a chaotic support center.', 'series', 2021, 'https://images.unsplash.com/photo-1478720568477-152d9b164e26', 'https://www.w3schools.com/html/movie.mp4');

INSERT INTO Content_Genre (content_id, genre_id) VALUES
(1, 3),
(1, 5),
(2, 2),
(2, 5),
(3, 1),
(3, 5),
(4, 4);

INSERT INTO Episode (content_id, season_number, episode_number, title, duration_minutes, video_url) VALUES
(2, 1, 1, 'The Lost Manuscript', 42, 'https://www.w3schools.com/html/movie.mp4'),
(2, 1, 2, 'Code in the Basement', 45, 'https://www.w3schools.com/html/movie.mp4'),
(4, 1, 1, 'First Day, Worst Day', 24, 'https://www.w3schools.com/html/mov_bbb.mp4'),
(4, 1, 2, 'Escalation Ticket', 26, 'https://www.w3schools.com/html/mov_bbb.mp4');

INSERT INTO Subscription_Plan (id, name, monthly_price, max_screens) VALUES
(1, 'Basic', 199.00, 1),
(2, 'Standard', 399.00, 2),
(3, 'Premium', 699.00, 4);
