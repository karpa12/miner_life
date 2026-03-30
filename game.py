import pygame
import random
import sys
from settings import WIDTH, HEIGHT

pygame.init()

screen = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Dwarf Miner")
clock = pygame.time.Clock()
FPS = 60

WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
SKY_BLUE = (135, 206, 235)
DIRT_BROWN = (139, 69, 19)
STONE_GRAY = (105, 105, 105)
GOLD_YELLOW = (218, 165, 32)
COAL_COLOR = (40, 40, 40)
IRON_COLOR = (169, 169, 169)
PLAYER_COLOR = (255, 100, 100)
UI_BG = (50, 50, 50)

font = pygame.font.SysFont("Arial", 24, bold=True)
small_font = pygame.font.SysFont("Arial", 18)

CEILING_Y = 150
GROUND_Y = HEIGHT - 150
PLAYER_H = 140

TILE_WIDTH = 160
TILE_HEIGHT = GROUND_Y - CEILING_Y
TILE_SIZE = 80

MINES_DATA = {
    1: {"name": "Вугільна шахта", "block_hp": 4, "color": DIRT_BROWN, "ore": "coal", "drop_chance": 1},
    2: {"name": "Залізна шахта", "block_hp": 8, "color": STONE_GRAY, "ore": "iron", "drop_chance": 1},
    3: {"name": "Золота шахта", "block_hp": 16, "color": GOLD_YELLOW, "ore": "gold", "drop_chance": 1}
}

PRICES = {"coal": 1, "iron": 5, "gold": 20}
UPGRADE_COSTS = {"pickaxe_2": 50, "pickaxe_3": 200, "mine_2": 100, "mine_3": 400}


class Player:
    def __init__(self):
        self.rect = pygame.Rect(100, GROUND_Y - PLAYER_H, 80, PLAYER_H)
        self.speed = 5
        self.inventory = {"coal": 0, "iron": 0, "gold": 100}
        self.coins = 0
        self.pickaxe_level = 1
        self.unlocked_mines = [1]
        self.current_mine = 1
        self.player_img = pygame.transform.scale(pygame.image.load('assets/sprites/player.png'), (40, PLAYER_H))

    def move(self, keys, blocks):
        old_x = self.rect.x
        if keys[pygame.K_a]: self.rect.x -= self.speed
        if keys[pygame.K_d]: self.rect.x += self.speed

        for block in blocks:
            if self.rect.colliderect(block.rect):
                self.rect.x = old_x

    def draw(self, screen, camera_x=0):
        draw_pos = self.rect.copy()
        draw_pos.x -= camera_x
        screen.blit(self.player_img, draw_pos)


class Block:
    def __init__(self, x, y, hp, color, ore_type, drop_chance):
        self.rect = pygame.Rect(x, y, TILE_WIDTH, TILE_HEIGHT)
        self.hp = hp
        self.color = color
        self.ore_type = ore_type
        self.drop_chance = drop_chance


class Ore:
    def __init__(self, x, y, ore_type):
        self.rect = pygame.Rect(x + 10, y + 10, 20, 20)
        self.type = ore_type
        if ore_type == "coal":
            self.color = COAL_COLOR
        elif ore_type == "iron":
            self.color = IRON_COLOR
        elif ore_type == "gold":
            self.color = GOLD_YELLOW


class Button:
    def __init__(self, x, y, w, h, text, action_value):
        self.rect = pygame.Rect(x, y, w, h)
        self.text = text
        self.action_value = action_value
        self.color = (100, 100, 200)

    def draw(self, surface):
        mouse_pos = pygame.mouse.get_pos()
        color = (130, 130, 230) if self.rect.collidepoint(mouse_pos) else self.color
        pygame.draw.rect(surface, color, self.rect, border_radius=5)
        pygame.draw.rect(surface, WHITE, self.rect, 2, border_radius=5)
        text_surf = font.render(self.text, True, WHITE)
        surface.blit(text_surf, (self.rect.x + (self.rect.width - text_surf.get_width()) // 2,
                                 self.rect.y + (self.rect.height - text_surf.get_height()) // 2))

state = "HUB"
player = Player()
camera_x = 0
blocks = []
ores = []
buttons = []

bg_img = pygame.transform.scale(pygame.image.load('assets/sprites/tunnel.png'), (WIDTH, HEIGHT))
block_img = pygame.transform.scale(pygame.image.load('assets/sprites/block.png'), (TILE_WIDTH, TILE_HEIGHT))


def generate_mine(mine_level):
    global blocks, ores, camera_x
    blocks.clear()
    ores.clear()
    camera_x = 0
    player.rect.x = 100
    data = MINES_DATA[mine_level]
    for col in range(5, 55):
        x = col * TILE_WIDTH
        y = CEILING_Y
        blocks.append(Block(x, y, data["block_hp"], data["color"], data["ore"], data["drop_chance"]))


def init_hub_buttons():
    global buttons
    buttons.clear()
    buttons.append(Button(50, 150, 250, 50, "Продати всю руду", "sell"))
    buttons.append(Button(50, 250, 250, 50, "Увійти: Шахта 1", "mine_1"))
    if 2 in player.unlocked_mines:
        buttons.append(Button(50, 320, 250, 50, "Увійти: Шахта 2", "mine_2"))
    else:
        buttons.append(Button(50, 320, 250, 50, f"Купити Шахту 2 ({UPGRADE_COSTS['mine_2']} м)", "buy_mine_2"))

    if player.pickaxe_level < 3:
        cost = UPGRADE_COSTS[f"pickaxe_{player.pickaxe_level + 1}"]
        buttons.append(
            Button(400, 150, 300, 50, f"Кирка: Рівень {player.pickaxe_level + 1} ({cost} м)", "upgrade_pickaxe"))


init_hub_buttons()
running = True

while running:
    mouse_pos = pygame.mouse.get_pos()

    for event in pygame.event.get():
        if event.type == pygame.QUIT:
            running = False

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if state == "HUB":
                for btn in buttons:
                    if btn.rect.collidepoint(mouse_pos):
                        if btn.action_value == "sell":
                            for ore, amount in player.inventory.items():
                                player.coins += amount * PRICES[ore]
                                player.inventory[ore] = 0
                        elif btn.action_value.startswith("mine_"):
                            level = int(btn.action_value.split("_")[1])
                            player.current_mine = level
                            generate_mine(level)
                            state = "MINE"
                        elif btn.action_value == "upgrade_pickaxe":
                            next_lvl = player.pickaxe_level + 1
                            if player.coins >= UPGRADE_COSTS[f"pickaxe_{next_lvl}"]:
                                player.coins -= UPGRADE_COSTS[f"pickaxe_{next_lvl}"]
                                player.pickaxe_level = next_lvl
                                init_hub_buttons()

            elif state == "MINE":
                real_mouse_x = mouse_pos[0] + camera_x
                real_mouse_y = mouse_pos[1]
                for block in blocks[:]:
                    if block.rect.collidepoint(real_mouse_x, real_mouse_y):
                        dist = ((block.rect.centerx - player.rect.centerx) ** 2 + (
                                block.rect.centery - player.rect.centery) ** 2) ** 0.5
                        if dist < 200:  # Радіус дії кирки збільшено через великі блоки
                            block.hp -= player.pickaxe_level
                            if block.hp <= 0:
                                blocks.remove(block)
                                if random.random() < block.drop_chance:
                                    ores.append(Ore(block.rect.centerx, block.rect.centery, block.ore_type))
                            break

    if state == "HUB":
        screen.fill(UI_BG)
        title = font.render("Головний Хаб (Місто)", True, WHITE)
        screen.blit(title, (WIDTH // 2 - title.get_width() // 2, 30))
        for btn in buttons:
            btn.draw(screen)

    elif state == "MINE":
        screen.blit(bg_img, (0, 0))

        keys = pygame.key.get_pressed()
        player.move(keys, blocks)

        if player.rect.x < 0:
            state = "HUB"
            player.rect.x = 100
            init_hub_buttons()

        camera_x = max(0, player.rect.x - WIDTH // 3)

        for ore in ores[:]:
            if player.rect.colliderect(ore.rect):
                player.inventory[ore.type] += 1
                ores.remove(ore)
            elif ore.rect.bottom < GROUND_Y:
                ore.rect.y += 5

        pygame.draw.rect(screen, (30, 20, 10), (0, 0, WIDTH, CEILING_Y))

        pygame.draw.rect(screen, (40, 30, 20), (0, GROUND_Y, WIDTH, HEIGHT - GROUND_Y))

        for block in blocks:
            if -TILE_WIDTH < block.rect.x - camera_x < WIDTH:
                d_rect = block.rect.copy()
                d_rect.x -= camera_x

                pygame.draw.rect(screen, block.color, d_rect)
                screen.blit(block_img, d_rect)
                pygame.draw.rect(screen, BLACK, d_rect, 1)

        for ore in ores:
            if -20 < ore.rect.x - camera_x < WIDTH:
                d_rect = ore.rect.copy()
                d_rect.x -= camera_x
                pygame.draw.circle(screen, ore.color, d_rect.center, 10)

        if player.rect.x < 300:
            exit_text = font.render("<-- Вихід в Хаб", True, WHITE)
            screen.blit(exit_text, (20 - camera_x, GROUND_Y + 10))

        player.draw(screen, camera_x)

    money_text = font.render(f"Монети: {player.coins}", True, GOLD_YELLOW)
    screen.blit(money_text, (20, 20))

    inv_y = 20
    for item, amount in player.inventory.items():
        txt = small_font.render(f"{item.capitalize()}: {amount}", True, WHITE)
        screen.blit(txt, (WIDTH - 150, inv_y))
        inv_y += 25

    pygame.display.flip()
    clock.tick(FPS)

pygame.quit()