text = """Package game du projet Snake-AI. Regroupe la logique du jeu : grille, serpent, environnement, rendu, etc."""
with open('game/__init__.py','w', encoding='utf-8') as f:
    f.write(text)
print('init file rewritten')
