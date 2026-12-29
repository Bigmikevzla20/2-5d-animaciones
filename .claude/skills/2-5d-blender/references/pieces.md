# Ready-made pieces

English digest of the engine's `referencias/PECAS.md`. The casts and expressions sheets are `referencias/elenco.jpg` and `referencias/expressoes.jpg` inside the engine folder. Before building anything, look here. The three models (`modelos/simples`, `modelos/otis`, `modelos/emus`) show every piece in use: grep for the name.

## Characters (`cena2d.py`)

```python
from ajuda import *
from ator25 import Ator2 as Ator, turma

a = Ator('otis',                      # cast name
         [(0, (0, 0)), (60, (2, 0))], # path in meters: (frame, (x, y[, z])). Walks by itself, with the right step
         {0: dict(E=(-.42, .9), D=(.42, .9)), 40: dict(D=(.7, -.6), inc=-4)},   # gestures
         [(0, 'neutro'), (40, 'grita')],                                        # expressions
         0, 120, U=.62, olhar=[(0, None), (35, (3, 5, 2))])
pinta(Q, q, [a])                      # draw from farthest to nearest
```

| Gesture | What it does |
|---|---|
| `E`, `D` | left and right hand: (outward, height). Negative height raises. `(.42, .9)` is the arm hanging; `(.7, -.6)` is the hand up. Three numbers = (outward, forward, up) |
| `r` | where the body turns, degrees: 0 = camera, 90 = right, 180 = back |
| `inc`, `fr`, `to` | lean sideways, lean forward, twist the chest |
| `cab`, `v`, `s` | head: tilt, turn, raise |
| `ag`, `pula` | crouch (0 to 1) and jump (height in heads) |
| `ramp` | in how many frames the gesture arrives (default 5) |

Other `Ator` options: `treme` (fear), `frente` and `tras` (function that draws an object in the hand), `liE` and `liD` (pins the hand to a world point), `base` (walks inside something that moves, like a truck), `apaga` (fades the color of an extra), `fala=(q0, q1)` with expression `fala` or `grita` (the mouth follows the voice).

**Expressions:** neutro, calmo, feliz, sorri, orgulho, esperto, bravo, furia, grita, susto, medo, triste, cansado, duvida, foco, uau, bico, confuso, fala, ordem. To combine pieces: `dict(c='bravo', b='dentes')` gives an angry eyebrow with a happy mouth.

**New character:** add to the cast at the top of `cena2d.py`, without touching the engine:

```python
import elenco
from bonecos import EL, D, terno
EL['inventora'] = D(EL['ruiva'], roupa=lambda *a: terno(*a, cor=('#FFD868', '#F2B32E', '#C98A18', '#80520C')))
# colors: highlight, main color, shadow, inner outline
```

Clothes: `terno`, `casaca`, `casaca_v`, `simples`, `macacao`, `avental`, `listra`, `vestido`, `farda`, `unif`. Hats: `coco`, `cartola`, `aba`, `slouch`, `panama`, `palheta`, `plana`, `quepe`, `touca`, `coque`.

**Crowd:** `turma(nomes, posicoes, q0, q1, expressoes, festa=(q0, q1), centro=(0, 0))`. Each person has their own rhythm, and whoever would cover the lens leaves on their own.

**Animals:** `Emu` and `bando`, in `bicho.py`. For another animal, use the emu as the template.

## 2D effects

| Function | What it does |
|---|---|
| `titulo(Q, q, q0, q1, 'BUM!', P=(x, y, z))` | big word that jumps in. With `xy=(540, 420)`, it sticks to the screen |
| `exclama(Q, q, P, q0, txt='!')` | surprise or doubt above someone |
| `poeira(Q, q, P, tamanho, q0)` | dust from the ground, a step, a fall |
| `confete`, `moedas`, `lagrimas`, `suor` | celebration, money, crying, nervousness |
| `Q.estrela(x, y, raio, cor)` | impact |
| `parede(Q, q, P, U, desenho, caixa)` | drawing stuck on a wall, following perspective |

## 3D places and objects (`mundo.py`)

| From | What it has |
|---|---|
| `kit` | `mundo` (sky), `sol`, `luz`, `caixa`, `cil`, `torno`, `tubo`, `varre`, `malha`, `mat` (color), `mtex` (texture) |
| `paisagem` | `mesa` (flat-top mountain), `serra`, `estrato`, `pluma` (smoke), `passaros` |
| `natureza` | `arvore`, `trigo` (wheat), `cerca` (fence), `casa`, `cata` (windmill), `caixote` (crate), `metralha`, `caminhao` (truck) + `move_cam`, `cai` (object that falls and bounces) |
| `verde` | `capim`, `copa`, `galho`, with wind |
| `interior` | `galeria`, `quadros`, `moldura`, `porta`, `banco`, `cama`, `bau`, `corda` |
| `industria` | `palacio` (iron and glass hall), `elevador` (elevator), `palco` (stage), `barril`, `predio` |
| `paris` | roofs, streets and the tower |
| `joias` | detailed objects for near the lens: `binoculo`, `lampiao`, `cantil`, `chapeu`, `medalha`, `relogio`, `chave`, `cadeado`, `engrenagem`, `helice`, `lupa`, `moedas`, `camera_antiga`, `rolo_corda`, `flor`, `frente` (bush near the lens) |
| `pecas3` | `letreiro` (3D letters), `tela` (animated drawing in a frame), `corda` |

Skies in `motor/tex`: `ceu4_dia`, `ceu4_por` (sunset), `ceu4_noite`, `ceu4_ny`, `ceu4_paris`. The textures are the `.webp` files in the same folder, used by name without extension.

**Object that moves:** `chaves(objeto, 'location', [(frame, (x, y, z)), ...])`. See the truck in `modelos/emus/mundo.py`.

## Camera and scene change (`plano.py`)

`E(frame, position, target, lens, curve, turn)`. Curves: `pico` (default), `suave`, `freio`, `arr`, `geo`, `ease`, `chicote`. `segue` makes the camera follow something that walks.

`EMENDAS = [('A', 'B', frame, (direction x, direction y), 'object')]`. Sideways: `tronco`, `tronco2`, `trigo`, `caixotes`, `sacos`, `barris`, `coluna`, `cortina`, `trelica`, `poste`. Top to bottom: `viga`, `tijolo`.

## Sound (`som/cena.py`)

Effects in `motor/som/sons.py` and instruments in `motor/sint.py`: `baque`, `passo`, `madeira`, `tinido`, `pop`, `estalo`, `vento`, `motor`, `aplauso`, `viva`, `vapor`, `assobio_cai`, and `pizz`, `baixo`, `banjo`, `assobio`, `fagote`, `metal_`, `celesta`, `arco`, `bumbo`, `caixa_`, `timpano`.
