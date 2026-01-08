"""
Flask Web Application for Mr Wolf Game
Serves the interactive "What's the Time, Mr Wolf?" game
"""

from flask import Flask, render_template, request, jsonify, session
from mr_wolf_game import MrWolfGame
import secrets

app = Flask(__name__)
app.secret_key = secrets.token_hex(16)

# Store active games in memory (in production, use a database)
games = {}


@app.route('/')
def index():
    """Main page - redirect to Mr Wolf game"""
    return render_template('mr_wolf.html')


@app.route('/mr-wolf')
def mr_wolf_game():
    """Render the Mr Wolf game page"""
    return render_template('mr_wolf.html')


@app.route('/mr-wolf/start', methods=['POST'])
def start_game():
    """Start a new Mr Wolf game"""
    data = request.get_json()
    player_names = data.get('players', [])

    if not player_names:
        return jsonify({'error': 'At least one player required'}), 400

    # Create new game
    game = MrWolfGame(player_names)

    # Store game in session
    session_id = session.get('session_id')
    if not session_id:
        session_id = secrets.token_hex(8)
        session['session_id'] = session_id

    games[session_id] = game

    return jsonify(game.get_game_state())


@app.route('/mr-wolf/ask', methods=['POST'])
def ask_mr_wolf():
    """Player asks 'What's the time, Mr Wolf?'"""
    session_id = session.get('session_id')

    if not session_id or session_id not in games:
        return jsonify({'error': 'No active game'}), 400

    game = games[session_id]
    game_state = game.ask_time()

    return jsonify(game_state)


@app.route('/mr-wolf/reset', methods=['POST'])
def reset_game():
    """Reset the current game"""
    session_id = session.get('session_id')

    if not session_id or session_id not in games:
        return jsonify({'error': 'No active game'}), 400

    game = games[session_id]
    game.reset_game()

    return jsonify(game.get_game_state())


@app.route('/mr-wolf/state', methods=['GET'])
def get_game_state():
    """Get current game state"""
    session_id = session.get('session_id')

    if not session_id or session_id not in games:
        return jsonify({'error': 'No active game'}), 400

    game = games[session_id]
    return jsonify(game.get_game_state())


if __name__ == '__main__':
    print("\n" + "="*60)
    print("🐺 What's the Time, Mr Wolf? - Game Server")
    print("="*60)
    print("\nStarting server...")
    print("Open your browser and go to: http://localhost:5001")
    print("\nPress Ctrl+C to stop the server")
    print("="*60 + "\n")

    app.run(debug=True, host='0.0.0.0', port=5001)
