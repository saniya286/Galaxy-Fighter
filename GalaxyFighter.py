import pygame
import os
import math
pygame.font.init()
pygame.mixer.init()

#Window Setup
WIDTH, HEIGHT = 1200, 600
WIN = pygame.display.set_mode((WIDTH, HEIGHT))
pygame.display.set_caption("Galaxy Fighter")

#Colors
WHITE = (255, 255, 255)
BLACK = (0, 0, 0)
RED = (255, 0, 0)
YELLOW = (255, 255, 0)
GRAY = (100, 100, 100)
DARK_BLUE = (20, 50, 100)
CYAN = (0, 255, 255)
NEON_GREEN = (57, 255, 20)
PURPLE = (138, 43, 226)
SILVER = (192, 192, 192)
ORANGE = (255, 165, 0)

#Game Settings
BORDER = pygame.Rect(WIDTH//2 - 5, 0, 10, HEIGHT)

BULLET_HIT_SOUND = pygame.mixer.Sound('Assets/Grenade+1.mp3')
BULLET_FIRE_SOUND = pygame.mixer.Sound('Assets/Gun+Silencer.mp3')

#Player Data Storage
import json
from datetime import datetime

PLAYER_DATA_FILE = 'player_data.json'

def load_player_data():
    """Load player data from JSON file"""
    try:
        with open(PLAYER_DATA_FILE, 'r') as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return {}

def save_player_data(data):
    """Save player data to JSON file"""
    try:
        with open(PLAYER_DATA_FILE, 'w') as f:
            json.dump(data, f, indent=4)
    except Exception as e:
        print(f"Error saving player data: {e}")

def calculate_score(level, hits_dealt, hits_taken, time_survived):
    """Calculate player score based on performance"""
    base_score = level * 100
    hit_bonus = hits_dealt * 50
    survival_bonus = int(time_survived / 10) * 20
    hit_penalty = hits_taken * 10
    
    total_score = max(0, base_score + hit_bonus + survival_bonus - hit_penalty)
    return total_score

def update_player_stats(player_name, level, score, won, hits_dealt, hits_taken, time_survived):
    """Update player statistics"""
    data = load_player_data()
    
    if player_name not in data:
        data[player_name] = {
            'games_played': 0,
            'games_won': 0,
            'total_score': 0,
            'highest_score': 0,
            'highest_level': 0,
            'total_hits_dealt': 0,
            'total_hits_taken': 0,
            'total_time_played': 0,
            'last_played': None
        }
    
    player_stats = data[player_name]
    player_stats['games_played'] += 1
    if won:
        player_stats['games_won'] += 1
    player_stats['total_score'] += score
    player_stats['highest_score'] = max(player_stats['highest_score'], score)
    player_stats['highest_level'] = max(player_stats['highest_level'], level)
    player_stats['total_hits_dealt'] += hits_dealt
    player_stats['total_hits_taken'] += hits_taken
    player_stats['total_time_played'] += time_survived
    player_stats['last_played'] = datetime.now().isoformat()
    
    save_player_data(data)
    return data

def get_top_players(limit=3):
    """Get top players by highest score"""
    data = load_player_data()
    sorted_players = sorted(data.items(), key=lambda x: x[1]['highest_score'], reverse=True)
    return sorted_players[:limit]

# Try to load futuristic fonts, fallback to system fonts 
try:
    HEALTH_FONT = pygame.font.Font('Assets/futura.ttf', 35)
except:
    HEALTH_FONT = pygame.font.SysFont('arial', 35, bold=True)

try:
    WINNER_FONT = pygame.font.Font('Assets/orbitron.ttf', 70)
except:
    WINNER_FONT = pygame.font.SysFont('impact', 70)

try:
    BUTTON_FONT = pygame.font.Font('Assets/digital.ttf', 24)
except:
    BUTTON_FONT = pygame.font.SysFont('courier', 24, bold=True)

try:
    INPUT_FONT = pygame.font.Font('Assets/future.ttf', 30)
except:
    INPUT_FONT = pygame.font.SysFont('consolas', 30)

try:
    TITLE_FONT = pygame.font.Font('Assets/space.ttf', 90)
except:
    TITLE_FONT = pygame.font.SysFont('impact', 90)

FPS = 60
VEL = 5
BULLET_VEL = 12
MAX_BULLETS = 3
SPACESHIP_WIDTH, SPACESHIP_HEIGHT = 65, 60

#Events
YELLOW_HIT = pygame.USEREVENT + 1
RED_HIT = pygame.USEREVENT + 2

#Load Assets
YELLOW_SPACESHIP_IMAGE = pygame.image.load(os.path.join('Assets', 'spaceship_yellow.png'))
YELLOW_SPACESHIP = pygame.transform.rotate(
    pygame.transform.scale(YELLOW_SPACESHIP_IMAGE, (SPACESHIP_WIDTH, SPACESHIP_HEIGHT)), 90)

RED_SPACESHIP_IMAGE = pygame.image.load(os.path.join('Assets', 'spaceship_red.png'))
RED_SPACESHIP = pygame.transform.rotate(
    pygame.transform.scale(RED_SPACESHIP_IMAGE, (SPACESHIP_WIDTH, SPACESHIP_HEIGHT)), 270)

SPACE = pygame.transform.scale(pygame.image.load(os.path.join('Assets', 'space2.png')), (WIDTH, HEIGHT))


#ENHANCED UI FUNCTIONS

def draw_hexagon_button(surface, x, y, w, h, color, border_color, thickness=3):
    """Draw a hexagonal button shape"""
    center_x, center_y = x + w // 2, y + h // 2
    # Create a hexagon 
    offset_x = w * 0.25  # Side offset
    offset_y = h * 0.5   # Height offset
    
    points = [
        (center_x - offset_x, y),           # Top left
        (center_x + offset_x, y),           # Top right  
        (x + w, center_y),                  # Right
        (center_x + offset_x, y + h),       # Bottom right
        (center_x - offset_x, y + h),       # Bottom left
        (x, center_y)                       # Left
    ]
    pygame.draw.polygon(surface, color, points)
    pygame.draw.polygon(surface, border_color, points, thickness)
    return pygame.Rect(x, y, w, h)  # Return collision rect

def draw_diamond_button(surface, x, y, w, h, color, border_color, thickness=3):
    """Draw a diamond-shaped button"""
    center_x, center_y = x + w // 2, y + h // 2
    points = [
        (center_x, y),
        (x + w, center_y),
        (center_x, y + h),
        (x, center_y)
    ]
    pygame.draw.polygon(surface, color, points)
    pygame.draw.polygon(surface, border_color, points, thickness)
    return pygame.Rect(x, y, w, h)

def draw_rounded_rect_button(surface, x, y, w, h, color, border_color, radius=15, thickness=3):
    """Draw a rounded rectangle button with glow effect"""
    # Create glow effect
    for i in range(5, 0, -1):
        glow_color = (min(255, border_color[0] + i * 10), 
                     min(255, border_color[1] + i * 10), 
                     min(255, border_color[2] + i * 10))
        pygame.draw.rect(surface, (*glow_color, 20), 
                        (x - i, y - i, w + i * 2, h + i * 2), 
                        border_radius=radius + i)
    
    # Main button
    pygame.draw.rect(surface, color, (x, y, w, h), border_radius=radius)
    pygame.draw.rect(surface, border_color, (x, y, w, h), thickness, border_radius=radius)
    return pygame.Rect(x, y, w, h)

def draw_text_with_glow(surface, text, font, x, y, text_color, glow_color, glow_size=2):
    """Draw text with a glowing effect"""
    # Draw glow layers
    for dx in range(-glow_size, glow_size + 1):
        for dy in range(-glow_size, glow_size + 1):
            if dx != 0 or dy != 0:
                glow_surface = font.render(text, True, glow_color)
                surface.blit(glow_surface, (x + dx, y + dy))
    
    # Draw main text
    text_surface = font.render(text, True, text_color)
    surface.blit(text_surface, (x, y))
    return text_surface.get_rect(topleft=(x, y))

def draw_enhanced_button(text, x, y, w, h, color, hover_color, border_color, button_type="hexagon", action=None, events=None):
    """Enhanced button drawing with different shapes and effects"""
    mouse = pygame.mouse.get_pos()
    button_rect = pygame.Rect(x, y, w, h)
    
    # Check hover state
    is_hovered = button_rect.collidepoint(mouse)
    current_color = hover_color if is_hovered else color
    
    # Draw button shape based on type
    if button_type == "hexagon":
        collision_rect = draw_hexagon_button(WIN, x, y, w, h, current_color, border_color)
    elif button_type == "diamond":
        collision_rect = draw_diamond_button(WIN, x, y, w, h, current_color, border_color)
    else:  # rounded rectangle
        collision_rect = draw_rounded_rect_button(WIN, x, y, w, h, current_color, border_color)
    
    # Add pulsing effect for hovered buttons
    if is_hovered:
        pulse = abs(math.sin(pygame.time.get_ticks() * 0.005)) * 0.3 + 0.7
        pulse_color = (int(border_color[0] * pulse), 
                      int(border_color[1] * pulse), 
                      int(border_color[2] * pulse))
        
        if button_type == "hexagon":
            draw_hexagon_button(WIN, x-2, y-2, w+4, h+4, (0,0,0,0), pulse_color, 2)
        elif button_type == "diamond":
            draw_diamond_button(WIN, x-2, y-2, w+4, h+4, (0,0,0,0), pulse_color, 2)
        else:
            draw_rounded_rect_button(WIN, x-2, y-2, w+4, h+4, (0,0,0,0), pulse_color, 18, 2)
    
    # Calculate text size and position it properly within the button bounds
    text_surface = BUTTON_FONT.render(text, True, WHITE)
    text_width = text_surface.get_width()
    text_height = text_surface.get_height()
    
    # Center the text properly for all button types
    text_x = x + (w - text_width) // 2
    text_y = y + (h - text_height) // 2
    
    # Draw text with glow effect
    if is_hovered:
        draw_text_with_glow(WIN, text, BUTTON_FONT, text_x, text_y, WHITE, border_color, 1)
    else:
        WIN.blit(text_surface, (text_x, text_y))
    
    # Handle clicks
    if events:
        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if collision_rect.collidepoint(event.pos) and action:
                    pygame.time.delay(120)
                    return action
    return None


#GAMEPLAY FUNCTIONS

def draw_window(red, yellow, red_bullets, yellow_bullets, red_health, yellow_health, level, game_time, player1_hits, player2_hits):
    WIN.blit(SPACE, (0, 0))
    pygame.draw.rect(WIN, BLACK, BORDER)

    # Enhanced HUD with glow effects
    draw_text_with_glow(WIN, f"Health: {red_health}", HEALTH_FONT, 
                       WIDTH - 200, 10, WHITE, RED, 1)
    draw_text_with_glow(WIN, f"Health: {yellow_health}", HEALTH_FONT, 
                       10, 10, WHITE, YELLOW, 1)
    draw_text_with_glow(WIN, f"LEVEL {level}", HEALTH_FONT, 
                       WIDTH//2 - 60, 10, WHITE, CYAN, 1)
    
    # Display game time and hits
    draw_text_with_glow(WIN, f"Time: {int(game_time)}s", HEALTH_FONT, 
                       10, HEIGHT - 40, WHITE, SILVER, 1)
    draw_text_with_glow(WIN, f"Hits: {player1_hits}", HEALTH_FONT, 
                       10, 50, WHITE, YELLOW, 1)
    draw_text_with_glow(WIN, f"Hits: {player2_hits}", HEALTH_FONT, 
                       WIDTH - 150, 50, WHITE, RED, 1)

    WIN.blit(YELLOW_SPACESHIP, (yellow.x, yellow.y))
    WIN.blit(RED_SPACESHIP, (red.x, red.y))

    for bullet in red_bullets:
        pygame.draw.rect(WIN, RED, bullet)
    for bullet in yellow_bullets:
        pygame.draw.rect(WIN, YELLOW, bullet)

    pygame.display.update()


def yellow_handle_movement(keys_pressed, yellow):
    if keys_pressed[pygame.K_a] and yellow.x - VEL > 0:
        yellow.x -= VEL
    if keys_pressed[pygame.K_d] and yellow.x + VEL + yellow.width < BORDER.x:
        yellow.x += VEL
    if keys_pressed[pygame.K_w] and yellow.y - VEL > 0:
        yellow.y -= VEL
    if keys_pressed[pygame.K_s] and yellow.y + VEL + yellow.height < HEIGHT - 15:
        yellow.y += VEL


def red_handle_movement(keys_pressed, red):
    if keys_pressed[pygame.K_LEFT] and red.x - VEL > BORDER.x + BORDER.width:
        red.x -= VEL
    if keys_pressed[pygame.K_RIGHT] and red.x + VEL + red.width < WIDTH:
        red.x += VEL
    if keys_pressed[pygame.K_UP] and red.y - VEL > 0:
        red.y -= VEL
    if keys_pressed[pygame.K_DOWN] and red.y + VEL + red.height < HEIGHT - 15:
        red.y += VEL


def handle_bullets(yellow_bullets, red_bullets, yellow, red, bullet_vel):
    for bullet in yellow_bullets[:]:
        bullet.x += bullet_vel
        if red.colliderect(bullet):
            pygame.event.post(pygame.event.Event(RED_HIT))
            yellow_bullets.remove(bullet)
        elif bullet.x > WIDTH:
            yellow_bullets.remove(bullet)

    for bullet in red_bullets[:]:
        bullet.x -= bullet_vel
        if yellow.colliderect(bullet):
            pygame.event.post(pygame.event.Event(YELLOW_HIT))
            red_bullets.remove(bullet)
        elif bullet.x < 0:
            red_bullets.remove(bullet)


def show_level(level):
    WIN.blit(SPACE, (0, 0))
    draw_text_with_glow(WIN, f"LEVEL {level}", WINNER_FONT, 
                       WIDTH//2 - 150, HEIGHT//2 - 50, WHITE, CYAN, 3)
    pygame.display.update()
    pygame.time.delay(500)


def game_over_screen(winner_text, winner_color, level, player1, player2, player1_score, player2_score, player1_stats, player2_stats):
    """Enhanced game over screen with scores and statistics"""
    while True:
        WIN.blit(SPACE, (0, 0))

        # Game Over Title
        draw_text_with_glow(WIN, "GAME OVER", WINNER_FONT, 
                           WIDTH//2 - 180, 30, WHITE, RED, 2)
        
        # Winner announcement
        draw_text_with_glow(WIN, winner_text, WINNER_FONT, 
                           WIDTH//2 - 200, 90, winner_color, WHITE, 2)

        # Player scores and stats
        y_offset = 160
        draw_text_with_glow(WIN, f"{player1} Score: {player1_score}", HEALTH_FONT, 
                           50, y_offset, YELLOW, WHITE, 1)
        draw_text_with_glow(WIN, f"{player2} Score: {player2_score}", HEALTH_FONT, 
                           WIDTH - 300, y_offset, RED, WHITE, 1)
        
        # Detailed stats
        stats_y = y_offset + 50
        draw_text_with_glow(WIN, f"Hits Dealt: {player1_stats['hits_dealt']}", INPUT_FONT, 
                           50, stats_y, WHITE, YELLOW, 1)
        draw_text_with_glow(WIN, f"Hits Taken: {player1_stats['hits_taken']}", INPUT_FONT, 
                           50, stats_y + 30, WHITE, YELLOW, 1)
        draw_text_with_glow(WIN, f"Time: {player1_stats['time_survived']:.1f}s", INPUT_FONT, 
                           50, stats_y + 60, WHITE, YELLOW, 1)
        
        draw_text_with_glow(WIN, f"Hits Dealt: {player2_stats['hits_dealt']}", INPUT_FONT, 
                           WIDTH - 250, stats_y, WHITE, RED, 1)
        draw_text_with_glow(WIN, f"Hits Taken: {player2_stats['hits_taken']}", INPUT_FONT, 
                           WIDTH - 250, stats_y + 30, WHITE, RED, 1)
        draw_text_with_glow(WIN, f"Time: {player2_stats['time_survived']:.1f}s", INPUT_FONT, 
                           WIDTH - 250, stats_y + 60, WHITE, RED, 1)

        events = pygame.event.get()
        for event in events:
            if event.type == pygame.QUIT:
                pygame.quit()
                return None

        # Fixed button layout with proper sizing and spacing
        button_y = HEIGHT - 70
        button_height = 50
        
        if level < 5:
            # For levels 1-4: show 4 buttons with equal sizing and proper spacing
            button_width = 140
            gap = 20
            total_width = (button_width * 4) + (gap * 3)
            start_x = (WIDTH - total_width) // 2
            
            # LEADERBOARD button
            action = draw_enhanced_button("LEADERBOARD", start_x, button_y, button_width, button_height, 
                                         DARK_BLUE, PURPLE, CYAN, "rounded", "leaderboard", events)
            if action == "leaderboard":
                show_leaderboard()

            # BACK button
            back_x = start_x + button_width + gap
            action = draw_enhanced_button("BACK", back_x, button_y, button_width, button_height, 
                                         DARK_BLUE, PURPLE, CYAN, "rounded", "back", events)
            if action == "back":
                return "main_menu"

            # REPLAY button
            replay_x = back_x + button_width + gap
            action = draw_enhanced_button("REPLAY", replay_x, button_y, button_width, button_height, 
                                         DARK_BLUE, PURPLE, ORANGE, "rounded", "replay", events)
            if action == "replay":
                return "replay"

            # NEXT button
            next_x = replay_x + button_width + gap
            action = draw_enhanced_button("NEXT", next_x, button_y, button_width, button_height, 
                                         DARK_BLUE, PURPLE, NEON_GREEN, "rounded", "next", events)
            if action == "next":
                return "next"
        else:
            # For level 5: show 3 buttons with equal sizing and proper spacing
            button_width = 160
            gap = 30
            total_width = (button_width * 3) + (gap * 2)
            start_x = (WIDTH - total_width) // 2
            
            # LEADERBOARD button
            action = draw_enhanced_button("LEADERBOARD", start_x, button_y, button_width, button_height, 
                                         DARK_BLUE, PURPLE, CYAN, "rounded", "leaderboard", events)
            if action == "leaderboard":
                show_leaderboard()

            # REPLAY button
            replay_x = start_x + button_width + gap
            action = draw_enhanced_button("REPLAY", replay_x, button_y, button_width, button_height, 
                                         DARK_BLUE, PURPLE, ORANGE, "rounded", "replay", events)
            if action == "replay":
                return "replay"

            # MAIN MENU button
            main_menu_x = replay_x + button_width + gap
            action = draw_enhanced_button("MAIN MENU", main_menu_x, button_y, button_width, button_height, 
                                         DARK_BLUE, PURPLE, NEON_GREEN, "rounded", "main_menu", events)
            if action == "main_menu":
                return "main_menu"

        pygame.display.update()


def show_leaderboard():
    """Display the leaderboard with top players"""
    while True:
        WIN.blit(SPACE, (0, 0))
        
        # Title
        draw_text_with_glow(WIN, "LEADERBOARD", WINNER_FONT, 
                           WIDTH//2 - 200, 50, WHITE, CYAN, 2)
        
        # Get top players
        top_players = get_top_players(10)  # Show top 10
        
        if not top_players:
            draw_text_with_glow(WIN, "No players yet!", HEALTH_FONT, 
                               WIDTH//2 - 100, HEIGHT//2, WHITE, SILVER, 1)
        else:
            # Headers with better spacing
            headers_y = 130
            draw_text_with_glow(WIN, "RANK", INPUT_FONT, 50, headers_y, CYAN, WHITE, 1)
            draw_text_with_glow(WIN, "PILOT NAME", INPUT_FONT, 150, headers_y, CYAN, WHITE, 1)
            draw_text_with_glow(WIN, "HIGH SCORE", INPUT_FONT, 380, headers_y, CYAN, WHITE, 1)
            draw_text_with_glow(WIN, "WINS", INPUT_FONT, 570, headers_y, CYAN, WHITE, 1)
            draw_text_with_glow(WIN, "GAMES", INPUT_FONT, 680, headers_y, CYAN, WHITE, 1)
            draw_text_with_glow(WIN, "WIN RATE", INPUT_FONT, 810, headers_y, CYAN, WHITE, 1)
            draw_text_with_glow(WIN, "LEVEL", INPUT_FONT, 980, headers_y, CYAN, WHITE, 1)
            
            # Player data with updated spacing
            for i, (player_name, stats) in enumerate(top_players):
                y_pos = headers_y + 40 + (i * 35)
                if y_pos > HEIGHT - 100:  # Don't go off screen
                    break
                    
                rank_color = [NEON_GREEN, YELLOW, ORANGE][i] if i < 3 else WHITE
                win_rate = (stats['games_won'] / stats['games_played'] * 100) if stats['games_played'] > 0 else 0
                
                draw_text_with_glow(WIN, f"{i+1}", INPUT_FONT, 60, y_pos, rank_color, WHITE, 1)
                draw_text_with_glow(WIN, player_name[:12], INPUT_FONT, 150, y_pos, WHITE, SILVER, 1)
                draw_text_with_glow(WIN, str(stats['highest_score']), INPUT_FONT, 400, y_pos, WHITE, SILVER, 1)
                draw_text_with_glow(WIN, str(stats['games_won']), INPUT_FONT, 580, y_pos, WHITE, SILVER, 1)
                draw_text_with_glow(WIN, str(stats['games_played']), INPUT_FONT, 700, y_pos, WHITE, SILVER, 1)
                draw_text_with_glow(WIN, f"{win_rate:.1f}%", INPUT_FONT, 830, y_pos, WHITE, SILVER, 1)
                draw_text_with_glow(WIN, str(stats['highest_level']), INPUT_FONT, 1000, y_pos, WHITE, SILVER, 1)

        events = pygame.event.get()
        for event in events:
            if event.type == pygame.QUIT:
                pygame.quit()
                return
        
        # Back button
        action = draw_enhanced_button("BACK", WIDTH//2 - 100, HEIGHT - 70, 200, 50, 
                                     DARK_BLUE, PURPLE, CYAN, "rounded", "back", events)
        if action == "back":
            return

        pygame.display.update()


def main(level=1, last_winner=None, player1="Yellow", player2="Red"):
    red = pygame.Rect(700, 300, SPACESHIP_WIDTH, SPACESHIP_HEIGHT)
    yellow = pygame.Rect(100, 300, SPACESHIP_WIDTH, SPACESHIP_HEIGHT)

    red_bullets = []
    yellow_bullets = []
    red_health, yellow_health = 10, 10

    # Game statistics tracking
    game_start_time = pygame.time.get_ticks()
    player1_hits_dealt = 0
    player2_hits_dealt = 0
    player1_hits_taken = 0
    player2_hits_taken = 0

    clock = pygame.time.Clock()
    run = True
    # Increase bullet speed more significantly with each level
    bullet_vel = BULLET_VEL + (level - 1) * 3

    show_level(level)

    while run:
        clock.tick(FPS)
        current_time = (pygame.time.get_ticks() - game_start_time) / 1000.0
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                run = False
                pygame.quit()
                return

            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_LCTRL and len(yellow_bullets) < MAX_BULLETS:
                    bullet = pygame.Rect(yellow.x + yellow.width, yellow.y + yellow.height//2 - 2, 10, 5)
                    yellow_bullets.append(bullet)
                    BULLET_FIRE_SOUND.play()

                if event.key == pygame.K_RCTRL and len(red_bullets) < MAX_BULLETS:
                    bullet = pygame.Rect(red.x, red.y + red.height//2 - 2, 10, 5)
                    red_bullets.append(bullet)
                    BULLET_FIRE_SOUND.play()

            if event.type == RED_HIT:
                red_health -= 1
                player1_hits_dealt += 1
                player2_hits_taken += 1
                BULLET_HIT_SOUND.play()

            if event.type == YELLOW_HIT:
                yellow_health -= 1
                player2_hits_dealt += 1
                player1_hits_taken += 1
                BULLET_HIT_SOUND.play()

        # Check for winner and calculate final stats
        if red_health <= 0 or yellow_health <= 0:
            # Calculate final scores
            player1_won = red_health <= 0
            player2_won = yellow_health <= 0
            
            player1_score = calculate_score(level, player1_hits_dealt, player1_hits_taken, current_time)
            player2_score = calculate_score(level, player2_hits_dealt, player2_hits_taken, current_time)
            
            # Add win bonus
            if player1_won:
                player1_score += 500
            if player2_won:
                player2_score += 500
            
            # Prepare stats for display
            player1_stats = {
                'hits_dealt': player1_hits_dealt,
                'hits_taken': player1_hits_taken,
                'time_survived': current_time
            }
            player2_stats = {
                'hits_dealt': player2_hits_dealt,
                'hits_taken': player2_hits_taken,
                'time_survived': current_time
            }
            
            # Update player data
            update_player_stats(player1, level, player1_score, player1_won, 
                              player1_hits_dealt, player1_hits_taken, current_time)
            update_player_stats(player2, level, player2_score, player2_won, 
                              player2_hits_dealt, player2_hits_taken, current_time)
            
            # Determine winner text
            if player1_won:
                winner_text, winner_color = f"{player1} Wins!", YELLOW
            else:
                winner_text, winner_color = f"{player2} Wins!", RED
            
            # Show game over screen
            action = game_over_screen(winner_text, winner_color, level, player1, player2, 
                                    player1_score, player2_score, player1_stats, player2_stats)
            if action == "next" and level < 5:
                main(level + 1, winner_text, player1, player2)
            elif action == "replay":
                main(level, None, player1, player2)
            elif action == "main_menu":
                return "main_menu"
            elif action == "back" or action is None:
                return

        keys_pressed = pygame.key.get_pressed()
        yellow_handle_movement(keys_pressed, yellow)
        red_handle_movement(keys_pressed, red)
        handle_bullets(yellow_bullets, red_bullets, yellow, red, bullet_vel)
        draw_window(red, yellow, red_bullets, yellow_bullets, red_health, yellow_health, 
                   level, current_time, player1_hits_dealt, player2_hits_dealt)


#ENHANCED MENU UI

def draw_button(text, x, y, w, h, color, hover_color, action=None, events=None):
    """Legacy button function - keeping for compatibility"""
    return draw_enhanced_button(text, x, y, w, h, color, hover_color, CYAN, "rounded", action, events)


def enter_names_screen():
    player1, player2 = "", ""
    input_boxes = [pygame.Rect(WIDTH//2 - 150, 200, 300, 50),
                   pygame.Rect(WIDTH//2 - 150, 300, 300, 50)]
    active = [False, False]

    while True:
        WIN.blit(SPACE, (0, 0))
        
        # Enhanced title
        draw_text_with_glow(WIN, "ENTER PILOT NAMES", WINNER_FONT, 
                           WIDTH//2 - 280, 50, WHITE, CYAN, 2)

        events = pygame.event.get()
        for event in events:
            if event.type == pygame.QUIT:
                pygame.quit()
                return "Yellow", "Red"
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for i in range(2):
                    active[i] = input_boxes[i].collidepoint(event.pos)
            if event.type == pygame.KEYDOWN:
                if active[0]:
                    if event.key == pygame.K_BACKSPACE:
                        player1 = player1[:-1]
                    else:
                        player1 += event.unicode
                if active[1]:
                    if event.key == pygame.K_BACKSPACE:
                        player2 = player2[:-1]
                    else:
                        player2 += event.unicode

        # Enhanced input boxes
        for i, box in enumerate(input_boxes):
            border_color = YELLOW if i == 0 else RED
            if active[i]:6
                # Add glow effect for active input
            
            for j in range(3, 0, -1):
                    glow_rect = pygame.Rect(box.x - j, box.y - j, box.w + j*2, box.h + j*2)
                    pygame.draw.rect(WIN, (*border_color, 30), glow_rect, border_radius=10)
                
            pygame.draw.rect(WIN, DARK_BLUE, box, border_radius=10)
            pygame.draw.rect(WIN, border_color if active[i] else SILVER, box, 3, border_radius=10)

            text_value = player1 if i == 0 else player2
            text_surface = INPUT_FONT.render(text_value, True, WHITE)
            WIN.blit(text_surface, (box.x + 15, box.y + 12))

        # Enhanced labels
        draw_text_with_glow(WIN, "PILOT 1:", INPUT_FONT, WIDTH//2 - 50, 160, YELLOW, WHITE, 1)
        draw_text_with_glow(WIN, "PILOT 2:", INPUT_FONT, WIDTH//2 - 50, 260, RED, WHITE, 1)

        action = draw_enhanced_button("CONFIRM", WIDTH//2 - 100, 400, 200, 60,
                                     DARK_BLUE, PURPLE, NEON_GREEN, "hexagon", "confirm", events)
        if action == "confirm":
            return player1 if player1 else "Yellow", player2 if player2 else "Red"

        pygame.display.update()


def level_select_screen(player1, player2):
    while True:
        WIN.blit(SPACE, (0, 0))
        events = pygame.event.get()
        for event in events:
            if event.type == pygame.QUIT:
                pygame.quit()
                return None, player1, player2

        # Enhanced title
        draw_text_with_glow(WIN, "SELECT MISSION", WINNER_FONT, 
                           WIDTH//2 - 250, 80, WHITE, CYAN, 2)

        # Level buttons with different colors
        level_colors = [NEON_GREEN, YELLOW, ORANGE, RED, PURPLE]
        for i in range(1, 6):
            x = WIDTH//2 - 240 + (i-1)*100
            button_type = ["hexagon", "diamond", "rounded", "hexagon", "diamond"][i-1]
            action = draw_enhanced_button(str(i), x, 200, 80, 60, 
                                         DARK_BLUE, level_colors[i-1], level_colors[i-1], 
                                         button_type, i, events)
            if action is not None:
                return action, player1, player2

        # Back button
        action = draw_enhanced_button("BACK", WIDTH//2 - 100, 320, 200, 60, 
                                     DARK_BLUE, PURPLE, CYAN, "rounded", "back", events)
        if action == "back":
            return None, player1, player2

        pygame.display.update()


def main_menu():
    player1, player2 = "Yellow", "Red"
    while True:
        WIN.blit(SPACE, (0, 0))
        events = pygame.event.get()
        for event in events:
            if event.type == pygame.QUIT:
                pygame.quit()
                return

        # Enhanced animated title
        pulse = abs(math.sin(pygame.time.get_ticks() * 0.003)) * 0.3 + 0.7
        title_color = (int(255 * pulse), int(255 * pulse), 255)
        draw_text_with_glow(WIN, "GALAXY FIGHTER", TITLE_FONT, 
                           WIDTH//2 - 300, 50, title_color, CYAN, 3)

        # Enhanced menu buttons with better spacing for 1200x600 screen
        button_width = 280
        button_height = 55
        button_x = WIDTH//2 - button_width//2  # Center horizontally
        vertical_spacing = 70  # Space between buttons
        
        action = draw_enhanced_button("START BATTLE", button_x, 170, button_width, button_height, 
                                     DARK_BLUE, NEON_GREEN, NEON_GREEN, "hexagon", "start", events)
        if action == "start":
            result = main(1, None, player1, player2)
            if result == "main_menu":
                continue  # Stay in main menu

        action = draw_enhanced_button("PILOT NAMES", button_x, 170 + vertical_spacing, button_width, button_height, 
                                     DARK_BLUE, YELLOW, YELLOW, "diamond", "names", events)
        if action == "names":
            player1, player2 = enter_names_screen()

        action = draw_enhanced_button("SELECT MISSION", button_x, 170 + vertical_spacing*2, button_width, button_height, 
                                     DARK_BLUE, CYAN, CYAN, "rounded", "levels", events)
        if action == "levels":
            level, p1, p2 = level_select_screen(player1, player2)
            if level is not None:
                result = main(level, None, p1, p2)
                if result == "main_menu":
                    continue  # Stay in main menu

        action = draw_enhanced_button("LEADERBOARD", button_x, 170 + vertical_spacing*3, button_width, button_height, 
                                     DARK_BLUE, PURPLE, PURPLE, "diamond", "leaderboard", events)
        if action == "leaderboard":
            show_leaderboard()

        action = draw_enhanced_button("QUIT", button_x, 170 + vertical_spacing*4, button_width, button_height, 
                                     DARK_BLUE, RED, RED, "hexagon", "quit", events)
        if action == "quit":
            pygame.quit()
            return

        pygame.display.update()


#START
if __name__ == "__main__":
    main_menu()