# CryptoBox

CryptoBox est une boîte à outils de cryptographie. Elle permet de chiffrer, déchiffrer et casser des messages, de calculer des empreintes SHA-256 et de comparer des empreintes digitales, en montrant chaque étape du calcul.

| Outil | Ce qu'il fait |
|---|---|
| **César** | Chiffrer, déchiffrer, casser par force brute |
| **Substitution** | Remplacer chaque lettre selon une clé de 26 lettres |
| **Transposition** | Mélanger les lettres par colonnes avec un mot-clé |
| **Vigenère** | Chiffrer, déchiffrer, retrouver la clé |
| **RSA jouet** | Fabriquer les clés, chiffrer, déchiffrer, casser un petit `n` |
| **Empreintes SHA-256** | Hacher un texte ou un fichier, retrouver un mot de passe court |
| **Empreintes digitales** | Vérifier une trace (1 contre 1) ou l'identifier dans une base (1 contre N) |

Les chiffrements sont codés à la main, sans bibliothèque de cryptographie. Seules exceptions : `hashlib` pour SHA-256 et OpenCV pour comparer les images.

## L'enquête en bref

| | |
|---|---|
| **Coupable** | GLYCINE (Team 34) |
| **Score** | 0,890 pour un seuil de 0,60 |
| **Code** | `BOUREK` |
| **Piège rencontré** | Le faux jumeau : HETRE (Team 47), score 0,431 |

Détails : [L'enquête](#lenquête).

## Sommaire

1. [Installation](#installation)
2. [Architecture](#architecture)
3. [Les méthodes](#les-méthodes)
4. [L'enquête](#lenquête)

## Installation

Il faut Python 3.9 ou plus récent.

macOS / Linux :

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python main.py
```

Windows (PowerShell) :

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python main.py
```

Dans l'application : choisir un outil dans le menu, remplir les champs, puis cliquer sur **Lancer** (ou `Ctrl + Entrée`). Le détail du calcul s'affiche dans **Étapes**.

## Architecture

```
CryptoBox/
├── main.py                # lance l'application
├── requirements.txt       # PySide6 et OpenCV
├── enquete/               # les 49 empreintes, une image par clé (GLYCINE.png…)
├── docs/                  # images de ce README
└── src/cryptobox/
    ├── core/              # les calculs, sans interface
    │   ├── ciphers/       # un fichier par outil
    │   ├── analysis/      # force brute César, casseur de Vigenère, score de lisibilité
    │   └── registry.py    # liste des outils
    └── ui/                # l'interface
        ├── pages/         # une page par outil
        ├── components/    # boutons, cartes, menu…
        ├── animations/
        └── theme/         # couleurs et polices
```

## Les méthodes

Partout, A = 0, B = 1 … Z = 25.

### César

- Chaque lettre est décalée de `k` : `C = (M + k) mod 26`.
- **Casser** : on essaie les 25 clés et on garde le texte qui ressemble le plus à du français.

### Substitution

- Chaque lettre est remplacée par celle de même rang dans une clé de 26 lettres différentes.
- Il y a 26! clés possibles, mais les fréquences des lettres restent visibles.

### Transposition

- On écrit le message en lignes sous un mot-clé (on complète avec des `X`), puis on lit les colonnes dans l'ordre alphabétique du mot-clé.
- Les lettres ne changent pas, seule leur place change.

### Vigenère

- Un César dont le décalage change à chaque lettre selon la clé : `C = (M + K) mod 26` et `M = (C − K) mod 26`.
- Espaces, chiffres et ponctuation sont recopiés, et la clé n'avance que sur les lettres.
- **Casser** : on découpe le texte en `L` colonnes (`L` = longueur de la clé). Chaque colonne est un César, et sa lettre la plus fréquente est sans doute un E : décalage = lettre − E. Si `L` est inconnue, on essaie de 2 à 10 et on garde le texte le plus lisible.

### RSA jouet

- **Clés** : `n = p × q`, `φ = (p − 1)(q − 1)`, puis `d` tel que `(e × d) mod φ = 1`.
- **Chiffrer** : `c = m^e mod n`. **Déchiffrer** : `m = c^d mod n`.
- **Casser** : on factorise `n` pour retrouver `p`, `q`, puis `d`. C'est possible ici car `n` est petit.

### Empreintes SHA-256

- Un texte ou un fichier donne une empreinte de 64 caractères hexadécimaux. Un seul octet modifié change toute l'empreinte.
- **Retrouver un mot de passe** : on hache les 26⁴ = 456 976 mots de `AAAA` à `ZZZZ` jusqu'à trouver la bonne empreinte.

### Empreintes digitales

- **Score** : on tourne la trace de −60° à 60° par pas de 3°. À chaque angle, on fait glisser son centre sur l'empreinte et on mesure la ressemblance. On garde le meilleur résultat (1 = identique).
- **Vérifier (1 contre 1)** : si le score dépasse le seuil, c'est le même doigt.
- **Identifier (1 contre N)** : on compare la trace à toute la base. Le meilleur score désigne le coupable s'il dépasse le seuil, sinon la réponse est `INCONNU`.
- **Seuil** : réglable, 0,60 par défaut. Trop bas, on accuse un innocent (fausse acceptation) ; trop haut, on rate le coupable (faux rejet).

## L'enquête

Une trace de doigt a été relevée sur une clé USB. Il faut trouver à qui elle appartient, puis déchiffrer le message avec la clé du coupable.

### 1. Comparer la trace

Code : [fingerprint.py](src/cryptobox/core/ciphers/fingerprint.py). La trace est comparée aux 49 empreintes, avec un **seuil de 0,60**.

| Rang | Empreinte | Score | Rang | Empreinte | Score | Rang | Empreinte | Score |
|---|---|---|---|---|---|---|---|---|
| 1 | **GLYCINE** | **0,890** | 18 | CORIANDRE | 0,323 | 35 | AMANDE | 0,238 |
| 2 | PIVOINE | 0,505 | 19 | NOYER | 0,312 | 36 | ORANGER | 0,236 |
| 3 | CYPRES | 0,464 | 20 | CITRON | 0,308 | 37 | EBENE | 0,225 |
| 4 | TULIPE | 0,453 | 21 | BASILIC | 0,305 | 38 | ACACIA | 0,225 |
| 5 | MELEZE | 0,443 | 22 | PIMENT | 0,302 | 39 | OLIVIER | 0,223 |
| 6 | CUMIN | 0,436 | 23 | FIGUIER | 0,301 | 40 | FUSAIN | 0,220 |
| 7 | HETRE | 0,431 | 24 | JASMIN | 0,286 | 41 | LAVANDE | 0,219 |
| 8 | BAMBOU | 0,410 | 25 | CERISIER | 0,285 | 42 | NOISETTE | 0,215 |
| 9 | BOULEAU | 0,405 | 26 | VANILLE | 0,284 | 43 | CANNELLE | 0,212 |
| 10 | MIMOSA | 0,396 | 27 | MUSCADE | 0,267 | 44 | COTON | 0,205 |
| 11 | TILLEUL | 0,394 | 28 | ANIS | 0,263 | 45 | TAMARIN | 0,198 |
| 12 | ROMARIN | 0,392 | 29 | SAFRAN | 0,262 | 46 | PLATANE | 0,197 |
| 13 | PEUPLIER | 0,385 | 30 | ORCHIDEE | 0,253 | 47 | PECHER | 0,190 |
| 14 | GINGEMBRE | 0,368 | 31 | MYRTILLE | 0,250 | 48 | SAPIN | 0,181 |
| 15 | POIVRIER | 0,360 | 32 | ERABLE | 0,247 | 49 | MENTHE | 0,175 |
| 16 | LILAS | 0,358 | 33 | SEQUOIA | 0,244 |  | |  |
| 17 | FRAMBOISE | 0,358 | 34 | CHENE | 0,242 |  | |  |

Seule **GLYCINE** (Team 34) dépasse le seuil, avec 0,890. La deuxième, PIVOINE, est loin derrière avec 0,505.

### 2. Le piège : le faux jumeau

![GLYCINE à gauche, HETRE à droite](docs/faux_jumeau.png)

À l'œil, HETRE (Team 47, à droite) ressemble beaucoup à GLYCINE (Team 34, à gauche) : même boucle, même centre, même triangle en bas à droite. On pourrait donc accuser la mauvaise personne.

La forme générale ne suffit pas : ce sont les détails des lignes (arrêts, bifurcations, espacement) qui rendent un doigt unique. Le score compare ces détails, et HETRE n'obtient que **0,431**, sous le seuil. Il est écarté.

Ce n'est pas non plus un faux doigt : dans ce cas, aucun score n'aurait dépassé 0,60.

### 3. Déchiffrer le message

Code : [vigenere.py](src/cryptobox/core/ciphers/vigenere.py). La clé est celle du coupable : `GLYCINE`.

```
BZSU IIIF EMWZAI RL RTIPI JP 45 BGOEIY AMWZ
EMKY : JG AHNKE L'GAG TGD JC. TR GUOC GAG
FUFPGS.
```

devient :

```
VOUS AVEZ TOURNE LA TRACE DE 45 DEGRES POUR
RIEN : LE SUJET N'EST PAS LA. LE CODE EST
BOUREK.
```

Le texte est lisible, ce qui confirme la clé et le coupable. **Le code est `BOUREK`.**

### 4. Bonus : où la trace a été prise

| Trace | Empreinte du coupable |
|---|---|
| ![Trace](docs/trace.png) | ![Empreinte annotée](docs/coupable_annote.png) |

- **Vert** : l'emplacement de toute la trace, retrouvée avec une rotation de −18°.
- **Rouge** : le centre de la trace, seule partie utilisée pour le score.

La trace vient du haut du doigt, autour du centre de la boucle.

### Refaire l'enquête

1. **Empreintes digitales → Identifier** : choisir `docs/trace.png`, puis **Lancer**.
2. **Vigenère → Déchiffrer** : coller le message avec la clé `GLYCINE`.
