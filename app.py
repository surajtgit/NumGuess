# app.py
import random
from flask import Flask, render_template, request, session, redirect, url_for

app = Flask(__name__)
app.secret_key = 'simple_secret_key'

# Route 1: Home page to choose who guesses
@app.route('/')
def home():
    session.clear()
    session['state'] = 'home'
    return render_template('index.html', state='home')

# Route 2: Save the chosen game mode and move to range setup
@app.route('/set_mode', methods=['POST'])
def set_mode():
    session['game_mode'] = request.form.get('mode')  # 'comp_guesses' or 'user_guesses'
    session['state'] = 'setup'
    return render_template('index.html', state='setup')

# Route 3: Save range and start the correct game version
@app.route('/set_range', methods=['POST'])
def set_range():
    session['low'] = int(request.form['min_val'])
    session['high'] = int(request.form['max_val'])
    
    # Ensure min is less than max
    if session['low'] > session['high']:
        session['low'], session['high'] = session['high'], session['low']
        
    # Check which mode the user selected
    if session['game_mode'] == 'comp_guesses':
        # Computer mode: calculate first middle guess
        session['guess'] = (session['low'] + session['high']) // 2
        session['state'] = 'playing_comp'
    else:
        # User mode: system picks a secret random number
        session['secret_number'] = random.randint(session['low'], session['high'])
        session['attempts'] = 0
        session['message'] = "Take your first guess!"
        session['state'] = 'playing_user'
        
    return redirect(url_for('game'))

# Route 4: Displays the active game screen
@app.route('/game')
def game():
    return render_template('index.html', 
                         state=session.get('state'), 
                         guess=session.get('guess'), 
                         low=session.get('low'), 
                         high=session.get('high'),
                         message=session.get('message'),
                         attempts=session.get('attempts'))

# Route 5: Handles answers for both game modes
@app.route('/answer', methods=['POST'])
def answer():
    mode = session.get('game_mode')
    
    # --- IF COMPUTER IS GUESSING ---
    if mode == 'comp_guesses':
        user_response = request.form.get('response')
        
        if user_response == 'yes':
            session['state'] = 'won_comp'
        elif user_response == 'higher':
            session['low'] = session['guess'] + 1
        elif user_response == 'lower':
            session['high'] = session['guess'] - 1
            
        # Check for contradictory clues
        if session['low'] > session['high']:
            session['state'] = 'cheat'
            return render_template('index.html', state=session['state'])
            
        if session['state'] == 'playing_comp':
            session['guess'] = (session['low'] + session['high']) // 2
            return redirect(url_for('game'))
            
        return render_template('index.html', state=session['state'], guess=session.get('guess'))
    
    # --- IF USER IS GUESSING ---
    elif mode == 'user_guesses':
        user_guess = int(request.form['user_guess'])
        secret = session['secret_number']
        session['attempts'] += 1
        
        if user_guess == secret:
            session['state'] = 'won_user'
        elif user_guess < secret:
            session['message'] = f"❌ {user_guess} is too low! Try a higher number."
            return redirect(url_for('game'))
        else:
            session['message'] = f"❌ {user_guess} is too high! Try a lower number."
            return redirect(url_for('game'))
            
        return render_template('index.html', state=session['state'], attempts=session['attempts'], secret=secret)

# Route 6: Restart game
@app.route('/reset', methods=['POST'])
def reset():
    session.clear()
    return redirect(url_for('home'))

if __name__ == '__main__':
    app.run(debug=True)