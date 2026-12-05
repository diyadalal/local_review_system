-- Starter entries so the app is not empty the first time it runs.
-- Logic.setup() runs this file once, right after it creates a brand new reviewDatabase.db.

INSERT INTO Restaurants (name, review, rating, image_filename, address, cuisine) VALUES
('Noodle House', 'Perfectly chewy noodles. Small place, so expect a short wait at dinner.', 8, 'seed/noodles.jpg', '220 Pier Street', 'Japanese'),
('Saffron Table', 'Yummy dishes and great service!', 9, 'seed/indian.jpeg', '14 Garden Lane', 'Indian'),
('Pasta Palace', 'The pasta was cooked to perfection and the sauce was rich and flavorful.', 7, NULL, '88 Main Street', 'Italian'),
('Burger Barn', 'Juicy burgers with a variety of toppings. The fries were crispy and delicious.', 8, NULL, '55 Elm Street', 'American');

INSERT INTO Movies (name, review, rating, image_filename, filmlength, genre) VALUES
('Spirited Away', 'Beautiful animation and an impactful story.', 10, 'seed/spirited_away.jpg', 125, 'Animation'),
('Home Alone', 'A classic holiday film with great performances and memorable moments. Perfect for family viewing.', 8, NULL, 102, 'Comedy'),
('The Dark Knight', 'A superhero film with a phenomenal performance by Heath Ledger as the Joker.', 9, 'seed/knight.jpg', 152, 'Action');

INSERT INTO Shows (name, review, rating, image_filename, numberOfEpisodes, genre) VALUES
('Avatar: The Last Airbender', 'Great characters, a fun watch for kids and adults alike.', 9, 'seed/atla.jpg', 61, 'Animation'),
('Desperate Housewives', 'A mix of drama and comedy. The characters are memorable and the plot twists keep you hooked.', 7, 'seed/housewives.jpg', 180, 'Drama'),
('The Office', 'A hilarious mockumentary-style sitcom that captures the quirks of office life. The characters are lovable and the humor is timeless.', 9, 'seed/office.jpg', 201, 'Comedy'),
('Stranger Things', 'A thrilling blend of supernatural elements and 80s nostalgia.', 9, 'seed/stranger.jpg', 34, 'Science Fiction'),
('The Mandalorian', 'A visually stunning Star Wars series with a compelling story and memorable characters.', 8, NULL, 16, 'Science Fiction');