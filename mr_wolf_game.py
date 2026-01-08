"""
Mr Wolf Game Logic
A digital implementation of the classic children's game "What's the Time, Mr Wolf?"
"""

import random
from typing import List, Dict, Optional


class Player:
    """Represents a player in the game"""

    def __init__(self, name: str, position: int = 0):
        self.name = name
        self.position = position
        self.is_caught = False
        self.is_safe = False

    def move_forward(self, steps: int):
        """Move player forward by specified steps"""
        if not self.is_caught and not self.is_safe:
            self.position += steps

    def move_backward(self, steps: int):
        """Move player backward by specified steps"""
        if not self.is_caught and not self.is_safe:
            self.position = max(0, self.position - steps)

    def to_dict(self) -> Dict:
        """Convert player to dictionary for JSON serialization"""
        return {
            'name': self.name,
            'position': self.position,
            'is_caught': self.is_caught,
            'is_safe': self.is_safe
        }


class MrWolfGame:
    """Main game controller for What's the Time Mr Wolf"""

    FINISH_LINE = 100
    WOLF_POSITION = 100
    START_LINE = 0

    def __init__(self, player_names: List[str]):
        self.players = [Player(name) for name in player_names]
        self.wolf_position = self.WOLF_POSITION
        self.is_dinner_time = False
        self.game_over = False
        self.turn_count = 0
        self.last_time = None
        self.message = "Game started! Ask 'What's the time, Mr Wolf?'"

    def ask_time(self) -> Dict:
        """
        Players ask Mr Wolf for the time
        Returns the game state after Mr Wolf responds
        """
        if self.game_over:
            return self.get_game_state()

        self.turn_count += 1

        # Decide if it's dinner time (random chance, increases as players get closer)
        max_player_position = max(p.position for p in self.players if not p.is_caught)
        dinner_chance = min(0.1 + (max_player_position / self.FINISH_LINE) * 0.4, 0.5)

        if random.random() < dinner_chance and max_player_position > 20:
            self.is_dinner_time = True
            self.last_time = "DINNER TIME!"
            self.message = "🐺 DINNER TIME! Run back to the start!"

            # Wolf chases players
            self._chase_players()
        else:
            # Mr Wolf tells the time (1-12 o'clock)
            time = random.randint(1, 12)
            self.last_time = f"{time} o'clock"
            self.message = f"Mr Wolf says: {self.last_time}. Take {time} steps forward!"

            # Move players forward
            for player in self.players:
                if not player.is_caught and not player.is_safe:
                    player.move_forward(time)

                    # Check if player reached the finish line
                    if player.position >= self.FINISH_LINE:
                        player.is_safe = True
                        self.message += f"\n🎉 {player.name} reached the finish line!"

        # Check if game is over
        self._check_game_over()

        return self.get_game_state()

    def _chase_players(self):
        """Mr Wolf chases the players back to start"""
        chase_speed = random.randint(15, 30)

        for player in self.players:
            if player.is_caught or player.is_safe:
                continue

            # Player tries to run back
            run_speed = random.randint(10, 25)

            # Calculate if wolf catches the player
            # The further the player is, the harder it is to escape
            escape_difficulty = player.position / self.FINISH_LINE
            catch_chance = escape_difficulty * (chase_speed / (chase_speed + run_speed))

            if random.random() < catch_chance:
                player.is_caught = True
                self.message += f"\n🍖 {player.name} was caught by Mr Wolf!"
            else:
                player.position = 0  # Made it back safely
                self.message += f"\n✅ {player.name} escaped back to start!"

        self.is_dinner_time = False

    def _check_game_over(self):
        """Check if the game is over"""
        active_players = [p for p in self.players if not p.is_caught and not p.is_safe]

        if not active_players:
            self.game_over = True
            winners = [p for p in self.players if p.is_safe]
            if winners:
                self.message += f"\n\n🏆 Game Over! Winners: {', '.join(p.name for p in winners)}"
            else:
                self.message += "\n\n🐺 Game Over! Mr Wolf caught everyone!"

    def get_game_state(self) -> Dict:
        """Get current game state for frontend"""
        return {
            'players': [p.to_dict() for p in self.players],
            'wolf_position': self.wolf_position,
            'is_dinner_time': self.is_dinner_time,
            'game_over': self.game_over,
            'turn_count': self.turn_count,
            'last_time': self.last_time,
            'message': self.message,
            'finish_line': self.FINISH_LINE
        }

    def reset_game(self):
        """Reset the game to initial state"""
        for player in self.players:
            player.position = 0
            player.is_caught = False
            player.is_safe = False

        self.wolf_position = self.WOLF_POSITION
        self.is_dinner_time = False
        self.game_over = False
        self.turn_count = 0
        self.last_time = None
        self.message = "Game reset! Ask 'What's the time, Mr Wolf?'"
