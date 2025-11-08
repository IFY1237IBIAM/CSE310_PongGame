"""
Classic Pong Game with AI Difficulty and Menu
---------------------------------------------
Controls:
    ↑ / ↓  : Move Player Paddle
    SPACE  : Pause/Unpause
    R      : Restart Game (after game over)
"""

import arcade
import random
import winsound

# --- Configuration ---
SCREEN_WIDTH = 800
SCREEN_HEIGHT = 600
SCREEN_TITLE = "Classic Pong - CSE310"

PADDLE_WIDTH = 10
PADDLE_HEIGHT = 100
PADDLE_SPEED = 6
BALL_RADIUS = 8
BALL_SPEED = 5
WINNING_SCORE = 10

# AI difficulty multipliers
AI_DIFFICULTY = {"Easy": 0.4, "Medium": 0.7, "Hard": 1.0}

# --- Paddle Class ---
class Paddle:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.width = PADDLE_WIDTH
        self.height = PADDLE_HEIGHT
        self.change_y = 0

    def draw(self):
        arcade.draw_lrbt_rectangle_filled(
            left=self.x - self.width / 2,
            right=self.x + self.width / 2,
            bottom=self.y - self.height / 2,
            top=self.y + self.height / 2,
            color=arcade.color.WHITE
        )

    def update(self):
        self.y += self.change_y
        half = self.height / 2
        if self.y < half:
            self.y = half
        if self.y > SCREEN_HEIGHT - half:
            self.y = SCREEN_HEIGHT - half

# --- Ball Class ---
class Ball:
    def __init__(self, x, y):
        self.x = x
        self.y = y
        self.radius = BALL_RADIUS
        angle = random.uniform(-0.6, 0.6)
        self.change_x = BALL_SPEED * (1 if random.choice([True, False]) else -1)
        self.change_y = BALL_SPEED * angle

    def draw(self):
        arcade.draw_circle_filled(self.x, self.y, self.radius, arcade.color.WHITE)

    def update(self):
        self.x += self.change_x
        self.y += self.change_y

        # Bounce off top/bottom
        if self.y <= self.radius:
            self.y = self.radius
            self.change_y *= -1
            winsound.Beep(1000, 50)
        if self.y >= SCREEN_HEIGHT - self.radius:
            self.y = SCREEN_HEIGHT - self.radius
            self.change_y *= -1
            winsound.Beep(1000, 50)

# --- Main Game Class ---
class PongGame(arcade.Window):
    def __init__(self):
        super().__init__(SCREEN_WIDTH, SCREEN_HEIGHT, SCREEN_TITLE)
        arcade.set_background_color(arcade.color.BLACK)

        self.player = Paddle(30, SCREEN_HEIGHT // 2)
        self.ai = Paddle(SCREEN_WIDTH - 30, SCREEN_HEIGHT // 2)
        self.ball = Ball(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)

        self.player_score = 0
        self.ai_score = 0
        self.paused = False
        self.game_over = False
        self.menu = True
        self.ai_level = "Medium"

        # Background music loop
        winsound.PlaySound("SystemAsterisk", winsound.SND_ALIAS | winsound.SND_ASYNC | winsound.SND_LOOP)

    def reset_ball(self, direction=1):
        self.ball = Ball(SCREEN_WIDTH // 2, SCREEN_HEIGHT // 2)
        self.ball.change_x = BALL_SPEED * direction
        self.ball.change_y = BALL_SPEED * random.uniform(-0.6, 0.6)

    def on_draw(self):
        self.clear()
        if self.menu:
            arcade.draw_text("Classic Pong", SCREEN_WIDTH / 2 - 100, SCREEN_HEIGHT / 2 + 100, arcade.color.WHITE, 36)
            arcade.draw_text("Select Difficulty: 1-Easy  2-Medium  3-Hard", SCREEN_WIDTH / 2 - 180, SCREEN_HEIGHT / 2, arcade.color.WHITE, 24)
        elif self.game_over:
            arcade.draw_text("Game Over", SCREEN_WIDTH / 2 - 80, SCREEN_HEIGHT / 2 + 40, arcade.color.WHITE, 36)
            winner = "Player" if self.player_score > self.ai_score else "AI"
            arcade.draw_text(f"Winner: {winner}", SCREEN_WIDTH / 2 - 80, SCREEN_HEIGHT / 2, arcade.color.WHITE, 24)
            arcade.draw_text("Press R to Restart", SCREEN_WIDTH / 2 - 100, SCREEN_HEIGHT / 2 - 40, arcade.color.WHITE, 24)
        else:
            self.player.draw()
            self.ai.draw()
            self.ball.draw()
            arcade.draw_text(f"Player: {self.player_score}", 50, SCREEN_HEIGHT - 40, arcade.color.WHITE, 18)
            arcade.draw_text(f"AI: {self.ai_score}", SCREEN_WIDTH - 150, SCREEN_HEIGHT - 40, arcade.color.WHITE, 18)

    def on_update(self, delta_time):
        if self.menu or self.paused or self.game_over:
            return

        self.player.update()

        # AI movement based on difficulty
        diff_multiplier = AI_DIFFICULTY[self.ai_level]
        if self.ai.y < self.ball.y:
            self.ai.change_y = min(PADDLE_SPEED * diff_multiplier, self.ball.y - self.ai.y)
        elif self.ai.y > self.ball.y:
            self.ai.change_y = max(-PADDLE_SPEED * diff_multiplier, self.ball.y - self.ai.y)
        else:
            self.ai.change_y = 0
        self.ai.update()

        self.ball.update()

        # Ball collisions with paddles
        if (self.ball.x - self.ball.radius <= self.player.x + self.player.width/2 and
            abs(self.ball.y - self.player.y) <= self.player.height/2):
            self.ball.x = self.player.x + self.player.width/2 + self.ball.radius
            self.ball.change_x *= -1
            offset = (self.ball.y - self.player.y) / (self.player.height/2)
            self.ball.change_y += offset * 2
            winsound.Beep(1200, 50)

        if (self.ball.x + self.ball.radius >= self.ai.x - self.ai.width/2 and
            abs(self.ball.y - self.ai.y) <= self.ai.height/2):
            self.ball.x = self.ai.x - self.ai.width/2 - self.ball.radius
            self.ball.change_x *= -1
            offset = (self.ball.y - self.ai.y) / (self.ai.height/2)
            self.ball.change_y += offset * 2
            winsound.Beep(1200, 50)

        # Scoring
        if self.ball.x < 0:
            self.ai_score += 1
            winsound.Beep(600, 100)
            if self.ai_score >= WINNING_SCORE:
                self.game_over = True
            else:
                self.reset_ball(direction=-1)

        if self.ball.x > SCREEN_WIDTH:
            self.player_score += 1
            winsound.Beep(800, 100)
            if self.player_score >= WINNING_SCORE:
                self.game_over = True
            else:
                self.reset_ball(direction=1)

    def on_key_press(self, key, modifiers):
        if self.menu:
            if key == arcade.key.KEY_1:
                self.ai_level = "Easy"
                self.menu = False
            elif key == arcade.key.KEY_2:
                self.ai_level = "Medium"
                self.menu = False
            elif key == arcade.key.KEY_3:
                self.ai_level = "Hard"
                self.menu = False
            return

        if key == arcade.key.UP:
            self.player.change_y = PADDLE_SPEED
        elif key == arcade.key.DOWN:
            self.player.change_y = -PADDLE_SPEED
        elif key == arcade.key.SPACE:
            self.paused = not self.paused
            if self.paused:
                winsound.PlaySound(None, winsound.SND_PURGE)  # stop music when paused
            else:
                winsound.PlaySound("SystemAsterisk", winsound.SND_ALIAS | winsound.SND_ASYNC | winsound.SND_LOOP)
        elif key == arcade.key.R and self.game_over:
            self.player_score = 0
            self.ai_score = 0
            self.game_over = False
            self.reset_ball(direction=1)

    def on_key_release(self, key, modifiers):
        if key in (arcade.key.UP, arcade.key.DOWN):
            self.player.change_y = 0

# --- Main Entry ---
def main():
    PongGame()
    arcade.run()

if __name__ == "__main__":
    main()
