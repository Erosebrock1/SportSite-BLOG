# SportSite-BLOG

A Flask sports site for Minnesota teams with comments, login, and admin features.

## Features
- Home page
- Teams page with form to add teams (including logo upload)
- Team detail pages with comments
- User registration and login (comments are tied to the logged-in user)
- Admin page to view, edit, and delete teams and comments
- About page
- Database storage with SQLAlchemy

## Setup

1. Clone the repo
   bash
   git clone https://github.com/Erosebrock1/SportSite-BLOG.git
   cd SportSite-BLOG
   ```

2. Create and activate a virtual environment
   ```powershell
   py -m venv venv
   .\venv\Scripts\Activate.ps1
   ```

3. Install requirements
   ```powershell
   pip install -r requirements.txt
   ```

4. Run the site
   ```powershell
   flask run --debug
   ```

5. Open in browser
   ```
   http://127.0.0.1:5000
   ```

## Pages
- / — Home
- /teams — View and add teams
- /admin/teams — Admin panel
- /about — About page

## Notes
- Team images go in static/images/
- Database file is created automatically in instance/
- You must be logged in to post comments
