# CryptoBox

A cryptographic toolbox designed to explore and implement cybersecurity concepts through secure encryption and decryption mechanisms.

Boîte à outils de cryptographie classique avec une interface desktop sombre (PySide6).
**TP 1 · brique 1 : le message à trois couches** — César (avec force brute), substitution, transposition par colonnes.
**TP 2 · brique 2 : Vigenère** — chiffrer / déchiffrer, et casser la clé (longueur connue ou inconnue).
Tous les algorithmes sont codés à la main, sans bibliothèque de cryptographie.

## Installation

Python 3.9 ou plus récent (3.10+ recommandé : les dernières versions de PySide6 l'exigent).

Windows (PowerShell) :

```powershell
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

macOS / Linux :

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Lancement

```bash
python main.py
```

## Tests

```bash
pytest
```

## Utilisation

Chaque outil a sa page (sidebar à gauche, ou cartes du dashboard) :

1. Saisir le message (lettres A–Z, sans espaces ni accents ; le bouton **Nettoyer** convertit un texte libre).
2. Saisir la clé, choisir **Chiffrer** / **Déchiffrer**, puis **Lancer** (ou `Ctrl + Entrée`).
3. **Copier** le résultat en un clic, **Effacer** pour tout réinitialiser, consulter les **Étapes**.

- **César** : mode **Force brute** → les 25 clés sont testées et notées (fréquences et bigrammes du français) ; seule la meilleure candidate est affichée avec sa clé `k`. Les 24 autres sont dans un panneau repliable (clic sur une ligne = copier).
- **Substitution** : validation de la clé en direct (lettres manquantes / en double), bouton **Aléatoire**, table de correspondance surlignée.
- **Transposition** : grille animée (écriture, rangs alphabétiques, lecture) ; **Rejouer** / **Passer à la fin**.
- **Vigenère** : le message est un texte libre (espaces, chiffres et ponctuation conservés). Mode **Casser** : coller le chiffré, choisir la longueur de clé L (ou **Inconnue**), **Lancer** → la clé apparaît dans le badge, le texte déchiffré dans le résultat, et les **Étapes** détaillent chaque colonne.

## Conventions

- Messages : majuscules A–Z uniquement. César : `C = (M + k) mod 26`.
- Substitution : A → 1re lettre de la clé, B → 2e, etc.
- Vigenère : `C = (M + K) mod 26`, `M = (C − K) mod 26` (A = 0 … Z = 25). Texte mis en majuscules et sans accents (`Clé à l'école` → `CLE A L'ECOLE`) ; espaces, chiffres et ponctuation recopiés ; la clé n'avance que sur les lettres. Exemples : clé `CLE` : `ATTAQUE A L'AUBE` → `CEXCBYG L P'CFFG` ; clé `TP` : `LA CLE, 14H` → `EP VAX, 14W`.
- Transposition : message écrit en lignes sous le mot-clé, dernière ligne complétée par des `X`, colonnes lues de haut en bas dans l'ordre alphabétique (lettres répétées : la plus à gauche d'abord).

## Le casseur de Vigenère

Code : `core/analysis/vigenere_breaker.py` (pur Python, sans bibliothèque).

**Longueur L connue** (`break_with_length`)

1. On ne garde que les lettres du chiffré (`letters_only`).
2. On découpe en L colonnes : `colonne i = lettres[i::L]` (lettres 1, 1+L, 1+2L…).
3. Toutes les lettres d'une colonne ont été chiffrées avec la même lettre de clé : chaque colonne est donc un simple César. Sa lettre la plus fréquente est (très probablement) un E chiffré.
4. Décalage = cette lettre − E, modulo 26 → la lettre de clé est la lettre de rang décalage.
5. On assemble les L lettres et on déchiffre avec le module de la partie A pour vérifier.

Contrôle : pour chaque colonne on calcule aussi le décalage qui minimise le χ² par rapport aux fréquences du français. Si les deux méthodes divergent, l'outil l'indique (une colonne courte peut avoir un pic trompeur sur A ou S).

**Longueur inconnue** (`break_unknown_length`, bonus)

On casse avec chaque L de 2 à 10, puis on note la lisibilité du texte obtenu (fréquences des lettres et bigrammes du français, `scoring.py`). La bonne longueur et ses multiples donnent du français, les autres du charabia : on retient la plus petite L dont le score atteint le meilleur. L'indice de coïncidence moyen des colonnes est affiché en complément (≈ 0,078 en français, ≈ 0,038 au hasard).

## Architecture

```
src/cryptobox/
├── core/            # logique pure, AUCUNE dépendance à Qt
│   ├── ciphers/     # base.py, caesar.py, substitution.py, transposition.py, vigenere.py
│   ├── analysis/    # scoring de lisibilité, force brute César, casseur Vigenère
│   ├── validation.py, errors.py, models.py, alphabet.py, registry.py
└── ui/
    ├── theme/       # palette, polices, style.qss
    ├── animations/  # fondus, transition de pages, machine à écrire
    ├── components/  # cartes, boutons, sidebar, toast, grille, table…
    └── pages/       # une page par outil (héritent de base_page.py)
tests/core/          # tests unitaires du noyau
```

## Ajouter un algorithme (TP suivants)

1. `core/ciphers/mon_algo.py` : classe héritant de `Cipher` + tests dans `tests/core/`.
2. L'enregistrer dans `core/registry.py`.
3. `ui/pages/mon_algo_page.py` (hériter de `BasePage`, surcharger `build_inputs` en y créant `self.key_edit` ; `read_key` n'est à surcharger que pour une clé non textuelle). Les aides communes (`section`, `field_label`, `scroll_body`, `set_prop`) sont dans `ui/utils.py`.
4. Ajouter une ligne dans `ui/pages/__init__.py` (`PAGES`) : sidebar et dashboard se mettent à jour seuls.

## Polices (optionnel)

Déposer `Inter` et `JetBrains Mono` (`.ttf`) dans `src/cryptobox/ui/theme/fonts/` ; sinon Segoe UI / Consolas sont utilisées.

## Utiliser le noyau sans interface

```python
from cryptobox.core.ciphers.caesar import CaesarCipher
print(CaesarCipher().encrypt("BONJOUR", 3).text)   # ERQMRXU
```
