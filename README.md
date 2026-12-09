# CryptoBox

A cryptographic toolbox designed to explore and implement cybersecurity concepts through secure encryption and decryption mechanisms.

Boîte à outils de cryptographie classique avec une interface desktop sombre (PySide6).
**TP 1 · brique 1 : le message à trois couches** — César (avec force brute), substitution, transposition par colonnes.
**TP 2 · brique 2 : Vigenère** — chiffrer / déchiffrer, et casser la clé (longueur connue ou inconnue).
**TP 3 · brique 3 : RSA jouet et empreintes SHA-256** — RSA codé à la main (clés, chiffrement, cassage), empreintes de textes et de fichiers, force brute d'un mot de passe.
Tous les chiffrements sont codés à la main, sans bibliothèque de cryptographie ; seul SHA-256 utilise `hashlib` (bibliothèque standard), comme demandé.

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

## Utilisation

Chaque outil a sa page (sidebar à gauche, ou cartes du dashboard) :

1. Saisir le message (lettres A–Z, sans espaces ni accents ; le bouton **Nettoyer** convertit un texte libre).
2. Saisir la clé, choisir **Chiffrer** / **Déchiffrer**, puis **Lancer** (ou `Ctrl + Entrée`).
3. **Copier** le résultat en un clic, **Effacer** pour tout réinitialiser, consulter les **Étapes**.

- **César** : mode **Force brute** → les 25 clés sont testées et notées (fréquences et bigrammes du français) ; seule la meilleure candidate est affichée avec sa clé `k`. Les 24 autres sont dans un panneau repliable (clic sur une ligne = copier).
- **Substitution** : validation de la clé en direct (lettres manquantes / en double), bouton **Aléatoire**, table de correspondance surlignée.
- **Transposition** : grille animée (écriture, rangs alphabétiques, lecture) ; **Rejouer** / **Passer à la fin**.
- **RSA jouet** : le message est un mot (`BSD`) ou des nombres séparés par des espaces (`1 2 27`).
  - **Chiffrer** : saisir p, q, e → n, φ et d sont calculés (dans les **Étapes**) et chaque lettre/nombre est chiffré.
  - **Déchiffrer** : saisir la clé privée (n, d) et la suite de nombres → le mot.
  - **Casser** : saisir seulement la clé publique (n, e) → p, q et d sont retrouvés et le message est déchiffré.
- **Empreintes SHA-256** : le texte est haché exactement tel quel (pas de mise en majuscules ; le texte vide est accepté).
  - **Fichiers** (en bas de page) : choisir un fichier A pour obtenir son empreinte, puis un fichier B → **Identiques** ou **Modifiés**.
  - **Retrouver le mot de passe** : coller l'empreinte d'un mot de 4 lettres majuscules → l'outil essaie AAAA … ZZZZ.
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

## RSA jouet

Code : `core/ciphers/rsa.py`, sans `pow(m, e, n)` ni bibliothèque.

1. **Clés** (`make_keys`) : `n = p × q`, `φ = (p − 1) × (q − 1)`, vérification `n > 25`.
2. **Vérifier e** (`is_valid_e`) : aucun nombre k de 2 à e ne doit diviser à la fois e et φ.
3. **Trouver d** (`find_d`) : on essaie d = 1, 2, 3… jusqu'à `(e × d) mod φ = 1`.
4. **Puissance modulaire** (`power_mod`) : `r = 1`, puis e fois `r = (r × m) mod n`.
5. **Chiffrer** : `c = power_mod(m, e, n)` ; **déchiffrer** : `m = power_mod(c, d, n)`. Chaque lettre (A = 0 … Z = 25) est traitée seule : `BSD` → `1 18 3` → `1 2 27`.
6. **Casser** (`factor`, `crack`) : on essaie les diviseurs k = 2, 3, 4… de n ; le premier donne p, et q = n / p. On recalcule φ et d, puis on déchiffre.

Exemples vérifiés : p = 5, q = 11, e = 3 → n = 55, φ = 40, d = 27 ; 9 → 14 ; `BSD` → `1 2 27` ; p = 61, q = 53, e = 17 → n = 3233, d = 2753, 65 → 2790.

## Empreintes SHA-256

Code : `core/ciphers/sha256.py`, avec `hashlib`.

- **Texte** (`hash_text`) : `hashlib.sha256(texte.encode("utf-8")).hexdigest()`.
- **Fichier** (`hash_file`) : le fichier est lu en binaire par blocs de 64 Ko, chaque bloc alimente la même empreinte.
- **Comparer** : deux fichiers sont identiques si leurs empreintes sont égales ; un seul octet modifié change toute l'empreinte.
- **Mot de passe** (`find_password`) : `itertools.product` énumère les 26⁴ = 456 976 mots AAAA … ZZZZ ; on hache chacun et on garde celui dont l'empreinte est la cible (moins d'une seconde).

Exemples vérifiés : `abc` → `ba7816bf…f20015ad` ; texte vide → `e3b0c442…7852b855` ; `BSD` → `49d9777d…3f266d93`.

## Architecture

```
src/cryptobox/
├── core/            # logique pure, AUCUNE dépendance à Qt
│   ├── ciphers/     # base.py, caesar.py, substitution.py, transposition.py, vigenere.py, rsa.py, sha256.py
│   ├── analysis/    # scoring de lisibilité, force brute César, casseur Vigenère
│   ├── validation.py, errors.py, models.py, alphabet.py, registry.py
└── ui/
    ├── theme/       # palette, polices, style.qss
    ├── animations/  # fondus, transition de pages, machine à écrire
    ├── components/  # cartes, boutons, sidebar, toast, grille, table…
    └── pages/       # une page par outil (héritent de base_page.py)
```

## Ajouter un algorithme (TP suivants)

1. `core/ciphers/mon_algo.py` : classe héritant de `Cipher`.
2. L'enregistrer dans `core/registry.py`.
3. `ui/pages/mon_algo_page.py` (hériter de `BasePage`, surcharger `build_inputs` en y créant `self.key_edit` ; `read_key` n'est à surcharger que pour une clé non textuelle). Les aides communes (`section`, `field_label`, `scroll_body`, `set_prop`) sont dans `ui/utils.py`.
4. Ajouter une ligne dans `ui/pages/__init__.py` (`PAGES`) : sidebar et dashboard se mettent à jour seuls.

## Polices (optionnel)

Déposer `Inter` et `JetBrains Mono` (`.ttf`) dans `src/cryptobox/ui/theme/fonts/` ; sinon Segoe UI / Consolas sont utilisées.

## Utiliser le noyau sans interface

```python
from cryptobox.core.ciphers.caesar import CaesarCipher
print(CaesarCipher().encrypt("BONJOUR", 3).text)   # ERQMRXU

from cryptobox.core.ciphers.rsa import RsaCipher
print(RsaCipher().decrypt("1 2 27", ("55", "27")).text)   # BSD
```
