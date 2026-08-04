<div align="center">

# 🦔 Sonic The Hedgehog 2 - Classic Edition

**Um clone fiel de Sonic 2 em Python com física de momentum, Spin Dash, loops, rings, inimigos e sons sintetizados no estilo Mega Drive.**

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white)](https://python.org)
[![Pygame](https://img.shields.io/badge/Pygame-2.5%2B-2e9fd1?logo=pygame&logoColor=white)](https://pygame.org)
[![NumPy](https://img.shields.io/badge/NumPy-1.24%2B-013243?logo=numpy&logoColor=white)](https://numpy.org)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE.txt)
[![Platform](https://img.shields.io/badge/Platform-Windows%20%7C%20Linux%20%7C%20macOS-lightgrey)](https://github.com)
[![Status](https://img.shields.io/badge/Status-Complete-brightgreen)](https://github.com)

<p align="center">
  <img src="https://img.shields.io/badge/Engine-Custom%20Sonic%20Physics-ff6600?style=for-the-badge" />
  <img src="https://img.shields.io/badge/Graphics-Procedural%20Pixel%20Art-9933ff?style=for-the-badge" />
  <img src="https://img.shields.io/badge/Audio-Synthesized%20YM2612%20Style-ffcc00?style=for-the-badge" />
</p>

</div>

---

## 📋 Sumário

- [Visão Geral](#-visão-geral)
- [Screenshots](#-screenshots)
- [Recursos](#-recursos)
- [Instalação](#-instalação)
- [Como Jogar](#-como-jogar)
- [Arquitetura](#-arquitetura)
- [Física do Sonic](#-física-do-sonic)
- [Estrutura de Pastas](#-estrutura-de-pastas)
- [Tecnologias](#-tecnologias)
- [Licença](#-licença)
- [Créditos](#-créditos)

---

## 🎮 Visão Geral

Este projeto é um **clone profissional e jogável** do clássico **Sonic The Hedgehog 2** (SEGA Mega Drive, 1992), recriado do zero em **Python** com a biblioteca **Pygame**. O foco principal foi replicar com máxima fidelidade a **física de momentum** que torna o Sonic único entre os jogos de plataforma.

> ⚠️ **Aviso**: Este é um projeto educacional/fã. Todos os assets visuais e sonoros são gerados proceduralmente para evitar violação de copyright. O código é 100% original.

---

## 📸 Screenshots

| Tela de Título | Gameplay - Emerald Hill | HUD & Física |
|:---:|:---:|:---:|
| Tela estilo clássico com logo e Sonic | Plataformas, rings, inimigos, springs | Score, Time, Rings, Lives, Debug F3 |

---

## ✨ Recursos

### 🏃 Mecânicas de Jogo
- ✅ **Física de momentum** fiel ao original (accel, decel, friction, slope factors)
- ✅ **Spin Dash** completo (carregar com ↓ + SPACE, release)
- ✅ **Jump** com controle aéreo e air drag
- ✅ **Roll** automático em slopes e manual com ↓
- ✅ **Skidding** (derrapagem) ao inverter direção em alta velocidade
- ✅ **Slope Factor** — gravidade afeta velocidade em rampas
- ✅ **Ring scattering** ao tomar dano (32 rings máx, bounce físico)
- ✅ **Invencibilidade pós-dano** com blink
- ✅ **Morte por queda** (bottomless pit)

### 🎨 Visual
- ✅ **Sprites procedurais** estilo pixel-art Mega Drive
- ✅ **Tilesets** estilo Emerald Hill Zone (checkered pattern, palmeiras)
- ✅ **Background parallax** multi-camadas (nuvens, montanhas, palmeiras)
- ✅ **HUD completo** — Score, Time, Rings, Lives, Zone/Act
- ✅ **Title Card** animada ao iniciar fase
- ✅ **Act Clear** com Ring Bonus + Time Bonus
- ✅ **Game Over screen**

### 🔊 Áudio
- ✅ **Sons sintetizados proceduralmente** estilo Yamaha YM2612
- ✅ Jump sweep, Ring ding, Spin Dash charge/release, Hurt, Spring, Destroy, Checkpoint, Goal
- ✅ Extra life jingle

### 🗺️ Níveis
- ✅ **Emerald Hill Zone Act 1** — plataformas, loops, rings, inimigos, springs, spikes
- ✅ **Chemical Plant Zone Act 2** — desafio aumentado, mais inimigos
- ✅ **Checkpoints** e **Goal Posts**

### 🐛 Ferramentas
- ✅ **Modo Debug (F3)** — exibe estado, velocidades, ângulo, FPS, câmera
- ✅ Câmera suave com lookahead

---

## 🚀 Instalação

### Pré-requisitos
- Python **3.10** ou superior
- pip

### Passo a passo

```bash
# 1. Clone o repositório
git clone https://github.com/seu-usuario/sonic2-classic-edition.git
cd sonic2-classic-edition

# 2. Crie um ambiente virtual (recomendado)
python -m venv venv

# Windows
venv\Scripts\activate

# Linux / macOS
source venv/bin/activate

# 3. Instale as dependências
pip install -r requirements.txt

# 4. Execute o jogo
python main.py
```

### Dependências
```
pygame>=2.5.0
numpy>=1.24.0
```

---

## 🕹️ Como Jogar

| Tecla | Ação |
|-------|------|
| `←` / `→` | Correr para esquerda/direita |
| `↓` | Agachar / Carregar Spin Dash |
| `SPACE` / `Z` | Pular / Confirmar Spin Dash |
| `ENTER` | Iniciar jogo / Retry |
| `ESC` | Sair |
| `F3` | Toggle Debug Mode |

### Dicas
- Segure `↓` + `SPACE` repetidamente para carregar o **Spin Dash** — solte `↓` para lançar!
- Sonic é mais rápido quanto mais você mantém a direção — aproveite o **momentum**.
- Pule em cima de inimigos para destruí-los.
- Monitors dão rings quando quebrados por cima.

---

## 🏗️ Arquitetura

```
┌─────────────────────────────────────────────────────────────┐
│                         main.py                              │
│                    (Entry Point)                             │
└──────────────────────┬──────────────────────────────────────┘
                       │
┌──────────────────────▼──────────────────────────────────────┐
│                      src/game.py                             │
│              (Game Loop, Estados, Câmera)                    │
└──────┬───────────────┬───────────────┬───────────────┬───────┘
       │               │               │               │
┌──────▼───┐    ┌─────▼─────┐   ┌────▼────┐   ┌──────▼──────┐
│ player.py│    │ level.py  │   │entities.py│  │ hud.py      │
│ Física   │    │ Tilemap   │   │Inimigos,  │  │ Interface   │
│ Sonic    │    │ Colisão   │   │Rings, etc │  │ Score/Time  │
└──────────┘    └───────────┘   └───────────┘  └─────────────┘
       │               │               │
┌──────▼───┐    ┌─────▼─────┐   ┌────▼────┐
│sound_    │    │asset_     │   │constants│
│manager.py│    │generator.py│  │.py      │
│Síntese   │    │Sprites    │   │Valores  │
│de áudio  │    │procedurais│   │do jogo  │
└──────────┘    └───────────┘   └─────────┘
```

---

## 🧪 Física do Sonic

A engine implementa o sistema clássico de física do Sonic baseado em:

| Parâmetro | Valor | Descrição |
|-----------|-------|-----------|
| `GRAVITY` | 0.21875 | Aceleração da gravidade por frame |
| `ACCEL` | 0.046875 | Aceleração ao correr |
| `DECEL` | 0.5 | Desaceleração ao inverter direção |
| `FRICTION` | 0.046875 | Atrito natural no chão |
| `TOP_SPEED` | 6.0 | Velocidade máxima correndo |
| `TOP_SPEED_ROLL` | 12.0 | Velocidade máxima rolando |
| `JUMP_FORCE` | -6.5 | Impulso inicial do pulo |
| `SLOPE_FACTOR` | 0.125 | Influência da gravidade em slopes |
| `SPINDASH_CHARGE` | 0.25 | Incremento de carga do spin dash |

A velocidade no chão é convertida entre coordenadas cartesianas e tangenciais usando `angle` do terreno, permitindo que Sonic corra em loops e rampas naturalmente.

---

## 📁 Estrutura de Pastas

```
sonic2_clone/
├── main.py                  # Entry point
├── requirements.txt         # Dependências
├── README.md               # Este arquivo
├── LICENSE.txt             # Licença MIT
├── src/
│   ├── constants.py        # Constantes do jogo
│   ├── game.py             # Engine principal
│   ├── player.py           # Sonic + física
│   ├── level.py            # Tilemap + levels
│   ├── entities.py         # Inimigos, rings, partículas
│   ├── hud.py              # Interface
│   ├── sound_manager.py    # Síntese de áudio
│   └── asset_generator.py  # Geração procedural de sprites
├── assets/
│   ├── sounds/             # (reservado)
│   ├── images/             # (reservado)
│   └── fonts/              # (reservado)
└── docs/                   # Documentação extra
```

---

## 🛠️ Tecnologias

<p align="center">
  <img src="https://raw.githubusercontent.com/devicons/devicon/master/icons/python/python-original.svg" alt="Python" width="60" height="60"/>
  &nbsp;&nbsp;
  <img src="https://raw.githubusercontent.com/devicons/devicon/master/icons/numpy/numpy-original.svg" alt="NumPy" width="60" height="60"/>
  &nbsp;&nbsp;
  <img src="https://www.pygame.org/docs/_static/pygame_tiny.png" alt="Pygame" width="60" height="60"/>
</p>

- **Python 3.10+** — Linguagem principal
- **Pygame 2.5+** — Engine gráfica, input, display
- **NumPy** — Síntese de áudio procedural e arrays de som

---

## 📜 Licença

Este projeto está licenciado sob a **MIT License** — veja o arquivo [LICENSE.txt](LICENSE.txt) para detalhes.

> Sonic The Hedgehog é uma marca registrada da SEGA. Este projeto é uma recriação educacional feita por fãs, sem fins comerciais. Todos os direitos sobre a franquia Sonic pertencem à SEGA Corporation.

---

## 🙏 Créditos

- **SEGA** — Sonic Team por criar o jogo original e a física icônica
- **Pygame Community** — Framework excelente para jogos 2D em Python
- **Sonic Physics Guide** — Referência técnica para a física do Sonic clássico

---

<div align="center">

**⭐ Se você gostou deste projeto, deixe uma estrela! ⭐**

Feito com 💙 e velocidade supersonica por um fã de Sonic.

</div>
