import pygame
import random


class MovingObject:
    def __init__(self, x: int, y: int, speed: float):
        self.x = x
        self.y = y
        self.speed = speed


class FallingObject(MovingObject):
    def __init__(self, x: int, y: int, speed: float):
        super().__init__(x, y, speed)

    def fall(self):
        self.y += self.speed


class Monster(FallingObject):
    pass


class Coin(FallingObject):
    pass


class Robot(MovingObject):
    def __init__(self, x: int, y: int):
        super().__init__(x, y, 3)
        self.to_left = False
        self.to_right = False

    def move_left(self):
        self.x -= self.speed

    def move_right(self):
        self.x += self.speed


class CoinRain:
    BG_COLOR = (40, 40, 55)
    TEXT_COLOR = (255, 90, 90)

    INITIAL_COIN_RARITY = 200
    RARITY_DECREASE_COIN = 5
    MIN_COIN_RARITY = 100

    INITIAL_MONSTER_RARITY = 200
    RARITY_DECREASE_MONSTER = 10
    MIN_MONSTER_RARITY = 50

    MIN_FALL_SPEED = 1

    def __init__(self):
        pygame.init()
        self.width, self.height = 640, 480
        self.window = pygame.display.set_mode((self.width, self.height))

        self.load_images()

        self.game_font = pygame.font.SysFont(None, 24)

        self.new_game()
        self.main_loop()

    def load_images(self):
        self.robot_img = pygame.image.load("./images/robot.png")
        self.robot_width = self.robot_img.get_width()
        self.robot_height = self.robot_img.get_height()

        self.coin_img = pygame.image.load("./images/coin.png")
        self.coin_width = self.coin_img.get_width()
        self.coin_height = self.coin_img.get_height()

        self.monster_img = pygame.image.load("./images/monster.png")
        self.monster_width = self.monster_img.get_width()
        self.monster_height = self.monster_img.get_height()

    def new_game(self):
        robot_x = (self.width - self.robot_width) // 2
        robot_y = self.height - self.robot_height
        self.robot = Robot(robot_x, robot_y)

        self.coins = []
        self.monsters = []
        self.coin_rarity = CoinRain.INITIAL_COIN_RARITY
        self.monster_rarity = CoinRain.INITIAL_MONSTER_RARITY
        self.min_fall_speed = CoinRain.MIN_FALL_SPEED
        self.max_fall_speed = CoinRain.MIN_FALL_SPEED
        self.score = 0
        self.game_over = False

    def main_loop(self):
        clock = pygame.time.Clock()
        self.running = True
        while self.running:
            self.handle_events()
            self.move_objects()
            self.handle_collisions()
            self.spawn_objects()
            self.draw_window()
            clock.tick(60)
        pygame.quit()

    def handle_events(self):
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                self.running = False

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LEFT:
                    self.robot.to_left = True
                if event.key == pygame.K_RIGHT:
                    self.robot.to_right = True
                if event.key == pygame.K_ESCAPE:
                    self.running = False
                if event.key == pygame.K_F2:
                    self.new_game()

            if event.type == pygame.KEYUP:
                if event.key == pygame.K_LEFT:
                    self.robot.to_left = False
                if event.key == pygame.K_RIGHT:
                    self.robot.to_right = False

    def move_objects(self):
        if self.game_over:
            return

        if self.robot.to_left and self.robot.x > 0:
            self.robot.move_left()
        if self.robot.to_right and self.robot.x < self.width - self.robot_width:
            self.robot.move_right()

        for coin in self.coins[:]:
            coin.fall()
            if coin.y >= self.height:
                self.coins.remove(coin)

        for monster in self.monsters[:]:
            monster.fall()
            if monster.y >= self.height:
                self.monsters.remove(monster)

    def handle_collisions(self):
        if self.game_over:
            return

        for coin in self.coins[:]:
            if self.check_collision(coin, self.coin_width, self.coin_height):
                self.score += 1
                self.coins.remove(coin)
                self.increase_difficulty()
        for monster in self.monsters[:]:
            if self.check_collision(monster, self.monster_width, self.monster_height):
                self.game_over = True
                return

    def increase_difficulty(self):
        if self.coin_rarity > CoinRain.MIN_COIN_RARITY:
            self.coin_rarity -= CoinRain.RARITY_DECREASE_COIN
        if self.monster_rarity > CoinRain.MIN_MONSTER_RARITY:
            self.monster_rarity -= CoinRain.RARITY_DECREASE_MONSTER

        if self.score in [5, 10, 15, 20]:
            self.max_fall_speed += 0.5

    def check_collision(self, object: FallingObject, width: int, height: int):
        robot_rect = pygame.Rect(
            self.robot.x,
            self.robot.y,
            self.robot_width,
            self.robot_height,
        )
        object_rect = pygame.Rect(object.x, object.y, width, height)
        return robot_rect.colliderect(object_rect)

    def spawn_objects(self):
        if self.game_over:
            return

        if random.randrange(self.coin_rarity) == 0:
            max_x = self.width - self.coin_width
            x = random.randint(0, max_x)
            y = -self.coin_height
            coin = Coin(x, y, random.uniform(self.min_fall_speed, self.max_fall_speed))
            self.coins.append(coin)

        if random.randrange(self.monster_rarity) == 0:
            max_x = self.width - self.monster_width
            x = random.randint(0, max_x)
            y = -self.monster_height
            monster = Monster(
                x, y, random.uniform(self.min_fall_speed, self.max_fall_speed)
            )
            self.monsters.append(monster)

    def draw_window(self):
        self.window.fill(CoinRain.BG_COLOR)

        self.window.blit(self.robot_img, (self.robot.x, self.robot.y))

        for coin in self.coins:
            self.window.blit(self.coin_img, (coin.x, coin.y))
        for monster in self.monsters:
            self.window.blit(self.monster_img, (monster.x, monster.y))

        game_text = self.game_font.render(
            f"Score: {self.score}", True, CoinRain.TEXT_COLOR
        )
        self.window.blit(game_text, (self.width - game_text.get_width() - 20, 10))

        game_text = self.game_font.render("ESC = Exit", True, CoinRain.TEXT_COLOR)
        self.window.blit(game_text, (self.width - game_text.get_width() - 20, 50))
        game_text = self.game_font.render("F2 = New Game", True, CoinRain.TEXT_COLOR)
        self.window.blit(game_text, (self.width - game_text.get_width() - 20, 80))

        if self.game_over:
            game_text = self.game_font.render(
                f"Game Over. Your Score: {self.score}",
                True,
                CoinRain.TEXT_COLOR,
            )
            self.window.blit(
                game_text,
                (
                    (self.width - game_text.get_width()) // 2,
                    (self.height - game_text.get_height()) // 2,
                ),
            )

        pygame.display.flip()


if __name__ == "__main__":
    CoinRain()
