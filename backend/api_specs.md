# Bookstore API Specification (implemented)

This document lists the API endpoints that are implemented in `backend/app.py` as of the latest edits. It is intended to be an accurate reference for the frontend wiring and for testing.

Base URL (development): `http://127.0.0.1:5000`

Auth scheme

- The app uses a simple token stored per-user in the `users.token` column.
- Clients must send `Authorization: Token <token>` header for protected endpoints (cart, logout).

Summary of endpoints

- `GET /` — Health

  - Response: 200 text `Online Bookshop Backend Running!`

- Books collection

  - `GET /books`

    - Query params: `category` (optional), `limit` (optional), `offset` (optional)
    - Response: 200 JSON array of book objects
    - Example: `GET /books?category=technology&limit=20&offset=0`

  - `POST /books`

    - Body JSON: { title, author, price, description, image_url, category, rating }
    - Response: 200 JSON { message: "Book added successfully" }

  - `GET /books/<int:id>`

    - Response: 200 JSON book object or 404 `{ "error": "Book not found" }`

  - `PUT /books/<int:id>`

    - Body JSON: fields used to update (title, author, price, description, image_url, category, rating)
    - Response: 200 JSON { message: "Book updated successfully" }

  - `DELETE /books/<int:id>`
    - Response: 200 JSON { message: "Book deleted successfully" }

- Search

  - `GET /search?q=<term>&limit=<n>&offset=<n>`
    - Performs SQL `LIKE` search on title OR author.
    - Response: 200 JSON array of matching book objects

- Categories

  - `GET /categories`
    - Response: 200 JSON array of category strings (distinct `category` values from `books` table)

- Cart (persistent in DB; requires auth token)

  - `GET /cart`

    - Auth: required (`Authorization: Token <token>`)
    - Response: 200 JSON array of cart items. Each item contains: `cart_item_id`, `book_id`, `quantity`, `title`, `author`, `price`, `image_url`.

  - `POST /cart`

    - Auth: required
    - Body JSON: { "book_id": <int>, "quantity": <int> }
    - Behavior: upserts (if same user + book exists, quantity is increased)
    - Response: 200 JSON { "message": "Added to cart" }

  - `PUT /cart/<int:item_id>`

    - Auth: required
    - Body JSON: { "quantity": <int> }
    - Response: 200 JSON { "message": "Cart item updated" }

  - `DELETE /cart/<int:item_id>`
    - Auth: required
    - Response: 200 JSON { "message": "Removed from cart" }

- Authentication

  - `POST /auth/register`

    - Body JSON: { "email": "...", "password": "...", "birthday": "..." }
    - Creates a user (email must be unique). Stores a hashed password and a generated token.
    - Response: 201 JSON { "token": "...", "user": { id, email, birthday } }
    - Errors: 400 when email already registered or missing fields

  - `POST /auth/login`

    - Body JSON: { "email": "...", "password": "..." }
    - Response: 200 JSON { "token": "...", "user": { id, email, birthday } }
    - Errors: 400 for missing fields, 401 for invalid credentials

  - `POST /auth/logout`
    - Auth: required
    - Behavior: sets the user's token to NULL (server-side logout)
    - Response: 200 JSON { "message": "Logged out" }

Database tables (created by `init_db()`)

- `users` (id, email UNIQUE, password (hashed), birthday, token)
- `books` (id, title, author, price, description, image_url, category, rating)
- `cart_items` (id, user_id, book_id, quantity)

Notes & guidance for frontend wiring

- Base URL: ensure `frontend/js/api.js` points to `http://127.0.0.1:5000` when developing.
- After login/register, the frontend should store the returned token in localStorage (key `bm_token`) and include `Authorization: Token <token>` on requests that require auth.
- `GET /books` supports `category`, `limit`, and `offset` query params in the current implementation; the response is a plain array (not paginated meta). If you prefer pagination metadata, update the backend to return `{ total, limit, offset, items }`.
- Cart endpoints return items joined with `books` metadata already, use `cart_item_id` when updating/deleting.

Error handling summary

- 400: bad request (missing fields, invalid JSON)
- 401: unauthorized (missing or invalid token)
- 404: resource not found (book id)

If you want, I can:

- Generate an OpenAPI (Swagger) YAML from this spec.
- Convert `/books` responses to include pagination metadata.
- Add `GET /auth/me` to return the current user's profile.

---

Generated/updated: December 6, 2025
