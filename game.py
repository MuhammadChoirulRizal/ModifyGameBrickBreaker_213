import tkinter as tk
import random

class GameObject(object):
    def __init__(self, canvas, item):
        self.canvas = canvas
        self.item = item

    def get_position(self):
        return self.canvas.coords(self.item)

    def move(self, x, y):
        self.canvas.move(self.item, x, y)

    def delete(self):
        self.canvas.delete(self.item)

class Ball(GameObject):
    def __init__(self, canvas, x, y):
        self.radius = 12  # Ditingkatkan dari 8 ke 12
        self.direction = [1, -1]
        self.speed = 5
        item = canvas.create_oval(x-self.radius, y-self.radius,
                                  x+self.radius, y+self.radius,
                                  fill='white', outline='black')
        super(Ball, self).__init__(canvas, item)

    def update(self):
        coords = self.get_position()
        width = self.canvas.winfo_width()
        if coords[0] <= 0 or coords[2] >= width:
            self.direction[0] *= -1
        if coords[1] <= 0:
            self.direction[1] *= -1
        x = self.direction[0] * self.speed
        y = self.direction[1] * self.speed
        self.move(x, y)

    def collide(self, game_objects):
        coords = self.get_position()
        x = (coords[0] + coords[2]) * 0.5
        if len(game_objects) > 1:
            self.direction[1] *= -1
        elif len(game_objects) == 1:
            game_object = game_objects[0]
            coords = game_object.get_position()
            if x > coords[2]:
                self.direction[0] = 1
            elif x < coords[0]:
                self.direction[0] = -1
            else:
                self.direction[1] *= -1

        for game_object in game_objects:
            if isinstance(game_object, Brick):
                game_object.hit()

class Paddle(GameObject):
    def __init__(self, canvas, x, y):
        self.width = 100  # Ditingkatkan dari 60 ke 100
        self.height = 12  # Ditingkatkan dari 8 ke 12
        self.ball = None
        item = canvas.create_rectangle(x - self.width / 2,
                                       y - self.height / 2,
                                       x + self.width / 2,
                                       y + self.height / 2,
                                       fill='#FFB643', outline='black')
        super(Paddle, self).__init__(canvas, item)

    def set_ball(self, ball):
        self.ball = ball

    def move(self, offset):
        coords = self.get_position()
        width = self.canvas.winfo_width()
        if coords[0] + offset >= 0 and coords[2] + offset <= width:
            super(Paddle, self).move(offset, 0)
            if self.ball is not None:
                self.ball.move(offset, 0)

class Brick(GameObject):
    COLORS = {1: '#4535AA', 2: '#ED639E', 3: '#8FE1A2'}

    def __init__(self, canvas, x, y, hits):
        self.width = 60  # Ditingkatkan dari 40 ke 60
        self.height = 25  # Ditingkatkan dari 15 ke 25
        self.hits = hits
        color = Brick.COLORS[hits]
        item = canvas.create_rectangle(x - self.width / 2,
                                       y - self.height / 2,
                                       x + self.width / 2,
                                       y + self.height / 2,
                                       fill=color, outline='black', tags='brick')
        super(Brick, self).__init__(canvas, item)

    def hit(self):
        self.hits -= 1
        if self.hits == 0:
            self.delete()
        else:
            self.canvas.itemconfig(self.item,
                                   fill=Brick.COLORS[self.hits])

class PowerUp(GameObject):
    def __init__(self, canvas, x, y, type_):
        self.type = type_
        self.speed = 3
        if type_ == 'extra_life':
            color = 'green'
        elif type_ == 'larger_paddle':
            color = 'blue'
        elif type_ == 'faster_ball':
            color = 'red'
        item = canvas.create_oval(x-12, y-12, x+12, y+12, fill=color, outline='black')  # Radius ditingkatkan dari 8 ke 12
        super(PowerUp, self).__init__(canvas, item)

    def update(self):
        self.move(0, self.speed)

class Game(tk.Frame):
    def __init__(self, master):
        super(Game, self).__init__(master)
        self.lives = 3
        self.score = 0
        self.level = 1
        self.width = 800  # Ditingkatkan dari 500 ke 800
        self.height = 600  # Ditingkatkan dari 300 ke 600
        self.canvas = tk.Canvas(self, bg='#D6D1F5',
                                width=self.width,
                                height=self.height,)
        self.canvas.pack()
        self.pack()

        self.items = {}
        self.ball = None
        self.paddle = Paddle(self.canvas, self.width/2, 500)  # y ditingkatkan dari 245 ke 500
        self.items[self.paddle.item] = self.paddle
        self.bricks = []
        self.power_ups = []
        self.create_level()

        self.hud = None
        self.setup_game()
        self.canvas.focus_set()
        self.canvas.bind('<Left>', lambda _: self.paddle.move(-10))
        self.canvas.bind('<Right>', lambda _: self.paddle.move(10))

    def create_level(self):
        # Baris ditingkatkan dari 5 ke 8, y range(50, 251, 25) untuk 8 baris: 50,75,100,125,150,175,200,225
        for y in range(50, 251, 25):
            for x in range(5, self.width - 5, 60):  # Step ditingkatkan dari 40 ke 60
                hits = random.randint(1, 3)
                self.add_brick(x + 30, y, hits)

    def setup_game(self):
        self.add_ball()
        self.update_hud()
        self.text = self.draw_text(400, 300, 'Press Space to start')  # x ditingkatkan dari 250 ke 400, y dari 150 ke 300
        self.canvas.bind('<space>', lambda _: self.start_game())

    def add_ball(self):
        if self.ball is not None:
            self.ball.delete()
        paddle_coords = self.paddle.get_position()
        x = (paddle_coords[0] + paddle_coords[2]) * 0.5
        self.ball = Ball(self.canvas, x, 480)  # y ditingkatkan dari 233 ke 480
        self.paddle.set_ball(self.ball)

    def add_brick(self, x, y, hits):
        brick = Brick(self.canvas, x, y, hits)
        self.items[brick.item] = brick
        self.bricks.append(brick)

    def add_power_up(self, x, y):
        type_ = random.choice(['extra_life', 'larger_paddle', 'faster_ball'])
        power_up = PowerUp(self.canvas, x, y, type_)
        self.items[power_up.item] = power_up
        self.power_ups.append(power_up)

    def draw_text(self, x, y, text, size='40'):
        font = ('Forte', size)
        return self.canvas.create_text(x, y, text=text, font=font)

    def update_hud(self):
        text = f'Lives: {self.lives} | Score: {self.score} | Level: {self.level}'
        if self.hud is None:
            self.hud = self.draw_text(400, 20, text, 15)  # x ditingkatkan dari 250 ke 400, size dari 12 ke 15
        else:
            self.canvas.itemconfig(self.hud, text=text)

    def start_game(self):
        self.canvas.unbind('<space>')
        self.canvas.delete(self.text)
        self.paddle.ball = None
        self.game_loop()

    def game_loop(self):
        self.check_collisions()
        self.update_power_ups()
        num_bricks = len(self.canvas.find_withtag('brick'))
        if num_bricks == 0:
            self.level += 1
            self.score += 1000
            self.canvas.delete(self.text) if hasattr(self, 'text') else None
            self.text = self.draw_text(400, 300, f'Level {self.level}! Press Space to continue')  # x ditingkatkan
            self.canvas.bind('<space>', lambda _: self.next_level())
        elif self.ball.get_position()[3] >= self.height:
            self.lives -= 1
            if self.lives < 0:
                self.canvas.delete(self.text) if hasattr(self, 'text') else None
                self.text = self.draw_text(400, 300, f'Game Over! Final Score: {self.score}. Press Space to restart')  # x ditingkatkan
                self.canvas.bind('<space>', lambda _: self.restart_game())
            else:
                self.after(1000, self.setup_game)
        else:
            self.ball.update()
            self.after(50, self.game_loop)

    def next_level(self):
        self.canvas.unbind('<space>')
        self.canvas.delete(self.text)
        self.create_level()
        self.setup_game()

    def restart_game(self):
        self.canvas.unbind('<space>')
        self.lives = 3
        self.score = 0
        self.level = 1
        for brick in self.bricks:
            brick.delete()
        self.bricks = []
        for power_up in self.power_ups:
            power_up.delete()
        self.power_ups = []
        self.create_level()
        self.canvas.delete(self.text)
        self.setup_game()

    def check_collisions(self):
        ball_coords = self.ball.get_position()
        items = self.canvas.find_overlapping(*ball_coords)
        objects = [self.items[x] for x in items if x in self.items]
        self.ball.collide(objects)

        # Check paddle collision with power-ups
        paddle_coords = self.paddle.get_position()
        for power_up in self.power_ups[:]:
            pu_coords = power_up.get_position()
            if (paddle_coords[0] < pu_coords[2] and paddle_coords[2] > pu_coords[0] and
                paddle_coords[1] < pu_coords[3] and paddle_coords[3] > pu_coords[1]):
                self.apply_power_up(power_up)
                power_up.delete()
                self.power_ups.remove(power_up)

    def update_power_ups(self):
        for power_up in self.power_ups[:]:
            power_up.update()
            if power_up.get_position()[3] >= self.height:
                power_up.delete()
                self.power_ups.remove(power_up)

    def apply_power_up(self, power_up):
        if power_up.type == 'extra_life':
            self.lives += 1
        elif power_up.type == 'larger_paddle':
            self.paddle.width += 25  # Ditingkatkan dari 15 ke 25
            self.canvas.coords(self.paddle.item,
                               self.paddle.get_position()[0] - 12.5,
                               self.paddle.get_position()[1],
                               self.paddle.get_position()[2] + 12.5,
                               self.paddle.get_position()[3])
        elif power_up.type == 'faster_ball':
            self.ball.speed += 1
        self.score += 50
        self.update_hud()

if __name__ == '__main__':
    root = tk.Tk()
    root.title('Break those Bricks! - Upgraded')
    game = Game(root)
    game.mainloop()
