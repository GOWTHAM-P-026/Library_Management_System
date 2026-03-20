from flask import Flask, render_template, request, redirect, url_for, flash, jsonify
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, SubmitField, TextAreaField, IntegerField, DateField, SelectField
from wtforms.validators import DataRequired, Email, Length, EqualTo
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
import os
import hashlib
import sqlite3
from datetime import datetime, timedelta

app = Flask(__name__)
app.config['SECRET_KEY'] = 'your-secret-key-here'

login_manager = LoginManager(app)
login_manager.login_view = 'login'

from models import User, Book, Member, Transaction

class UserWrapper(UserMixin):
    def __init__(self, user_data):
        self.id = user_data['id']
        self.username = user_data['username']
        self.email = user_data['email']
        self.role = user_data['role']

@login_manager.user_loader
def load_user(user_id):
    user_data = User.get_by_id(int(user_id))
    if user_data:
        return UserWrapper(user_data)
    return None

# Forms
class LoginForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired()])
    password = PasswordField('Password', validators=[DataRequired()])
    submit = SubmitField('Login')

class RegistrationForm(FlaskForm):
    username = StringField('Username', validators=[DataRequired(), Length(min=2, max=150)])
    email = StringField('Email', validators=[DataRequired(), Email()])
    password = PasswordField('Password', validators=[DataRequired(), Length(min=6)])
    confirm_password = PasswordField('Confirm Password', validators=[DataRequired(), EqualTo('password')])
    submit = SubmitField('Register')

class BookForm(FlaskForm):
    title = StringField('Title', validators=[DataRequired()])
    author = StringField('Author', validators=[DataRequired()])
    isbn = StringField('ISBN', validators=[DataRequired()])
    genre = StringField('Genre')
    description = TextAreaField('Description')
    total_copies = IntegerField('Total Copies', default=1)
    published_year = IntegerField('Published Year')
    submit = SubmitField('Save Book')

class MemberForm(FlaskForm):
    name = StringField('Name', validators=[DataRequired()])
    email = StringField('Email', validators=[DataRequired(), Email()])
    phone = StringField('Phone')
    address = TextAreaField('Address')
    submit = SubmitField('Save Member')

class TransactionForm(FlaskForm):
    book_id = SelectField('Book', coerce=int, validators=[DataRequired()])
    member_id = SelectField('Member', coerce=int, validators=[DataRequired()])
    due_date = DateField('Due Date', validators=[DataRequired()])
    submit = SubmitField('Issue Book')

# Routes
@app.route('/')
def index():
    if current_user.is_authenticated:
        books = Book.get_all()
        return render_template('index.html', books=books)
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    form = LoginForm()
    if form.validate_on_submit():
        user_data = User.get_by_username(form.username.data)
        if user_data and user_data['password'] == hashlib.sha256(form.password.data.encode()).hexdigest():
            if user_data['role'] != 'member':
                flash('Please use the admin login page for librarian accounts')
                return redirect(url_for('admin_login'))
            user = UserWrapper(user_data)
            login_user(user)
            return redirect(url_for('index'))
        flash('Invalid username or password')
    return render_template('login.html', form=form)

@app.route('/admin/login', methods=['GET', 'POST'])
def admin_login():
    form = LoginForm()
    if form.validate_on_submit():
        user_data = User.get_by_username(form.username.data)
        if user_data and user_data['password'] == hashlib.sha256(form.password.data.encode()).hexdigest() and user_data['role'] == 'librarian':
            user = UserWrapper(user_data)
            login_user(user)
            return redirect(url_for('index'))
        flash('Invalid admin credentials')
    return render_template('admin_login.html', form=form)

@app.route('/register', methods=['GET', 'POST'])
def register():
    form = RegistrationForm()
    if form.validate_on_submit():
        try:
            User.create(form.username.data, form.email.data, form.password.data, role='member')
            flash('Account created successfully')
            return redirect(url_for('login'))
        except sqlite3.IntegrityError:
            flash('Username or email already exists')
        except Exception as e:
            flash(f'An error occurred while creating the account: {str(e)}')
    return render_template('register.html', form=form)

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('index'))

@app.route('/books')
@login_required
def books():
    books = Book.get_all()
    return render_template('books.html', books=books)

@app.route('/add_book', methods=['GET', 'POST'])
@login_required
def add_book():
    if current_user.role != 'librarian':
        flash('Access denied')
        return redirect(url_for('index'))
    form = BookForm()
    if form.validate_on_submit():
        try:
            Book.create(
                title=form.title.data,
                author=form.author.data,
                isbn=form.isbn.data,
                genre=form.genre.data,
                description=form.description.data,
                total_copies=form.total_copies.data,
                published_year=form.published_year.data
            )
            flash('Book added successfully')
            return redirect(url_for('books'))
        except sqlite3.IntegrityError:
            flash('ISBN already exists')
        except Exception as e:
            flash(f'An error occurred while adding the book: {str(e)}')
    return render_template('add_book.html', form=form)

@app.route('/edit_book/<int:id>', methods=['GET', 'POST'])
@login_required
def edit_book(id):
    if current_user.role != 'librarian':
        flash('Access denied')
        return redirect(url_for('index'))
    book = Book.get_by_id(id)
    if not book:
        flash('Book not found')
        return redirect(url_for('books'))
    form = BookForm(obj=type('obj', (object,), book))
    if form.validate_on_submit():
        Book.update(id,
            title=form.title.data,
            author=form.author.data,
            isbn=form.isbn.data,
            genre=form.genre.data,
            description=form.description.data,
            total_copies=form.total_copies.data,
            available_copies=form.total_copies.data,
            published_year=form.published_year.data
        )
        flash('Book updated successfully')
        return redirect(url_for('books'))
    return render_template('edit_book.html', form=form, book=book)

@app.route('/delete_book/<int:id>')
@login_required
def delete_book(id):
    if current_user.role != 'librarian':
        flash('Access denied')
        return redirect(url_for('index'))
    Book.delete(id)
    flash('Book deleted successfully')
    return redirect(url_for('books'))

@app.route('/members')
@login_required
def members():
    if current_user.role != 'librarian':
        flash('Access denied')
        return redirect(url_for('index'))
    members = Member.get_all()
    return render_template('members.html', members=members)

@app.route('/add_member', methods=['GET', 'POST'])
@login_required
def add_member():
    if current_user.role != 'librarian':
        flash('Access denied')
        return redirect(url_for('index'))
    form = MemberForm()
    if form.validate_on_submit():
        try:
            Member.create(
                name=form.name.data,
                email=form.email.data,
                phone=form.phone.data,
                address=form.address.data
            )
            flash('Member added successfully')
            return redirect(url_for('members'))
        except sqlite3.IntegrityError:
            flash('Email already exists')
        except Exception as e:
            flash(f'An error occurred while adding the member: {str(e)}')
    return render_template('add_member.html', form=form)

@app.route('/transactions')
@login_required
def transactions():
    if current_user.role != 'librarian':
        flash('Access denied')
        return redirect(url_for('index'))
    transactions = Transaction.get_all()
    # Add book and member info
    for transaction in transactions:
        book = Book.get_by_id(transaction['book_id'])
        member = Member.get_all()
        member = next((m for m in member if m['id'] == transaction['member_id']), None)
        transaction['book'] = book
        transaction['member'] = member
    return render_template('transactions.html', transactions=transactions)

@app.route('/issue_book', methods=['GET', 'POST'])
@login_required
def issue_book():
    if current_user.role != 'librarian':
        flash('Access denied')
        return redirect(url_for('index'))
    form = TransactionForm()
    books = Book.get_all()
    form.book_id.choices = [(b['id'], f"{b['title']} by {b['author']}") for b in books if b['available_copies'] > 0]
    members = Member.get_all()
    form.member_id.choices = [(m['id'], m['name']) for m in members]
    if form.validate_on_submit():
        book = Book.get_by_id(form.book_id.data)
        if book and book['available_copies'] > 0:
            Transaction.create(
                book_id=form.book_id.data,
                member_id=form.member_id.data,
                user_id=current_user.id,
                due_date=form.due_date.data.strftime('%Y-%m-%d')
            )
            Book.update(form.book_id.data, available_copies=book['available_copies'] - 1)
            flash('Book issued successfully')
            return redirect(url_for('transactions'))
        else:
            flash('Book not available')
    return render_template('issue_book.html', form=form)

@app.route('/return_book/<int:id>')
@login_required
def return_book(id):
    if current_user.role != 'librarian':
        flash('Access denied')
        return redirect(url_for('index'))
    transactions = Transaction.get_all()
    transaction = next((t for t in transactions if t['id'] == id), None)
    if transaction and not transaction['return_date']:
        return_date = datetime.now().strftime('%Y-%m-%d')
        fine = 0.0
        if datetime.now() > transaction['due_date']:
            days_overdue = (datetime.now() - transaction['due_date']).days
            fine = days_overdue * 0.5
        Transaction.update(id, return_date=return_date, status='returned', fine=fine)
        book = Book.get_by_id(transaction['book_id'])
        Book.update(transaction['book_id'], available_copies=book['available_copies'] + 1)
        flash('Book returned successfully')
    return redirect(url_for('transactions'))

@app.route('/search')
@login_required
def search():
    query = request.args.get('q', '').lower()
    all_books = Book.get_all()
    books = [book for book in all_books if query in book['title'].lower() or query in book['author'].lower() or query in book['isbn'].lower()]
    return render_template('search.html', books=books, query=query)

if __name__ == '__main__':
    app.run(debug=True)