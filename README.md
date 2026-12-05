# projet

Le fichier de code central qui fait tourner le programme est interface.py.

Pour faire une version standalone, j'ai utilisé cx_Freeze avec le fichier setup.py. 
Pour l'utiliser, il faut lancer la commande "python setup.py build" dans le répertoire Interface. 
Un dossier "build" se trouvera ensuite dans ce répertoire. 
Dans le dossier "build", il faudra copier le repertoire "abondances" qui contient un petit fichier texte pour faire fonctionner la version actuelle du programme. 
Il est nécessaire d'avoir une installation de python avec tout les modules nécessaires pour chaque système d'exploitation pour lequel on souhaite faire une version standalone. Jusqu'ici, seuls une version ubuntu et windows 10 ont été réalisées. 


# Bibliothèques python utilisées

* matplotlib
* tkinter
* pylab
* openpyxl
* numpy
* copy
* math

# Mise en place

## Environnement local avec uv (recommandé)

1. Installez [uv](https://docs.astral.sh/uv/) si nécessaire.
2. À la racine du dépôt : `uv sync` (crée `.venv` et installe les dépendances de `pyproject.toml`).
3. Lancez l’interface depuis le dossier `Interface` (les chemins relatifs vers `abondances/` le supposent) :

```bash
uv run python Interface/interface.py
```

Les fichiers `abondances/` et `spectrum_list.txt` sont résolus depuis la racine du dépôt. Vous n’avez plus besoin de lancer le programme depuis `Interface/`.

Tests :

```bash
uv sync --group dev
uv run pytest
```

Dépendances pip gérées par le projet : `matplotlib`, `numpy`, `openpyxl`. `tkinter` et la bibliothèque standard (`math`, `copy`, etc.) viennent avec Python.

Dans **Options → Information on Isotopes**, modifiez un élément puis **Validate**. Le fichier courant est enregistré (menu **File → Save as** pour un autre emplacement).

Pour construire un exécutable standalone : `uv sync --group build`, puis `uv run python setup.py build` dans `Interface`.

## Installation manuelle (historique)

Une installation Python 3.10 ou plus récente avec les modules listés ci-dessus reste possible. Lancez `interface.py` depuis le dossier `Interface`.

# Structure

Le dossier `abondances` contient le fichier des abondances naturelles. Le dossier `Interface` contient tout le code. Les nom des fichiers python sont explicites. Le fichier texte TO DO.txt contient mes petites notes prises pendant les réunions.

# Pour le futur

Pour ajouter des oxygènes suplémentaires, je pense qu'il faudrait les ajouter dans le fichier des abondances naturelles avec une abondance de 0.0 pour faciliter la vie des utilisateurs, cependant, toutes les opérations relatives à ce fichier telles que l'importation, l'utilisation des données qu'il contient, à la fois dans l'interface et dans les calculs doivent être revues pour s'assurer que cela ne procure aucun trouble.

Pour le calcul inverse, je pense qu'il pourrait être judicieux de faire une liste à puces contenant tout les choix possibles, et de modifier la transmission au calcul en accordance.

# Enfin

En cas de problème ou de doute, n'hésitez pas à me contacter par mail : m.lagny@laposte.net
