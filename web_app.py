import sqlite3
from flask import Flask, render_template, request, redirect, url_for, flash, session
import warnings
warnings.filterwarnings('ignore')


import numpy as np
import json
from sklearn.base import BaseEstimator, TransformerMixin
import re
import string
import pickle




app = Flask(__name__)
app.config['SECRET_KEY'] = 'your_secret_key'  # Secret key for sessions


import pickle 
with open('model/rf_model.pkl','rb') as file:
    model=pickle.load(file)

import pickle 
with open('model/scaler.pkl','rb') as file:
    scaler=pickle.load(file)


# Database connection function
def get_db_connection():
    conn = sqlite3.connect('database.db')
    conn.row_factory = sqlite3.Row  # Allow access to columns by name
    return conn




@app.route('/')
def index():
    if 'user_id' in session:
        return render_template('home.html')  # If user is logged in, redirect to home
    return render_template('index.html')


@app.route('/form')
def form():
    if 'user_id' in session:
        return render_template('form.html')  # If user is logged in, redirect to home
    return redirect(url_for('index'))

# @app.route('/home')
# def home():
#     if 'user_id' not in session:
#         return redirect(url_for('index'))  # If user is not logged in, redirect to index
#     return render_template('home.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form.get('username')
        password = request.form.get('password')
        
        # Check if the user exists in the database
        conn = get_db_connection()
        user = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()
        conn.close()
        
        if user and user['password'] == password:
            session['user_id'] = user['id']  # Store the user ID in the session
            session['username'] = user['username']  # Optionally store the username
            return redirect(url_for('index'))
        flash('Invalid username or password!', 'danger')
    return render_template('login.html')

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form.get('username')
        email = request.form.get('email')
        password = request.form.get('password')
        
        # Check if username already exists
        conn = get_db_connection()
        user_exists = conn.execute('SELECT * FROM users WHERE username = ?', (username,)).fetchone()

        if user_exists:
            flash('Username already exists!', 'danger')
        else:
            conn.execute('INSERT INTO users (username, email, password) VALUES (?, ?, ?)', (username, email, password))
            conn.commit()
            conn.close()
            flash('Account created successfully!', 'success')
            return redirect(url_for('login'))
    return render_template('register.html')






@app.route('/prediction', methods=['GET', 'POST'])
def prediction():
    if request.method == 'POST':
        State= request.form['State']
        Kidnap_Assault= request.form['Kidnap_Assault']
        Dowry_Deaths= request.form['Dowry_Deaths']
        Assault_on_Women= request.form['Assault_on_Women']
        Assault_on_Minors= request.form['Assault_on_Minors']
        Domestic_Violence= request.form['Domestic_Violence']
        Witchcraft= request.form['Witchcraft']
        

        
        features = [
            State,  
            Kidnap_Assault,   
            Dowry_Deaths,  
            Assault_on_Women,  
            Assault_on_Minors,
            Domestic_Violence,
            Witchcraft  
            
        ]
        print(features)
        formatted_data=np.array([features])

        result=model.predict(scaler.transform(formatted_data))

        print("result_______", result)
        return render_template('result.html',result=int(result[0]))
    flash('error in predicting', 'danger')
    return render_template('home.html')




@app.route('/logout')
def logout():
    session.pop('user_id', None)  # Remove user_id from session
    session.pop('username', None)  # Remove username from session (if stored)
    flash('You have been logged out successfully!', 'success')
    return redirect(url_for('index'))  # Redirect to the login page


if __name__ == '__main__':
    # Initialize database if not already done
    conn = get_db_connection()
    conn.execute('''CREATE TABLE IF NOT EXISTS users (
                        id INTEGER PRIMARY KEY AUTOINCREMENT,
                        username TEXT UNIQUE NOT NULL,
                        email TEXT NOT NULL,
                        password TEXT NOT NULL
                    )''')
    conn.commit()
    conn.close()

    app.run(debug=True)




