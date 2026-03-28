-- ============================================================
-- BookMyShow - Ticketing Platform Schema
-- MySQL Compatible | Follows 1NF, 2NF, 3NF, BCNF
-- ============================================================

-- -------------------------------------------------------------
-- TABLE: cities
-- Stores city information. Separated to avoid repeating city
-- name strings in every theatre row (3NF compliance).
-- -------------------------------------------------------------
CREATE TABLE cities (
    city_id   INT          AUTO_INCREMENT PRIMARY KEY,
    city_name VARCHAR(100) NOT NULL,
    state     VARCHAR(100) NOT NULL
);

-- -------------------------------------------------------------
-- TABLE: theatres
-- A theatre belongs to one city. Address details are kept here
-- and not duplicated across screens (2NF compliance).
-- -------------------------------------------------------------
CREATE TABLE theatres (
    theatre_id   INT          AUTO_INCREMENT PRIMARY KEY,
    theatre_name VARCHAR(150) NOT NULL,
    address      VARCHAR(255) NOT NULL,
    city_id      INT          NOT NULL,
    CONSTRAINT fk_theatre_city FOREIGN KEY (city_id) REFERENCES cities (city_id)
);

-- -------------------------------------------------------------
-- TABLE: screens
-- A theatre can have multiple screens (Screen 1, Screen 2...).
-- Seating capacity is a property of the screen, not the theatre.
-- -------------------------------------------------------------
CREATE TABLE screens (
    screen_id       INT          AUTO_INCREMENT PRIMARY KEY,
    theatre_id      INT          NOT NULL,
    screen_name     VARCHAR(50)  NOT NULL,   -- e.g., "Screen 1", "Audi A"
    total_seats     INT          NOT NULL,
    screen_type     VARCHAR(50)  NOT NULL,   -- e.g., "2D", "3D", "IMAX", "4DX"
    CONSTRAINT fk_screen_theatre FOREIGN KEY (theatre_id) REFERENCES theatres (theatre_id)
);

-- -------------------------------------------------------------
-- TABLE: movies
-- Stores movie master data. Duration, language, and genre are
-- attributes of the movie itself — not of any specific show.
-- Keeping them here avoids redundancy (3NF compliance).
-- -------------------------------------------------------------
CREATE TABLE movies (
    movie_id     INT          AUTO_INCREMENT PRIMARY KEY,
    title        VARCHAR(200) NOT NULL,
    language     VARCHAR(50)  NOT NULL,   -- e.g., "English", "Hindi"
    genre        VARCHAR(100) NOT NULL,   -- e.g., "Action", "Drama"
    duration_min INT          NOT NULL,   -- runtime in minutes
    rating       VARCHAR(10)  NOT NULL,   -- e.g., "UA", "A", "U"
    release_date DATE         NOT NULL
);

-- -------------------------------------------------------------
-- TABLE: shows
-- A show is one scheduled screening: a specific movie, on a
-- specific screen, at a specific date and start time.
-- show_date + start_time + screen_id uniquely identify a show
-- (BCNF: every determinant is a candidate key).
-- -------------------------------------------------------------
CREATE TABLE shows (
    show_id      INT      AUTO_INCREMENT PRIMARY KEY,
    movie_id     INT      NOT NULL,
    screen_id    INT      NOT NULL,
    show_date    DATE     NOT NULL,
    start_time   TIME     NOT NULL,
    end_time     TIME     NOT NULL,   -- derived but stored for quick queries
    price        DECIMAL(8, 2) NOT NULL,
    CONSTRAINT fk_show_movie  FOREIGN KEY (movie_id)  REFERENCES movies (movie_id),
    CONSTRAINT fk_show_screen FOREIGN KEY (screen_id) REFERENCES screens (screen_id),
    CONSTRAINT uq_show UNIQUE (screen_id, show_date, start_time)
);

-- -------------------------------------------------------------
-- TABLE: seats
-- Each physical seat on a screen. Row + number uniquely
-- identify a seat within a screen (BCNF compliant).
-- seat_type (e.g., Standard, Premium, Recliner) determines
-- pricing tier but that is captured at booking level.
-- -------------------------------------------------------------
CREATE TABLE seats (
    seat_id    INT         AUTO_INCREMENT PRIMARY KEY,
    screen_id  INT         NOT NULL,
    row_label  CHAR(2)     NOT NULL,   -- e.g., "A", "B", "AA"
    seat_no    INT         NOT NULL,
    seat_type  VARCHAR(20) NOT NULL,   -- "Standard", "Premium", "Recliner"
    CONSTRAINT fk_seat_screen FOREIGN KEY (screen_id) REFERENCES screens (screen_id),
    CONSTRAINT uq_seat UNIQUE (screen_id, row_label, seat_no)
);

-- -------------------------------------------------------------
-- TABLE: users
-- Registered users on the platform.
-- -------------------------------------------------------------
CREATE TABLE users (
    user_id    INT          AUTO_INCREMENT PRIMARY KEY,
    full_name  VARCHAR(150) NOT NULL,
    email      VARCHAR(150) NOT NULL UNIQUE,
    phone      VARCHAR(15)  NOT NULL,
    created_at DATETIME     NOT NULL DEFAULT CURRENT_TIMESTAMP
);

-- -------------------------------------------------------------
-- TABLE: bookings
-- One booking = one user reserving one or more seats for a show.
-- Total amount is stored for historical accuracy (price may
-- change; booking price is locked at time of purchase).
-- -------------------------------------------------------------
CREATE TABLE bookings (
    booking_id     INT            AUTO_INCREMENT PRIMARY KEY,
    user_id        INT            NOT NULL,
    show_id        INT            NOT NULL,
    booked_at      DATETIME       NOT NULL DEFAULT CURRENT_TIMESTAMP,
    total_amount   DECIMAL(10, 2) NOT NULL,
    status         VARCHAR(20)    NOT NULL DEFAULT 'CONFIRMED', -- CONFIRMED, CANCELLED
    CONSTRAINT fk_booking_user FOREIGN KEY (user_id) REFERENCES users (user_id),
    CONSTRAINT fk_booking_show FOREIGN KEY (show_id) REFERENCES shows (show_id)
);

-- -------------------------------------------------------------
-- TABLE: booking_seats
-- Junction table: maps individual seats to a booking.
-- A seat for a given show can only appear in one booking
-- (unique constraint enforces no double-booking).
-- Keeps booking and seat in separate entities (2NF compliance).
-- -------------------------------------------------------------
CREATE TABLE booking_seats (
    booking_seat_id INT            AUTO_INCREMENT PRIMARY KEY,
    booking_id      INT            NOT NULL,
    seat_id         INT            NOT NULL,
    show_id         INT            NOT NULL,
    seat_price      DECIMAL(8, 2)  NOT NULL,   -- price at time of booking
    CONSTRAINT fk_bs_booking FOREIGN KEY (booking_id) REFERENCES bookings (booking_id),
    CONSTRAINT fk_bs_seat    FOREIGN KEY (seat_id)    REFERENCES seats (seat_id),
    CONSTRAINT fk_bs_show    FOREIGN KEY (show_id)    REFERENCES shows (show_id),
    CONSTRAINT uq_seat_per_show UNIQUE (seat_id, show_id)  -- no double-booking
);


-- ============================================================
-- SAMPLE DATA
-- ============================================================

INSERT INTO cities (city_name, state) VALUES
    ('Mumbai',    'Maharashtra'),
    ('Bangalore', 'Karnataka'),
    ('Delhi',     'Delhi');

INSERT INTO theatres (theatre_name, address, city_id) VALUES
    ('PVR Juhu',          '2nd Floor, Juhu Tara Road, Juhu, Mumbai',            1),
    ('INOX Nariman Point', 'Marine Lines, Nariman Point, Mumbai',                1),
    ('PVR Forum Mall',    'Hosur Road, Koramangala, Bangalore',                  2),
    ('Cinepolis Select',  'Select Citywalk, Saket, Delhi',                       3);

INSERT INTO screens (theatre_id, screen_name, total_seats, screen_type) VALUES
    (1, 'Screen 1', 200, 'IMAX'),
    (1, 'Screen 2', 150, '3D'),
    (1, 'Screen 3', 120, '2D'),
    (2, 'Screen 1', 180, '3D'),
    (2, 'Screen 2', 130, '2D'),
    (3, 'Screen 1', 220, '4DX'),
    (3, 'Screen 2', 160, '3D');

INSERT INTO movies (title, language, genre, duration_min, rating, release_date) VALUES
    ('Kalki 2898-AD',    'Telugu', 'Sci-Fi/Action',  181, 'UA', '2024-06-27'),
    ('Stree 2',          'Hindi',  'Horror/Comedy',  134, 'UA', '2024-08-15'),
    ('The Wild Robot',   'English','Animation',      102, 'U',  '2024-10-11'),
    ('Pushpa 2',         'Telugu', 'Action/Drama',   196, 'UA', '2024-12-05'),
    ('Dune: Part Two',   'English','Sci-Fi',         166, 'UA', '2024-03-01');

-- Shows for PVR Juhu (theatre_id=1) over next 7 days
INSERT INTO shows (movie_id, screen_id, show_date, start_time, end_time, price) VALUES
    -- Screen 1 (IMAX)
    (1, 1, '2026-03-28', '10:00:00', '13:01:00', 450.00),
    (1, 1, '2026-03-28', '14:00:00', '17:01:00', 450.00),
    (1, 1, '2026-03-28', '18:30:00', '21:31:00', 500.00),
    (2, 1, '2026-03-29', '11:00:00', '13:14:00', 400.00),
    (2, 1, '2026-03-29', '16:00:00', '18:14:00', 400.00),
    (2, 1, '2026-03-29', '20:00:00', '22:14:00', 450.00),
    -- Screen 2 (3D)
    (3, 2, '2026-03-28', '10:30:00', '12:12:00', 300.00),
    (3, 2, '2026-03-28', '14:30:00', '16:12:00', 300.00),
    (4, 2, '2026-03-28', '18:00:00', '21:16:00', 350.00),
    (5, 2, '2026-03-29', '10:00:00', '12:46:00', 320.00),
    (5, 2, '2026-03-29', '15:00:00', '17:46:00', 320.00),
    (4, 2, '2026-03-30', '19:00:00', '22:16:00', 380.00),
    -- Screen 3 (2D)
    (2, 3, '2026-03-28', '09:00:00', '11:14:00', 200.00),
    (3, 3, '2026-03-28', '13:00:00', '14:42:00', 200.00),
    (5, 3, '2026-03-28', '17:00:00', '19:46:00', 220.00);

-- Sample seats for Screen 1
INSERT INTO seats (screen_id, row_label, seat_no, seat_type) VALUES
    (1, 'A', 1, 'Standard'), (1, 'A', 2, 'Standard'), (1, 'A', 3, 'Standard'),
    (1, 'B', 1, 'Standard'), (1, 'B', 2, 'Standard'), (1, 'B', 3, 'Standard'),
    (1, 'P', 1, 'Premium'),  (1, 'P', 2, 'Premium'),  (1, 'P', 3, 'Premium'),
    (1, 'R', 1, 'Recliner'), (1, 'R', 2, 'Recliner');

-- Sample users
INSERT INTO users (full_name, email, phone) VALUES
    ('Rounak Sharma',  'rounak@example.com',  '9876543210'),
    ('Ananya Gupta',   'ananya@example.com',   '9123456789'),
    ('Vikram Mehta',   'vikram@example.com',   '9988776655');

-- Sample bookings
INSERT INTO bookings (user_id, show_id, total_amount, status) VALUES
    (1, 1, 900.00,  'CONFIRMED'),   -- Rounak books 2 seats for show 1
    (2, 3, 500.00,  'CONFIRMED'),   -- Ananya books 1 seat for show 3
    (3, 7, 600.00,  'CONFIRMED');   -- Vikram books 2 seats for show 7

INSERT INTO booking_seats (booking_id, seat_id, show_id, seat_price) VALUES
    (1, 1, 1, 450.00), (1, 2, 1, 450.00),
    (2, 10, 3, 500.00),
    (3, 4, 7, 300.00), (3, 5, 7, 300.00);


-- ============================================================
-- P2 QUERY
-- List all shows on a given date at a given theatre,
-- along with show timings.
-- Replace '2026-03-28' and theatre_id=1 with desired values.
-- ============================================================

SELECT
    t.theatre_name,
    t.address,
    m.title                         AS movie_title,
    m.language,
    m.genre,
    m.duration_min,
    m.rating,
    sc.screen_name,
    sc.screen_type,
    s.show_date,
    s.start_time,
    s.end_time,
    s.price                         AS ticket_price
FROM shows s
JOIN screens  sc ON s.screen_id  = sc.screen_id
JOIN theatres t  ON sc.theatre_id = t.theatre_id
JOIN movies   m  ON s.movie_id   = m.movie_id
WHERE s.show_date  = '2026-03-28'
  AND t.theatre_id = 1
ORDER BY sc.screen_name, s.start_time;
