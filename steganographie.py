import numpy as np
from PIL import Image

# ==========================================
# CRYPTOGRAPHIE (XOR)
# ==========================================

def chiffrement_xor(data_bytes, key_bytes):
    """
    Applique l'opérateur XOR entre les données et la clé. La fonction sert à la fois pour chiffrer et déchiffrer.

    :param data_bytes: Les données (en octets) à chiffrer ou déchiffrer.
    :param key_bytes: La clé cryptographique (en octets).
    :return: Une chaîne d'octets (bytes) résultant de l'opération XOR.
    """
    result = bytearray()
    for i in range(len(data_bytes)):
        result.append(data_bytes[i] ^ key_bytes[i % len(key_bytes)])
    return bytes(result)


# ==========================================
# STÉGANOGRAPHIE (LSB Canal Vert)
# ==========================================

def cacher_lsb_vert(image, secret_bytes):
    """

    :param image: L'image de couverture (objet PIL.Image).
    :param secret_bytes: Le message secret sous forme d'octets (bytes).
    :return: Une nouvelle image (objet PIL.Image) contenant le secret caché dans le bit de poids faible (LSB) du canal
     vert de l'image.
    """

    #Conversion du secret en une chaîne de bits (0 et 1)

    bits_secret = ''.join(format(byte, '08b') for byte in secret_bytes)

    # On encode la taille du secret sur les 32 premiers bits


    taille_en_bits = format(len(bits_secret), '032b')
    bits_complets = taille_en_bits + bits_secret

    #Récupération des pixels de l'image (R, G, B)
    matrice_pixels = np.array(image)
    lignes, colonnes, canaux = matrice_pixels.shape

    if len(bits_complets) > lignes * colonnes:
        raise ValueError("L'image est trop petite pour cacher ce secret !")


    index_bit = 0

    for i in range(lignes):
        for j in range(colonnes):
            if index_bit < len(bits_complets):
                pixel_vert = matrice_pixels[i, j, 1]  # Index 1 = Canal Vert

                # (0= Rouge, 1= Vert et 2 = Bleu)

                #254 = 11111110. (pixel & 254) force le dernier bit à 0.
                nouveau_pixel_vert = (pixel_vert & 254) | int(bits_complets[index_bit])
                #On a fait 2 opérations avec les bits ici, d'abord on a forcé le premier nombre à avoir son dernier bit
                # à 0 grâce au & binaire, car 254 = 11111110 donc tous les bits sont inchangés à part le dernier enfin
                # on applique le ou binaire sur le résultat ce qui permet de cacher le secret dans notre dernier bit.

                matrice_pixels [i, j, 1] = nouveau_pixel_vert

                index_bit += 1
            else:
                break

    return Image.fromarray(matrice_pixels)


def extraire_lsb_vert(image_stego):
    """
    Extrait le secret caché dans le bit de poids faible (LSB) du canal vert.

    :param image_stego: L'image stéganographiée contenant le secret (objet PIL.Image).
    :return: Les octets (bytes) du message secret extraits de l'image.
    """
    matrice_pixels = np.array(image_stego)
    lignes, colonnes, canaux = matrice_pixels.shape

    bits_extraits = ""

    # On parcourt tous les pixels pour extraire les bits
    for i in range(lignes):
        for j in range(colonnes):
            pixel_vert = matrice_pixels[i, j, 1]

            bits_extraits += str(pixel_vert & 1)  # Récupère le dernier bit


    taille_secret = int(bits_extraits[:32], 2)  #Convertit en base 2 la taille de notre secret


    bits_secret = bits_extraits[32:32 + taille_secret]


    secret_bytes = bytearray()
    for i in range(0, len(bits_secret), 8):
        octet = bits_secret[i:i + 8]
        secret_bytes.append(int(octet, 2))

    return bytes(secret_bytes)


# ==========================================
# OUTIL : Générateur d'image de test
# ==========================================

def generer_image_couverture():
    """
    Crée un dégradé de couleurs pour servir d'image de couverture si aucune photo n'est fournie.

    :return: Une image de test (objet PIL.Image) de taille 200x200 pixels.
    """
    tableau = np.zeros((200, 200, 3), dtype=np.uint8)
    for i in range(200):
        for j in range(200):
            tableau[i, j] = [int(i * 1.2), int(j * 1.2), 150]
    return Image.fromarray(tableau)


def calculer_mse(image_orig, image_stego):
    """
    Calcule l'Erreur Quadratique Moyenne (MSE) entre l'image originale et l'image modifiée.
    :param image_orig: Image originale (PIL.Image)
    :param image_stego: Image stéganographiée (PIL.Image)
    :return: Valeur du MSE (float)
    """

    arr_orig = np.array(image_orig).astype(float)
    arr_stego = np.array(image_stego).astype(float)


    mse = np.mean((arr_orig - arr_stego) ** 2)
    return mse


def calculer_psnr(image_orig, image_stego):
    """
    Calcule le Peak Signal-to-Noise Ratio (PSNR) en décibels (dB).
    :param image_orig: Image originale (PIL.Image)
    :param image_stego: Image stéganographiée (PIL.Image)
    :return: Valeur du PSNR (float)
    """
    mse = calculer_mse(image_orig, image_stego)
    if mse == 0:
        return float('inf')  # Images identiques

    # Formule : 10 * log10( MAX^2 / MSE )
    max_pixel = 255.0
    psnr = 10 * np.log10((max_pixel ** 2) / mse)
    return psnr

