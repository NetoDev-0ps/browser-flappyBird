""
import pygame
import sys
import random

# --- 1. CONFIGURAÇÕES GERAIS ---
LARGURA_TELA = 400
ALTURA_TELA = 600
FPS = 60

# Cores
# Cores
BRANCO = (255, 255, 255)
AZUL_CEU = (110, 190, 255)

# Física e Mecânica
GRAVIDADE = 0.25
FORCA_PULO = -5.5
VELOCIDADE_JOGO = 3
ESPACO_CANO = 160 # Abertura entre canos
FREQ_CANOS = 1300 # Milissegundos

# Escalas
ESCALA_PASSARO = 0.045 
ESCALA_CANO_BASE = 0.20 # Mantivemos fino como pediu
ESCALA_NUVEM = 0.15

# --- 2. FUNÇÕES AUXILIARES ---
def carregar_imagem(nome, escala):
    try:
        caminho = f"assets/images/{nome}"
        img = pygame.image.load(caminho).convert_alpha()
        largura = int(img.get_width() * escala)
        altura = int(img.get_height() * escala)
        return pygame.transform.scale(img, (largura, altura))
    except Exception as e:
        print(f"ERRO: Não achei a imagem {nome}. Verifique a pasta assets/images.")
        sys.exit()

def desenhar_texto(tela, texto, tamanho, x, y, cor=BRANCO):
    fonte = pygame.font.SysFont("arial", tamanho, bold=True)
    superficie = fonte.render(str(texto), True, cor)
    rect = superficie.get_rect(center=(x, y))
    tela.blit(superficie, rect)

# --- 3. CLASSES ---

class Passaro:
    def __init__(self, imgs):
        self.imgs = imgs
        self.index = 0
        self.image = self.imgs[self.index]
        self.rect = self.image.get_rect(center=(80, ALTURA_TELA // 2))
        self.velocidade = 0
        self.contador = 0
        self.angulo = 0

    def pular(self):
        self.velocidade = FORCA_PULO
        self.angulo = 20

    def mover(self):
        self.velocidade += GRAVIDADE
        self.rect.centery += int(self.velocidade)
        
        # Rotação
        if self.velocidade > 0: self.angulo -= 2
        else: self.angulo = 20
        
        if self.angulo < -90: self.angulo = -90

    def animar(self):
        self.contador += 1
        if self.contador > 5:
            self.index = (self.index + 1) % len(self.imgs)
            self.image = self.imgs[self.index]
            self.contador = 0
        return pygame.transform.rotozoom(self.image, self.angulo, 1)

class Cano:
    def __init__(self, img_base_baixo, img_base_cima, x):
        self.x = x
        
        # --- LÓGICA DE ESPESSURA ---
        fator_largura = random.uniform(0.8, 1.3) 
        largura_nova = int(img_base_baixo.get_width() * fator_largura)
        
        # --- CORREÇÃO DE ALTURA (OCUPAR TELA TODA) ---
        # Forçamos a altura da imagem a ser do tamanho da tela inteira.
        # Assim, o cano nunca vai "flutuar" ou acabar antes da borda.
        altura_gigante = ALTURA_TELA 
        
        # Cria as imagens esticadas na vertical
        self.img_baixo = pygame.transform.scale(img_base_baixo, (largura_nova, altura_gigante))
        self.img_cima = pygame.transform.scale(img_base_cima, (largura_nova, altura_gigante))
        
        # --- LÓGICA DE POSIÇÃO DO BURACO ---
        altura_min = 200
        altura_max = 480
        self.altura_base = random.randint(altura_min, altura_max)
        
        # Hitboxes
        # O cano de baixo começa no buraco e vai até o infinito para baixo
        self.rect_baixo = self.img_baixo.get_rect(midtop=(self.x, self.altura_base))
        # O cano de cima termina no buraco e vai até o infinito para cima
        self.rect_cima = self.img_cima.get_rect(midbottom=(self.x, self.altura_base - ESPACO_CANO))
        
        self.passou = False

    def mover(self):
        self.x -= VELOCIDADE_JOGO
        self.rect_baixo.x = self.x
        self.rect_cima.x = self.x

    def desenhar(self, tela):
        tela.blit(self.img_baixo, self.rect_baixo)
        tela.blit(self.img_cima, self.rect_cima)

class Nuvem:
    def __init__(self, img, x, y):
        self.image = img
        self.rect = self.image.get_rect(topleft=(x, y))
        self.velocidade = random.uniform(0.5, 2.0)
    
    def mover(self):
        self.rect.x -= self.velocidade
        if self.rect.right < 0:
            self.rect.left = LARGURA_TELA + random.randint(0, 200)
            self.rect.y = random.randint(10, 400)

# --- 4. MAIN ---

def main():
    print("INICIANDO FLAPPY BIRD...")
    pygame.init()
    tela = pygame.display.set_mode((LARGURA_TELA, ALTURA_TELA))
    pygame.display.set_caption("Flappy Bird Neto - Versão Final")
    relogio = pygame.time.Clock()

    # Assets
    img_voo01 = carregar_imagem("voo01.png", ESCALA_PASSARO)
    img_voo02 = carregar_imagem("voo02.png", ESCALA_PASSARO)
    img_morte = carregar_imagem("morte01.png", ESCALA_PASSARO)
    
    # Carrega cano base (apenas para pegar a referência, depois redimensionamos na classe)
    img_cano_baixo = carregar_imagem("cano01.png", ESCALA_CANO_BASE)
    try:
        img_cano_cima = carregar_imagem("cano02.png", ESCALA_CANO_BASE)
    except:
        img_cano_cima = pygame.transform.flip(img_cano_baixo, False, True)

    # Nuvens
    nuvens_assets = [
        carregar_imagem("nuvem01.png", ESCALA_NUVEM),
        carregar_imagem("nuvem02.png", ESCALA_NUVEM),
        carregar_imagem("nuvem03.png", ESCALA_NUVEM)
    ]
    
    # --- INICIALIZAÇÃO ---
    passaro = Passaro([img_voo01, img_voo02])
    canos = []
    lista_nuvens = []
    
    for i in range(8):
        x = random.randint(0, LARGURA_TELA)
        y = random.randint(0, 400)
        img_escolhida = random.choice(nuvens_assets)
        lista_nuvens.append(Nuvem(img_escolhida, x, y))

    SPAWNPIPE = pygame.USEREVENT
    pygame.time.set_timer(SPAWNPIPE, FREQ_CANOS)

    jogo_ativo = True
    game_over = False
    score = 0
    recorde = 0

    while True:
        for evento in pygame.event.get():
            if evento.type == pygame.QUIT:
                pygame.quit()
                sys.exit()
            
            if evento.type == pygame.KEYDOWN:
                if evento.key == pygame.K_SPACE:
                    if jogo_ativo:
                        passaro.pular()
                    elif game_over:
                        jogo_ativo = True
                        game_over = False
                        canos.clear()
                        passaro.rect.center = (80, ALTURA_TELA // 2)
                        passaro.velocidade = 0
                        passaro.angulo = 0
                        score = 0
            
            if evento.type == SPAWNPIPE and jogo_ativo:
                canos.append(Cano(img_cano_baixo, img_cano_cima, LARGURA_TELA + 20))

        # --- UPDATE E DESENHO ---
        tela.fill(AZUL_CEU)

        for nuvem in lista_nuvens:
            nuvem.mover()
            tela.blit(nuvem.image, nuvem.rect)

        if jogo_ativo:
            passaro.mover()
            tela.blit(passaro.animar(), passaro.rect)

            for cano in canos:
                cano.mover()
                cano.desenhar(tela)

                if passaro.rect.colliderect(cano.rect_baixo) or passaro.rect.colliderect(cano.rect_cima):
                    jogo_ativo = False
                    game_over = True
                
                if cano.rect_baixo.right < passaro.rect.left and not cano.passou:
                    score += 1
                    cano.passou = True
            
            if len(canos) > 0 and canos[0].x < -100: canos.pop(0)

            if passaro.rect.top <= 0 or passaro.rect.bottom >= ALTURA_TELA:
                jogo_ativo = False
                game_over = True

            desenhar_texto(tela, str(score), 50, LARGURA_TELA // 2, 50)

        else:
            for cano in canos: cano.desenhar(tela)
            tela.blit(img_morte, passaro.rect)
            
            if score > recorde: recorde = score

            desenhar_texto(tela, "GAME OVER", 50, LARGURA_TELA // 2, ALTURA_TELA // 2 - 60)
            desenhar_texto(tela, f"Score: {score}", 30, LARGURA_TELA // 2, ALTURA_TELA // 2)
            desenhar_texto(tela, f"Melhor: {recorde}", 30, LARGURA_TELA // 2, ALTURA_TELA // 2 + 40)
            desenhar_texto(tela, "Espaço para Reiniciar", 20, LARGURA_TELA // 2, ALTURA_TELA // 2 + 90)

        pygame.display.update()
        relogio.tick(FPS)

if __name__ == "__main__":
    main()