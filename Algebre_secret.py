import random
# ==========================================
# FONCTIONS UTILES
# ==========================================

def verif_distinct(L):
    """
    :param L: liste d'éléments quelconque, à priori ici une list de int
    :return: vérifie si tous les éléments de L sont distincts
    """
    if len(L) <= 1:
        return True
    if L[0] not in L[1:]:
        return verif_distinct(L[1:])
    return False


def tri_rapide(liste_tuples):
    """
    :param liste_tuples: une liste de tuples
    :return: Une liste de tuple triée en fonction des éléments en première coordonnées.
    """
    if len(liste_tuples) <= 1:
        return liste_tuples
    pivot = liste_tuples[0]
    petits = [x for x in liste_tuples[1:] if x[0] <= pivot[0]]
    grands = [x for x in liste_tuples[1:] if x[0] > pivot[0]]
    return tri_rapide(petits) + [pivot] + tri_rapide(grands)

# ==========================================
# CLASSE 1 : VISION ALGÉBRIQUE (SHAMIR)
# ==========================================

class ShamirScheme:
    def __init__(self, k, n, p):
        self.k = k
        self.n = n
        self.p = p

    def init_poly_alea(self, s):
        """
        :param s: Secret, c'est à dire notre coefficient constant
        :return: Renvoie un polynôme aux coefficients aléatoires, avec le secret en terme constant
        """
        poly = [0] * self.k
        poly[0] = s
        for i in range(1, self.k):
            poly[i] = random.randint(0, self.p - 1)
        return poly

    def eval_poly(self, poly, X):
        """
        :param poly: polynôme représenté par une liste
        :param X: entier naturel en qui notre polynôme est évalué
        :return: L'évaluation de poly en X modulo p
        """
        result = 0
        for i in range(len(poly) - 1, -1, -1):
            result = (result * X + poly[i]) % self.p
        return result

    def generer_parts(self, s):
        """
        :param s: Notre secret
        :return: SC, liste des parts sous forme de tuples (x, y)
        """
        poly = self.init_poly_alea(s)
        SC = []
        for i in range(1, self.n + 1):
            SC.append((i, self.eval_poly(poly, i)))
        return SC

    def lagrange_polynome(self, L_x, j, X):
        """
        :param L_x: Liste des abscisses (x) DISTINCTES
        :param j: un entier inférieur à len(L_x)
        :param X: entier naturel en qui on évalue le polynôme de base
        :return: Evalue le j-ème polynôme de base de Lagrange au point X
        """
        assert (verif_distinct(L_x))
        numerateur = 1
        denominateur = 1
        for i in range(len(L_x)):
            if i == j:
                continue
            numerateur = (numerateur * (X - L_x[i])) % self.p
            denominateur = (denominateur * (L_x[j] - L_x[i])) % self.p

        try:
            inv_denominateur = pow(denominateur, -1, self.p)
        except ValueError:
            print("Erreur : Dénominateur non inversible") #Pas censé arrivé.
            return 0

        return (numerateur * inv_denominateur) % self.p

    def reconstruction_solution(self, parts):
        """
        :param parts: Liste de parts, format [(x1, y1), ..., (xk, yk)]
        :return: Le secret s reconstruit
        """
        L_x = [part[0] for part in parts]
        L_y = [part[1] for part in parts]

        s = 0
        for i in range(self.k):
            M_i = self.lagrange_polynome(L_x, i, 0)
            s = (s + L_y[i] * M_i) % self.p

        return s


# ==========================================
# CLASSE 2 : VISION GÉOMÉTRIQUE (BLAKLEY)
# ==========================================

class BlakleyScheme:
    def __init__(self, k, n, p):
        self.k = k
        self.n = n
        self.p = p

    def matrice_vandermonde(self, L_x):
        """
        :param L_x: Liste des abscisses (x_1, x_2, ..., x_n) qui doivent être différents
        :return: La matrice de Vandermonde V de taille n x k, modulo p
        """
        V = [[0] * self.k for _ in range(self.n)]
        for i in range(self.n):
            for j in range(self.k):
                V[i][j] = (L_x[i] ** j) % self.p
        return V

    def gauss_modulaire(self, M, Y):
        """
        :param M: Matrice carrée (k x k) des coefficients extraite de la matrice publique
        :param Y: Vecteur colonne de taille k (contenant les parts y_i)
        :return: Le vecteur X (taille k) solution du système M * X = Y modulo self.p
        """
        k = len(M)
        A = [M[i] + [Y[i]] for i in range(k)]

        for i in range(k):
            pivot = A[i][i]
            inv_pivot = pow(pivot, -1, self.p)
            for j in range(i, k + 1):
                A[i][j] = (A[i][j] * inv_pivot) % self.p

            for row in range(k):
                if row != i:
                    factor = A[row][i]
                    for col in range(i, k + 1):
                        A[row][col] = (A[row][col] - factor * A[i][col]) % self.p

        return [row[-1] for row in A]

    def distribuer_parts_depuis_vecteur(self, vecteur_A, matrice_M):
        """
        :param vecteur_A: Le vecteur colonne contenant le secret et l'aléa
        :param matrice_M: La matrice publique de taille n x k
        :return: SC, liste des parts sous forme de tuples (id, y_i)
        """
        SC = [(0, 0)] * self.n
        for i in range(self.n):
            somme_y = 0
            for j in range(self.k):
                somme_y = (somme_y + matrice_M[i][j] * vecteur_A[j]) % self.p
            SC[i] = (i + 1, somme_y)
        return SC

    def distribuer_parts(self, s, matrice_M):
        """
        :param s: Le secret à partager
        :param matrice_M: La matrice publique de taille n x k
        :return: SC, liste des parts sous forme de tuples (id, y_i)
        """

        vecteur_A = [s] + [random.randint(0, self.p - 1) for _ in range(self.k - 1)]
        return self.distribuer_parts_depuis_vecteur(vecteur_A, matrice_M)

    def reconstruction_solution(self, parts, matrice_M):
        """
        :param parts: Liste de parts, format [(id1, y1), ..., (idk, yk)]
        :param matrice_M: La matrice publique complète de taille n x k
        :return: Le secret s reconstruit
        """
        parts_Y_recues = [part[1] for part in parts]
        indices = [part[0] - 1 for part in parts]

        M_sub = [matrice_M[i] for i in indices]
        vecteur_P_retrouve = self.gauss_modulaire(M_sub, parts_Y_recues)

        return vecteur_P_retrouve[0]

    def matrice_pascal(self):
        """
        :return: La matrice publique M de taille n x k qui est la matrice de Pascal (modulo p)
        """
        M = [[1] * self.k for _ in range(self.n)]

        for i in range(1 , self.n):

            for j in range(1 , self.k):

                M[i][j]= (M[i][j-1] + M[i-1][j] )% self.p

        return M





# ==========================================
# EXÉCUTION DES TESTS
# ==========================================



if __name__ == "__main__":

    # ----------------------------------------------------
    # TEST 1 : LE SCHÉMA DE SHAMIR ORIGINEL (Première image)
    # ----------------------------------------------------
    s = 9999
    n = 15
    k = 8
    p = 104729

    print(f"--- TEST SHAMIR (k={k}, n={n}, p={p}) ---")
    print(f"Le secret original est : {s}\n")



    shamir = ShamirScheme(k, n, p)
    parts = shamir.generer_parts(s)

    print("Les parts distribuées sont :")
    for part in parts:
        print(f"Participant {part[0]} reçoit : {part[1]}")



    parts_pour_reconstruction = [0] * k
    ami = [i for i in range(n)]


    for i in range(k):
        z = random.randint(0, len(ami) - 1)
        parts_pour_reconstruction[i] = parts[ami[z]]
        ami.pop(z)


    parts_pour_reconstruction = tri_rapide(parts_pour_reconstruction)


    print(f"\nOn tente de reconstruire avec les parts : {parts_pour_reconstruction}")

    secret_retrouve = shamir.reconstruction_solution(parts_pour_reconstruction)
    print(f"Le secret reconstruit est : {secret_retrouve}")

    if secret_retrouve == s:
        print("-> SUCCÈS : Le secret a été parfaitement reconstruit !")
    else:
        print("-> ECHEC : Le secret n'a pas été reconstruit")

    print("\n\n")

    # ----------------------------------------------------
    # TEST 2 : PREUVE D'UNIFICATION (Deuxième image de test)
    # ----------------------------------------------------
    s_uni = 42
    p_uni = 257
    n_uni = 4
    k_uni = 3

    # Initialisation de nos deux classes distinctes
    shamir_uni = ShamirScheme(k_uni, n_uni, p_uni)
    blakley_uni = BlakleyScheme(k_uni, n_uni, p_uni)

    polynome_secret = shamir_uni.init_poly_alea(s_uni)

    #On garde le même polynome et vecteur de Fp^k, c'est une sorte d'abus de notation mais on profite qu'on les a
    # modéliser de la même manière

    print("======================================================")
    print(f"Polynôme généré (Vecteur A) : {polynome_secret}")

    print("\n[Visualisation des équations générées par les deux visions]")
    L_x_test = [1, 2, 3, 4]

    # Appel de la matrice via la nouvelle classe Blakley
    V_test = blakley_uni.matrice_vandermonde(L_x_test)

    for i in range(n_uni):
        x = L_x_test[i]
        eq_poly = f"{polynome_secret[0]} + {polynome_secret[1]}*({x}) + {polynome_secret[2]}*({x}^2)"
        eq_matrice = f"{V_test[i][0]}*({polynome_secret[0]}) + {V_test[i][1]}*({polynome_secret[1]}) + {V_test[i][2]}*({polynome_secret[2]})"

        print(f"\nParticipant {x} :")
        print(f"Vision Shamir (Évaluation P({x}))  : y = {eq_poly}")
        print(f"Vision Blakley (Vandermonde * A) : y = {eq_matrice}")


    parts_shamir = [(0, 0)] * n_uni
    for i in range(n_uni):
        x = i + 1
        parts_shamir[i] = (x, shamir_uni.eval_poly(polynome_secret, x))
    parts_matrice = blakley_uni.distribuer_parts_depuis_vecteur(polynome_secret, V_test)



    print("\n--- COMPARAISON DES RÉSULTATS FINAUX ---")
    print(f"Parts via Horner (Shamir pur)      : {parts_shamir}")
    print(f"Parts via Matrice (Blakley unifié) : {parts_matrice}")

    if parts_shamir == parts_matrice:
        print("\n-> SUCCÈS : L'évaluation polynomiale et la multiplication matricielle donnent exactement les mêmes parts !")


