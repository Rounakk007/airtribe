# BookMyShow — Database Design

## Scenario

BookMyShow is a ticketing platform. For a given theatre, users can view shows across the next 7 dates. Selecting a date shows all movies running in that theatre along with their timings.

---

## Entities & Attributes

### 1. `cities`
| Column | Type | Notes |
|--------|------|-------|
| `city_id` | INT (PK) | Auto-increment |
| `city_name` | VARCHAR(100) | e.g., Mumbai |
| `state` | VARCHAR(100) | e.g., Maharashtra |

### 2. `theatres`
| Column | Type | Notes |
|--------|------|-------|
| `theatre_id` | INT (PK) | Auto-increment |
| `theatre_name` | VARCHAR(150) | e.g., PVR Juhu |
| `address` | VARCHAR(255) | Street address |
| `city_id` | INT (FK → cities) | |

### 3. `screens`
| Column | Type | Notes |
|--------|------|-------|
| `screen_id` | INT (PK) | Auto-increment |
| `theatre_id` | INT (FK → theatres) | |
| `screen_name` | VARCHAR(50) | e.g., Screen 1, Audi A |
| `total_seats` | INT | Seating capacity |
| `screen_type` | VARCHAR(50) | 2D / 3D / IMAX / 4DX |

### 4. `movies`
| Column | Type | Notes |
|--------|------|-------|
| `movie_id` | INT (PK) | Auto-increment |
| `title` | VARCHAR(200) | Movie name |
| `language` | VARCHAR(50) | Hindi, English, Telugu… |
| `genre` | VARCHAR(100) | Action, Drama… |
| `duration_min` | INT | Runtime in minutes |
| `rating` | VARCHAR(10) | U, UA, A |
| `release_date` | DATE | |

### 5. `shows`
| Column | Type | Notes |
|--------|------|-------|
| `show_id` | INT (PK) | Auto-increment |
| `movie_id` | INT (FK → movies) | |
| `screen_id` | INT (FK → screens) | |
| `show_date` | DATE | |
| `start_time` | TIME | |
| `end_time` | TIME | Stored for fast display queries |
| `price` | DECIMAL(8,2) | Base ticket price |

Unique constraint on `(screen_id, show_date, start_time)` — a screen cannot host two shows at the same time.

### 6. `seats`
| Column | Type | Notes |
|--------|------|-------|
| `seat_id` | INT (PK) | Auto-increment |
| `screen_id` | INT (FK → screens) | |
| `row_label` | CHAR(2) | A, B, … AA |
| `seat_no` | INT | 1, 2, 3… |
| `seat_type` | VARCHAR(20) | Standard / Premium / Recliner |

### 7. `users`
| Column | Type | Notes |
|--------|------|-------|
| `user_id` | INT (PK) | Auto-increment |
| `full_name` | VARCHAR(150) | |
| `email` | VARCHAR(150) | Unique |
| `phone` | VARCHAR(15) | |
| `created_at` | DATETIME | Default: now |

### 8. `bookings`
| Column | Type | Notes |
|--------|------|-------|
| `booking_id` | INT (PK) | Auto-increment |
| `user_id` | INT (FK → users) | |
| `show_id` | INT (FK → shows) | |
| `booked_at` | DATETIME | Default: now |
| `total_amount` | DECIMAL(10,2) | Locked at booking time |
| `status` | VARCHAR(20) | CONFIRMED / CANCELLED |

### 9. `booking_seats`
| Column | Type | Notes |
|--------|------|-------|
| `booking_seat_id` | INT (PK) | Auto-increment |
| `booking_id` | INT (FK → bookings) | |
| `seat_id` | INT (FK → seats) | |
| `show_id` | INT (FK → shows) | Redundant FK for fast lookups + uniqueness check |
| `seat_price` | DECIMAL(8,2) | Price locked at booking time |

Unique constraint on `(seat_id, show_id)` — prevents double-booking the same seat for a show.

---

## Normalization Justification

### 1NF — Atomic values, no repeating groups
Every column holds a single, indivisible value. Show timings are not stored as a comma-separated list inside a theatre row — each show is its own row in the `shows` table.

### 2NF — No partial dependencies (no composite PKs with partial deps)
All tables use a single-column surrogate PK (`_id`). Therefore partial dependency is not applicable, and 2NF is trivially satisfied. For `booking_seats`, `seat_price` depends on the full composite candidate key `(seat_id, show_id)`, not just one part of it.

### 3NF — No transitive dependencies
- `city_name` and `state` are in `cities`, not inside `theatres`, so there is no transitive dependency (`theatre_id → city_id → city_name`).
- `duration_min`, `language`, `genre` are in `movies` rather than repeated in every `shows` row.
- `screen_type` and `total_seats` are properties of the screen, not of the show.

### BCNF — Every determinant is a candidate key
- In `shows`, the unique constraint `(screen_id, show_date, start_time)` is a candidate key and it is the only determinant of other attributes.
- In `seats`, `(screen_id, row_label, seat_no)` is the candidate key and determines `seat_type`.
- No non-trivial functional dependency exists where the determinant is not a superkey in any table.

---

## Sample Data

### cities
| city_id | city_name | state |
|---------|-----------|-------|
| 1 | Mumbai | Maharashtra |
| 2 | Bangalore | Karnataka |
| 3 | Delhi | Delhi |

### theatres
| theatre_id | theatre_name | city_id |
|------------|--------------|---------|
| 1 | PVR Juhu | 1 |
| 2 | INOX Nariman Point | 1 |
| 3 | PVR Forum Mall | 2 |
| 4 | Cinepolis Select | 3 |

### screens
| screen_id | theatre_id | screen_name | total_seats | screen_type |
|-----------|------------|-------------|-------------|-------------|
| 1 | 1 | Screen 1 | 200 | IMAX |
| 2 | 1 | Screen 2 | 150 | 3D |
| 3 | 1 | Screen 3 | 120 | 2D |
| 4 | 2 | Screen 1 | 180 | 3D |

### movies
| movie_id | title | language | genre | duration_min | rating |
|----------|-------|----------|-------|--------------|--------|
| 1 | Kalki 2898-AD | Telugu | Sci-Fi/Action | 181 | UA |
| 2 | Stree 2 | Hindi | Horror/Comedy | 134 | UA |
| 3 | The Wild Robot | English | Animation | 102 | U |
| 4 | Pushpa 2 | Telugu | Action/Drama | 196 | UA |
| 5 | Dune: Part Two | English | Sci-Fi | 166 | UA |

### shows (sample rows for PVR Juhu on 2026-03-28)
| show_id | movie_id | screen_id | show_date | start_time | end_time | price |
|---------|----------|-----------|-----------|------------|----------|-------|
| 1 | 1 | 1 | 2026-03-28 | 10:00 | 13:01 | 450.00 |
| 2 | 1 | 1 | 2026-03-28 | 14:00 | 17:01 | 450.00 |
| 3 | 1 | 1 | 2026-03-28 | 18:30 | 21:31 | 500.00 |
| 7 | 3 | 2 | 2026-03-28 | 10:30 | 12:12 | 300.00 |
| 8 | 3 | 2 | 2026-03-28 | 14:30 | 16:12 | 300.00 |
| 9 | 4 | 2 | 2026-03-28 | 18:00 | 21:16 | 350.00 |
| 13 | 2 | 3 | 2026-03-28 | 09:00 | 11:14 | 200.00 |
| 14 | 3 | 3 | 2026-03-28 | 13:00 | 14:42 | 200.00 |
| 15 | 5 | 3 | 2026-03-28 | 17:00 | 19:46 | 220.00 |

---

## P2 — Query: All shows on a given date at a given theatre

```sql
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
```

### Expected output (for PVR Juhu on 2026-03-28)

| movie_title | screen_name | screen_type | start_time | end_time | ticket_price |
|-------------|-------------|-------------|------------|----------|--------------|
| Kalki 2898-AD | Screen 1 | IMAX | 10:00:00 | 13:01:00 | 450.00 |
| Kalki 2898-AD | Screen 1 | IMAX | 14:00:00 | 17:01:00 | 450.00 |
| Kalki 2898-AD | Screen 1 | IMAX | 18:30:00 | 21:31:00 | 500.00 |
| The Wild Robot | Screen 2 | 3D | 10:30:00 | 12:12:00 | 300.00 |
| The Wild Robot | Screen 2 | 3D | 14:30:00 | 16:12:00 | 300.00 |
| Pushpa 2 | Screen 2 | 3D | 18:00:00 | 21:16:00 | 350.00 |
| Stree 2 | Screen 3 | 2D | 09:00:00 | 11:14:00 | 200.00 |
| The Wild Robot | Screen 3 | 2D | 13:00:00 | 14:42:00 | 200.00 |
| Dune: Part Two | Screen 3 | 2D | 17:00:00 | 19:46:00 | 220.00 |

---

## Entity Relationship Overview

```
cities (1) ──< theatres (1) ──< screens (1) ──< seats
                                    │
                                    └──< shows >──── movies
                                          │
                                        bookings >── users
                                          │
                                    booking_seats
```

Full SQL (DDL + DML + P2 query) is in [`schema.sql`](./schema.sql).
