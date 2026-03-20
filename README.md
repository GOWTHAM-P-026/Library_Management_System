# Library Management System

A comprehensive library management system built with Flask (Python backend) and HTML/CSS/JavaScript (frontend). Features automatic database creation using SQLite3.

## Features

- **User Authentication**: Login and registration for librarians and members
- **Book Management**: Add, edit, delete, and search books
- **Member Management**: Manage library members
- **Transaction Management**: Issue and return books with due dates and fines
- **Search Functionality**: Search books by title, author, or ISBN
- **Dashboard**: Overview of library statistics
- **Responsive Design**: Bootstrap-based UI that works on all devices

## Advanced Features

- Automatic database creation and migration
- Role-based access control (librarian vs member)
- Fine calculation for overdue books ($0.50 per day)
- Real-time availability tracking
- Comprehensive transaction history

## Installation

1. Clone or download the project files
2. Install Python 3.7+ if not already installed
3. Install dependencies:
   ```
   pip install -r requirements.txt
   ```

## Running the Application

1. Navigate to the project directory
2. Run the Flask application:
   ```
   python app.py
   ```
3. Open your web browser and go to `http://127.0.0.1:5000/`

## Database

The application uses SQLite database which is automatically created when you first run the app. The database file `library.db` will be created in the project root.

## Default Users

After running the app, you can register new users. The first user registered as 'librarian' will have admin privileges.

## Usage

1. **Register**: Create an account as either a librarian or member
2. **Login**: Use your credentials to access the system
3. **For Librarians**:
   - Add/edit/delete books
   - Manage members
   - Issue and return books
   - View all transactions
4. **For Members**:
   - Browse and search books
   - View their transaction history

## API Endpoints

- `/` - Home/Dashboard
- `/login` - User login
- `/register` - User registration
- `/books` - Book listing
- `/add_book` - Add new book
- `/edit_book/<id>` - Edit book
- `/delete_book/<id>` - Delete book
- `/members` - Member listing
- `/add_member` - Add new member
- `/transactions` - Transaction listing
- `/issue_book` - Issue book to member
- `/return_book/<id>` - Return book
- `/search` - Search books

## Technologies Used

- **Backend**: Flask, SQLite3, Flask-Login, Flask-WTF
- **Frontend**: HTML5, CSS3, Bootstrap 5, JavaScript
- **Database**: SQLite (auto-created)

## Security Features

- Password hashing with SHA256
- CSRF protection with Flask-WTF
- Session management with Flask-Login
- Role-based access control

## Future Enhancements

- Email notifications for due dates
- Barcode/QR code integration
- Advanced reporting and analytics
- REST API for mobile app integration
- Multi-language support