# Tenza

Tenza is a React + Vite storefront/landing experience for skating boots, with a featured home page, full shop page, and session booking modal.

## Tech Stack

- React 18
- React Router DOM
- Vite 5
- Plain CSS

## Features

- Home sections: Hero, Metrics, Story, Featured, Gallery, CTA, Footer
- Shop page with product grid, filters, and pagination
- Booking modal with:
  - Date picker
  - Time slot selection
  - Required form validation
  - Confirmation state
- Responsive layout for desktop and mobile

## Project Structure

```text
src/
  components/
    BackToTop.jsx
    BookingModal.jsx
    CTA.jsx
    Footer.jsx
    Gallery.jsx
    Hero.jsx
    LoadingScreen.jsx
    Metrics.jsx
    Navbar.jsx
    Products.jsx
    Shop.jsx
    Story.jsx
  App.jsx
  main.jsx
  styles.css
public/
  images/
```

## Getting Started

1. Install dependencies:

```bash
npm install
```

2. Start development server:

```bash
npm run dev
```

3. Build for production:

```bash
npm run build
```

4. Preview production build:

```bash
npm run preview
```

## Routes

- `/` → Home page
- `/shop` → Shop page

## Notes

- Static assets are in `public/images`.
- Main styling is in `src/styles.css`.
