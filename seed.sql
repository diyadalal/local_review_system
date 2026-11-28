-- Starter entries so the app is not empty the first time it runs.
-- Logic.setup() runs this file once, right after it creates a brand new reviewDatabase.db.

INSERT INTO Restaurants (name, review, rating, image_filename, address, cuisine) VALUES
('Saffron Table', 'Yummy dishes and great service!', 9, NULL, '14 Garden Lane', 'Indian'),
('Noodle House', 'Perfectly chewy noodles. Small place, so expect a short wait at dinner.', 8, 'seed/noodles.jpg', '220 Pier Street', 'Japanese');

INSERT INTO Movies (name, review, rating, image_filename, filmlength, genre) VALUES
('Spirited Away', 'Beautiful animation and an impactful story.', 10, 'seed/spirited_away.jpg', '2h 5min', 'Animation'),
('Home Alone', 'A classic holiday film with great performances and memorable moments. Perfect for family viewing.', 8, NULL, '1h 42min', 'Comedy');

INSERT INTO Shows (name, review, rating, image_filename, numberOfEpisodes, genre) VALUES
('Breaking Bad', 'A slow-burn masterpiece with an incredible lead performance. Each season gets tighter than the last.', 10, NULL, 62, 'Drama'),
('Avatar: The Last Airbender', 'Great characters, a fun watch for kids and adults alike.', 9, 'seed/atla.jpg', 61, 'Animation');