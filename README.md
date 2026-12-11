# Qulay Sayohat

#### Video Demo: https://youtu.be/MQ8Anzmf0wc

#### Description:

## Overview

Qulay Sayohat is a web-based travel planning application developed as my CS50x Final Project. The main purpose of this project is to help users explore travel destinations, find hotels, save their favorite places, and organize their travel plans in one convenient platform.

Planning a trip can involve searching through many websites and keeping information in different places. Qulay Sayohat brings several useful travel planning features together in a single application. It provides a simple interface where users can discover destinations and manage their personal travel plans.

## Main Features

### User Registration and Login

Users can create an account and log in using their email address and password. Passwords are securely stored using password hashing rather than being saved as plain text. The application uses sessions to maintain user authentication.

### Destinations and Search

Users can browse available travel destinations and search for places they are interested in visiting. This feature makes it easier to find relevant travel information.

### Hotels

The application provides a hotel section where users can browse available hotels and open individual hotel detail pages to view more information.

### Travel Plans

Logged-in users can create personal travel plans. They can view their saved plans, edit existing plans, and delete plans that they no longer need. This allows users to organize their travel ideas in one place.

### Favorites

Users can add destinations or travel options to their favorites and remove them later. This makes it easier to return to places they are interested in.

### Admin Panel

The project includes an administration area for authorized administrators. Administrators can manage destination and hotel information. User roles are stored in the database, allowing the application to distinguish between regular users and administrators.

## Technologies Used

- Python: Main programming language used for the application logic.
- Flask: Web framework used to create routes and handle requests.
- SQLite: Database used to store user accounts, travel information, hotels, and favorites.
- HTML: Used to structure the web pages.
- CSS: Used to design the interface and page layouts.
- JavaScript: Used for client-side interactions.
- Flask-WTF and WTForms: Used for form handling and CSRF protection.

## Project Files

### app.py

This is the main application file. It initializes the Flask application, configures sessions and security settings, connects to the SQLite database, and defines the application routes. It handles registration, login, searching, hotel pages, travel plans, favorites, and administrator operations.

### requirements.txt

This file lists the Python packages required by the project. It allows another developer to install the dependencies needed to run the application.

### travel.db

This is the local SQLite database used by the application. It stores the information required for the different features. The database file is created and managed locally and is not required to be included in the public source repository.

### static/style.css

This file contains the CSS styles used throughout the website. It controls the visual appearance, layout, colors, spacing, and responsive presentation of the pages.

### templates/

This directory contains the HTML templates rendered by Flask.

- index.html: Main homepage.
- register.html: User registration page.
- login.html: User login page.
- search.html: Destination search results.
- hotels.html: Hotel listing page.
- hotel_detail.html: Individual hotel information.
- trips.html: User travel plans.
- edit_trip.html: Page for editing a travel plan.
- favorites.html: Saved favorite destinations.
- admin.html: Administration panel.

## Design Decisions

I chose Flask because it is lightweight, flexible, and suitable for building a web application while keeping the code understandable. Python also allowed me to organize the application logic clearly.

SQLite was selected because it is simple to configure and works well for a project of this size. It does not require a separate database server. HTML, CSS, and JavaScript were used to create the user interface and make the website easier to navigate.

The application separates its backend logic, static styling, and HTML templates. This organization makes the project easier to understand, maintain, and extend.

Security was also considered during development. Password hashing helps protect user passwords, session handling supports authenticated access, and CSRF protection is used for forms that submit data.

## How to Run the Project

1. Clone or download the project repository.
2. Open a terminal in the project directory.
3. Install the required packages:

   pip install -r requirements.txt

4. Set a Flask secret key in the terminal:

   export FLASK_SECRET_KEY=$(python -c "import secrets; print(secrets.token_hex(32))")

5. Start the Flask development server:

   python -m flask --app app run --host=0.0.0.0 --port=5000

6. Open the local address provided by Flask in your browser.

## Conclusion

Qulay Sayohat combines several practical travel planning tools in one web application. Through this project, I applied concepts from CS50x, including Python programming, web development, databases, user authentication, forms, and application structure. Building the project helped me understand how frontend pages, backend routes, and database operations work together to create a functional web application.

The project can be extended in the future with additional travel information, maps, booking integrations, and more advanced search features.
