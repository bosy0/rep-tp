import random

def test_associativite(n_tests=1000000):
    """
    Teste si (x+y)+z == x+(y+z) pour des nombres flottants aléatoires.
    Retourne le pourcentage de cas où l'égalité est VRAIE.
    """
    egalites = 0
    
    for _ in range(n_tests):
        # Nombres flottants aléatoires dans une plage variée
        x = random.uniform(-1e10, 1e10)
        y = random.uniform(-1e10, 1e10)
        z = random.uniform(-1e10, 1e10)
        
        gauche = (x + y) + z
        droite = x + (y + z)
        
        if gauche == droite:
            egalites += 1
    
    pourcentage = 100 * egalites / n_tests
    return pourcentage

if __name__ == "__main__":
    pourcentage = test_associativite()
    print(f"Pourcentage de cas où (x+y)+z == x+(y+z) : {pourcentage:.2f}%")
    print(f"Pourcentage de cas où l'égalité est FAUSSE : {100 - pourcentage:.2f}%")
