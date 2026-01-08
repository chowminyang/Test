# 🐺 What's the Time, Mr Wolf? - Interactive Game

A fun, interactive web-based implementation of the classic children's game "What's the Time, Mr Wolf?"

## 🎮 How to Play

### The Classic Game Rules

1. **Mr Wolf** stands at one end of the playing field
2. **Players** start at the opposite end
3. Players call out: **"What's the time, Mr Wolf?"**
4. Mr Wolf responds with a time (e.g., "3 o'clock")
5. Players take that many steps forward
6. At any point, Mr Wolf might shout **"DINNER TIME!"**
7. When it's dinner time, players must run back to the start
8. If Mr Wolf catches you, you're out!
9. If you reach the finish line, you win!

## 🚀 Quick Start

### 1. Install Dependencies

```bash
pip install flask
```

### 2. Run the Game

```bash
python mr_wolf_app.py
```

### 3. Play!

Open your browser and go to: **http://localhost:5001**

## 🎯 Game Features

- **Multiple Players**: Add as many players as you want
- **Animated Gameplay**: Watch players move across the field
- **Random Events**: Mr Wolf decides when it's dinner time based on player positions
- **Visual Feedback**: See who's caught, who's safe, and who's still running
- **Turn Tracking**: Keep track of turns and game statistics
- **Beautiful UI**: Colorful, kid-friendly interface with emojis

## 📁 Files

- `mr_wolf_game.py` - Core game logic and rules
- `mr_wolf_app.py` - Flask web server
- `templates/mr_wolf.html` - Interactive game interface

## 🎲 Game Mechanics

### Movement
- Each turn, Mr Wolf announces a time (1-12 o'clock)
- Players move forward that many steps
- The finish line is at position 100

### Dinner Time
- The chance of "dinner time" increases as players get closer to Mr Wolf
- When it's dinner time, players must run back to start
- The further you are from start, the higher the chance of being caught
- Both wolf's chase speed and player's run speed are randomized

### Winning Conditions
- **Win**: Reach the finish line (position 100)
- **Lose**: Get caught by Mr Wolf during dinner time
- **Game Over**: When all players are either caught or safe

## 🎨 Customization

You can customize the game by modifying:
- `FINISH_LINE` - Distance to win (default: 100)
- Dinner time probability in `ask_time()` method
- Chase mechanics in `_chase_players()` method
- Player icons and colors in the HTML template

## 🐛 Troubleshooting

**Port already in use?**
- Change the port in `mr_wolf_app.py`: `app.run(port=5002)`

**Can't connect?**
- Make sure Flask is installed: `pip install flask`
- Check that the server is running
- Try accessing via `http://127.0.0.1:5001` instead

## 🎉 Have Fun!

Enjoy playing this classic game with friends and family! Perfect for parties, classrooms, or just having fun at home.
