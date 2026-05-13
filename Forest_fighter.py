#NAME: Vivian Lo
#DATE: May 27, 2025
# Grade 12 CS ISU - Street Fighter inspired game in Pygame

import pygame

pink = (255, 199, 223)
red = (255, 8, 78)
blue = (3, 186, 252)
black = (0, 0, 0)
white = (255, 255, 255)
yellow = (255, 240, 171)
green = (69, 252, 3)
dark_green = (38, 61, 46)

class Player(pygame.sprite.Sprite):
    def __init__(self, x, y, facing_right = True):
        pygame.sprite.Sprite.__init__(self)

        # import sounds
        self.axe_hit_sfx = pygame.mixer.Sound("axe.mp3")
        self.kick_sfx = pygame.mixer.Sound("kick.mp3")
        self.miss_sfx = pygame.mixer.Sound("miss.mp3")

        # adjust volume
        self.kick_sfx.set_volume(0.5)
        self.axe_hit_sfx.set_volume(0.5)
        self.miss_sfx.set_volume(0.5)

        self.facing_right = facing_right

        self.sprites = {"idle": [], "walk": [], "kick": [], "atk1": [], "atk2": [], "jump": [], "dead": []}

        # load in all sprite sheets
        walking_Sheet = pygame.image.load("walk.png").convert_alpha()
        kick_Sheet = pygame.image.load("kick.png").convert_alpha()
        atk1_Sheet = pygame.image.load("atk1.png").convert_alpha()
        atk2_Sheet = pygame.image.load("atk2.png").convert_alpha()
        jump_Sheet = pygame.image.load("jump.png").convert_alpha()
        idle_Sheet = pygame.image.load("idle.png").convert_alpha()
        dead_Sheet = pygame.image.load("dead.png").convert_alpha()

        # get width and height of each individual image
        width = walking_Sheet.get_width() // 8
        height = walking_Sheet.get_height()

        width2 = kick_Sheet.get_width() // 4
        height2 = kick_Sheet.get_height()

        width3 = atk1_Sheet.get_width() // 4
        height3 = atk1_Sheet.get_height()

        width4 = atk2_Sheet.get_width() // 4
        height4 = atk2_Sheet.get_height()

        width5 = jump_Sheet.get_width() // 5
        height5 = jump_Sheet.get_height()

        width6 = idle_Sheet.get_width() // 6
        height6 = idle_Sheet.get_height()

        width7 = dead_Sheet.get_width() // 4
        height7 = dead_Sheet.get_height()

        # once spritesheet frames obtained, add to dictionary
        for i in range(8):
            rect = pygame.Rect(width * i, 0, width, height)
            img = walking_Sheet.subsurface(rect)
            self.sprites["walk"].append(img if facing_right else pygame.transform.flip(img, True, False))

        for i in range(4):
            rect = pygame.Rect(width2 * i, 0, width2, height2)
            img = kick_Sheet.subsurface(rect)
            self.sprites["kick"].append(img if facing_right else pygame.transform.flip(img, True, False))

        for i in range(4):
            rect = pygame.Rect(width3 * i, 0, width3, height3)
            img = atk1_Sheet.subsurface(rect)
            self.sprites["atk1"].append(img if facing_right else pygame.transform.flip(img, True, False))

        for i in range(4):
            rect = pygame.Rect(width4 * i, 0, width4, height4)
            img = atk2_Sheet.subsurface(rect)
            self.sprites["atk2"].append(img if facing_right else pygame.transform.flip(img, True, False))

        for i in range(5):
            rect = pygame.Rect(width * i, 0, width5, height5)
            img = jump_Sheet.subsurface(rect)
            self.sprites["jump"].append(img if facing_right else pygame.transform.flip(img, True, False))
            
        for i in range(5):
            rect = pygame.Rect(width * i, 0, width6, height6)
            img = idle_Sheet.subsurface(rect)
            self.sprites["idle"].append(img if facing_right else pygame.transform.flip(img, True, False))

        for i in range(4):
            rect = pygame.Rect(width7 * i, 0, width7, height7)
            img = dead_Sheet.subsurface(rect)
            self.sprites["dead"].append(img if facing_right else pygame.transform.flip(img, True, False))

        self.currentsprite = 0 # this attribute sets the animation on its first frame
        self.image = self.sprites["idle"][self.currentsprite]
        self.rect = self.image.get_rect()
        self.mask = pygame.mask.from_surface(self.image)
                                                         
        self.health = 100
        
        self.rect.x = x
        self.rect.y = y
        self.xvel = 0
        self.yvel = 0

        self.moving = True
        self.direction = "idle" # tracks animation state

        self.on_ground = False

        self.atk_hitbox = False
        self.atk_cooldown = 0
        self.attacking = False

        self.width = 320 # for health bar

        self.is_dead = False # track death state
        self.death_done = False # tracks death animation and if it is done

    # this method is only called when user wants to play again, and resets everything to default settings
    def reset(self):
        self.health = 100
        self.width = 320
        self.rect.x = 270 if self.facing_right else 560
        self.rect.y = 300
        self.xvel = 0
        self.yvel = 0
        self.direction = "idle"
        self.currentsprite = 0
        self.attacking = False
        self.atk_cooldown = 0
        self.is_dead = False
        self.on_ground = True
        self.moving = False

    # movement controls
    def move(self, bool, x, y):
        self.moving = bool
        self.xvel = x
        self.yvel = y

    def update(self):
        self.rect.x += self.xvel
        self.rect.y += self.yvel

        # handles death animation
        if self.is_dead:
            self.currentsprite += 0.25 # adding to this attribute moves on to next animation frame (smaller number will move it slower)
            if self.currentsprite >= len(self.sprites["dead"]):
                # makes sure it stays on last frame of animation, instead of looping
                self.currentsprite = len(self.sprites["dead"]) -1
                self.death_done = True
            self.image = self.sprites["dead"][int(self.currentsprite)]
            return

        # handles attack cooldown
        if self.atk_cooldown > 0:
            self.atk_cooldown -= 1

        # handles attack animation
        if self.attacking:
            self.currentsprite += 0.25
            if self.currentsprite >= len(self.sprites[self.direction]):
                self.currentsprite = 0 # resets back to first frame of animation when all the frames are played through
                self.attacking = False
                if self.direction == "kick":
                    # cooldown to prevent player from spamming attacks
                    self.atk_cooldown = 30 # 1 second (calculated based on 30 FPS)
                if self.direction == "atk1":
                    self.atk_cooldown = 45 # 1.5 seconds
                if self.direction == "atk2":
                    self.atk_cooldown = 60 # 2 seconds
                self.direction = "idle" # after animation is played, returns to idle animation
                self.atk_hitbox = False
        elif self.moving:
            self.currentsprite += 0.25
            if self.currentsprite >= len(self.sprites[self.direction]):
                self.currentsprite = 0
                if self.direction == "jump": # if player is currently jumping, reset back to idle after
                    self.direction = "idle"
        else:
            self.direction = "idle"
            self.currentsprite += 0.25
            if self.currentsprite >= len(self.sprites[self.direction]):
                self.currentsprite = 0
            
        self.image = self.sprites[self.direction][int(self.currentsprite)]
        self.image.set_colorkey((167, 172, 185))

        # check for gravity and apply it to the player
        self.gravity()

        # code that sets boundaries
        if self.rect.x > 900:
            self.rect.x = 900
        if self.rect.x < 0:
            self.rect.x = 0

    def gravity(self):
        if not self.on_ground:
            self.yvel += 1

        if self.rect.y >= 210 and self.yvel >= 0:
            self.yvel = 0
            self.rect.y = 220
            self.on_ground = True
        else:
            self.on_ground = False

    def jump(self):

        # reaches a certain height before falling down
        if self.rect.y >= 170:
            self.yvel = -12
            self.on_ground = False

    def start_atk(self, atk_type):

        # player can only attack if they weren't already
        if not self.attacking and self.atk_cooldown == 0:
            self.attacking = True
            self.direction = atk_type
            self.currentsprite = 0
            self.atk_hitbox = True

    # method that handles the player's death
    def die(self):
        if not self.is_dead:
            # death should only happen once
            self.is_dead = True
            self.attacking = False
            self.moving = False
            self.xvel = 0
            self.yvel = 0
            self.direction = "dead"
            self.currentsprite = 0
        
    def draw_atk(self, surface, atk_type, opponent):

        # prevents dead player from attacking
        if self.is_dead:
            return
        
        if self.atk_hitbox:
            if atk_type == "kick":
                if self.facing_right:
                    hitbox = pygame.Rect(self.rect.right - 10, self.rect.centery - 30, 20, 80)
                else:
                    hitbox = pygame.Rect(self.rect.left - 10, self.rect.centery - 30, 20, 80)
                #pygame.draw.rect(surface, red, hitbox, 2)
                self.atk_hitbox = not self.atk_hitbox
                if hitbox.colliderect(opponent.rect): # when player does damage within range, opponent loses health
                    self.kick_sfx.play(0, 2000)
                    print(f"hit")
                    self.health -= 5 # 5 damage
                    self.width -= 16
                    print(self.health)
                else:
                    self.miss_sfx.play()
            if atk_type == "atk1":
                if self.facing_right:
                    hitbox = pygame.Rect(self.rect.right, self.rect.centery - 30, 35, 80)
                else:
                    hitbox = pygame.Rect(self.rect.left, self.rect.centery - 30, 35, 80)
                #pygame.draw.rect(surface, red, hitbox, 2)
                self.atk_hitbox = not self.atk_hitbox
                if hitbox.colliderect(opponent.rect):
                    self.axe_hit_sfx.play(0, 2000)
                    print(f"hit")
                    self.health -= 10
                    self.width -= 32
                    print(self.health)
                else:
                    self.miss_sfx.play()
            if atk_type == "atk2":
                if self.facing_right:
                    hitbox = pygame.Rect(self.rect.right + 12,self.rect.centery - 30, 60, 80)
                else:
                    hitbox = pygame.Rect(self.rect.left + 12,self.rect.centery - 30, 60, 80)
                #pygame.draw.rect(surface, red, hitbox, 2)
                self.atk_hitbox = not self.atk_hitbox
                if hitbox.colliderect(opponent.rect):
                    self.axe_hit_sfx.play(0, 2000)
                    print(f"hit")
                    self.health -= 15
                    self.width -= 48
                    print(self.health)
                else:
                    self.miss_sfx.play()

    def draw_health(self, surface, x, y):
        
        healthbar = pygame.Rect(x, y, self.width, 20)
        pygame.draw.rect(surface, green, healthbar)

    # colour icon will differentiate players
    def draw_indicator(self, player, surface):
        dot = pygame.Rect(self.rect.x, self.rect.y - 20, 20, 20)
        if player == 1:
            pygame.draw.rect(surface, red, dot)
        if player == 2:
            pygame.draw.rect(surface, blue, dot)


def menu():

    pygame.mixer.stop()
    pygame.mixer.music.stop()

    menu_sfx = pygame.mixer.Sound("stables.mp3")
    menu_sfx.set_volume(0.4)
    menu_sfx.play()

    main_menu = pygame.image.load("forestFighter.png").convert_alpha()
    adjust_menu = pygame.transform.scale(main_menu, (1000, 400))

    start_but = pygame.draw.rect(adjust_menu, yellow, (290,300,180,20))
    guide_but = pygame.draw.rect(adjust_menu, yellow, (500,300, 180,20))
    
    screen.blit(adjust_menu, (0, 0))
    screen.blit((font2.render("PLAY", True, dark_green)), (355, 301))
    screen.blit((font2.render("GUIDEBOOK", True, dark_green)), (530, 301))

    pygame.display.flip()
    
    not_start = True
    while not_start:
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False # quits the game

            # detects if player pressed the 'start' button
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()

                if guide_but.collidepoint(mouse_pos):
                    guide(screen)
                if start_but.collidepoint(mouse_pos):
                    menu_sfx.stop()
                    pygame.mixer.music.play(-1)
                    not_start = False # exit menu loop
                    return True # will continue to game when True
                
        clock.tick(30)

    return True

def unpause():
    global pause
    return False

def pause(surface):

    resume_but = pygame.draw.rect(surface, yellow, (410,180,180,40))
    menu_but = pygame.draw.rect(surface, yellow, (410,250,180,40))

    screen.blit((font2.render("GAME PAUSED", True, red)), (425, 150))
    screen.blit((font2.render("RESUME", True, dark_green)), (456, 193))
    screen.blit((font2.render("MENU", True, dark_green)), (466, 263))

    pygame.display.flip()
    
    paused = True
    while paused:
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False # quits the game

            # detects if player pressed 'resume' or 'menu' buttons
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()
                    
                if resume_but.collidepoint(mouse_pos):
                    unpause()
                    return True # will continue to game when True
                if menu_but.collidepoint(mouse_pos):
                    game()
                
        clock.tick(30)

    return True

def game_over(winner, surface):

    # any previous music playing is stopped to prevent overlapping audios
    pygame.mixer.music.stop()
    win_sfx = pygame.mixer.Sound("victory.mp3")
    win_sfx.play()
    
    # create semi-transparent overlay
    overlay = pygame.Surface((1000, 400), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 128))
    
    # game over loop
    waiting = True
    while waiting:
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False
            elif event.type == pygame.MOUSEBUTTONDOWN:
                mouse_pos = pygame.mouse.get_pos()
                menu_but = pygame.Rect(410, 250, 180, 40)
                if menu_but.collidepoint(mouse_pos):
                    menu()
        
        # keep updating animations
        all_sprites.update()
        
        # draw everything
        screen.blit(adjust_main, (0, 0))
        all_sprites.draw(screen)
        
        # draw overlay
        screen.blit(overlay, (0, 0))
        
        # draw winner text
        if winner == 1:
            text = font1.render("PLAYER 1 WINS!", True, red)
        else:
            text = font1.render("PLAYER 2 WINS!", True, blue)
        text_rect = text.get_rect(center=(500, 150))
        screen.blit(text, text_rect)
        
        # draw menu button
        menu_but = pygame.draw.rect(screen, yellow, (410, 250, 180, 40))
        screen.blit(font2.render("MENU", True, dark_green), (466, 263))
        
        pygame.display.flip()
        clock.tick(30)

# accesses guide to game controls
def guide(surface):

    pygame.image.load("guide.png").convert_alpha()

    main_menu = pygame.image.load("guide.png").convert_alpha()
    adjust_menu = pygame.transform.scale(main_menu, (1000, 400))
    
    screen.blit(adjust_menu, (0, 0))

    pygame.display.flip()

    not_start = True
    while not_start:
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                return False # quits the game

            elif event.type == pygame.KEYDOWN:

                # detects if player pressed the 'start' button
                if event.key == pygame.K_BACKSPACE:
                    pygame.mixer.music.stop()
                    game()
                
                
        clock.tick(30)

# initialize pygame
pygame.init()

clock = pygame.time.Clock()

# initialize screen for display
screen = pygame.display.set_mode((1000,400))
font1 = pygame.font.SysFont("Helvetica", 27)
font2 = pygame.font.SysFont("Bazooka", 30)
pygame.display.set_caption("Forest Fighter")

main_bg = pygame.image.load("forest.jpg").convert_alpha()
adjust_main = pygame.transform.scale(main_bg, (1000, 400))

boing_sfx = pygame.mixer.Sound("boing.mp3")
boing_sfx.set_volume(0.1)

player1 = Player(270, 300, facing_right = True)
player2 = Player(560, 300, facing_right = False) #player2 faces left

all_sprites = pygame.sprite.Group()

all_sprites.add(player1)
all_sprites.add(player2)

def game():

    pygame.mixer.music.stop()

    player1.reset()
    player2.reset()
                
    pygame.mixer.music.load("fieldBattle.mp3")
    pygame.mixer.music.set_volume(0.3)
    pygame.mixer.music.play(-1)

    done = False
    game_start = False

    while not done:

        # display menu
        if not game_start:
            pygame.mixer.music.stop()
            game_start = menu()
            if not game_start:
                done = True
                continue
        
        screen.blit(adjust_main, (0, 0))
        
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                    done = True
            elif event.type == pygame.KEYDOWN:

                if player1.is_dead or player2.is_dead:
                    continue # stops all players from moving after winner is determined

                # player 1 controls
                if not player1.attacking:
                    player1.direction = "idle"
                
                if event.key == pygame.K_d:
                    player1.move(True, 8, 0) # move right
                    player1.direction = "walk"
                    
                if event.key == pygame.K_a:
                    player1.move(True, -8, 0) # move left
                    player1.direction = "walk"

                if event.key == pygame.K_w:
                    player1.moving = True
                    boing_sfx.play()
                    player1.direction = "jump"
                    player1.jump()

                if event.key == pygame.K_q:
                    player1.direction = "kick"
                    player1.start_atk("kick")
                    if player1.atk_hitbox:
                        player1.draw_atk(screen, "kick", player2)

                if event.key == pygame.K_e:
                    player1.direction = "atk1"
                    player1.start_atk("atk1")
                    if player1.atk_hitbox:
                        player1.draw_atk(screen, "atk1", player2)

                if event.key == pygame.K_r:
                    player1.direction = "atk2"
                    player1.start_atk("atk2")
                    if player1.atk_hitbox:
                        player1.draw_atk(screen, "atk2", player2)

                # player 2 controls
                if not player2.attacking:
                    player2.direction = "idle"
                
                if event.key == pygame.K_l:
                    player2.move(True, 8, 0)
                    player2.direction = "walk"
                    
                if event.key == pygame.K_j:
                    player2.move(True, -8, 0)
                    player2.direction = "walk"

                if event.key == pygame.K_i:
                    player2.moving = True
                    boing_sfx.play()
                    player2.direction = "jump"
                    player2.jump()

                if event.key == pygame.K_u:
                    player2.start_atk("kick")
                    if player2.atk_hitbox:
                        player2.draw_atk(screen, "kick", player1)

                if event.key == pygame.K_o:
                    player2.start_atk("atk1")
                    if player2.atk_hitbox:
                        player2.draw_atk(screen, "atk1", player1)

                if event.key == pygame.K_p:
                    player2.start_atk("atk2")
                    if player2.atk_hitbox:
                        player2.draw_atk(screen, "atk2", player1)

                if event.key == pygame.K_SPACE:
                    game_resume = pause(screen)
                    if not game_resume:
                        game_resume = unpause()

            # stop player from moving if no keys are pressed
            elif event.type == pygame.KEYUP:
                if event.key in (pygame.K_d, pygame.K_a):
                    player1.move(True, 0, 0)
                    player1.direction = "idle"
                    player1.moving = False
                if event.key in (pygame.K_l, pygame.K_j):
                    player2.move(True, 0, 0)
                    player2.direction = "idle"
                    player2.moving = False

        player1.update()
        player2.update()

        screen.blit((font1.render("P1", True, red)), (85, 80))
        screen.blit((font1.render("P2", True, blue)), (615, 80))

        # white border for health bar
        pygame.draw.rect(screen, white, (60, 30, 350, 40))
        pygame.draw.rect(screen, white, (590, 30, 350, 40))

        pygame.draw.rect(screen, red, (60, 80, 20, 20))
        pygame.draw.rect(screen, blue, (590, 80, 20, 20))

        # health bar
        player1.draw_health(screen, 605, 40)
        player2.draw_health(screen, 75, 40)

        player1.draw_indicator(1, screen)
        player2.draw_indicator(2, screen)

        # game ends when a player is down
        if player1.health <= 0 and not player1.is_dead:
            player2.die()
            game_over(1, screen)
        if player2.health <= 0 and not player2.is_dead:
            player1.die()
            game_over(2, screen)

        all_sprites.draw(screen)

        pygame.display.update()
        pygame.display.flip()
        clock.tick(30)
        
    pygame.quit()

game()
