import os
import matplotlib.pyplot as plt
from Algebre_secret import BlakleyScheme
from steganographie import chiffrement_xor, cacher_lsb_vert, extraire_lsb_vert, generer_image_couverture, calculer_psnr

# ==========================================
# APPLICATION AU PARTAGE D'UN SECRET CONCRET
# ==========================================

# 1. PARAMÈTRES ALGÉBRIQUES
p = 257
n, k = 4, 2
schema = BlakleyScheme(k, n, p)
matrice_publique = schema.matrice_pascal()

message_secret = "Voici la conclusion de mon TIPE !"
print(f"Message original chiffré : '{message_secret}'\n")

secrets_ascii = [ord(char) for char in message_secret]

# ==========================================
#  DISTRIBUTION
# ==========================================
parts_participant_1 = []
parts_participant_2 = []

for s in secrets_ascii:
    distribution = schema.distribuer_parts(s, matrice_publique)
    parts_participant_1.append(distribution[0][1])
    parts_participant_2.append(distribution[1][1])

# ==========================================
# SÉCURISATION ET STÉGANOGRAPHIE
# ==========================================

# On sécurise la part du participant 1 pour l'envoyer dans l'image
donnees_p1 = ",".join(map(str, parts_participant_1)).encode('utf-8')
cle_p1 = os.urandom(16)
chiffre_p1 = chiffrement_xor(donnees_p1, cle_p1)

image_originale = generer_image_couverture()
image_stego = cacher_lsb_vert(image_originale.copy(), chiffre_p1)

print("Traitement terminé : La part du Participant 1 est cachée dans l'image (Stego).")

# ==========================================
#  VALIDATION SCIENTIFIQUE
# ==========================================
print("\n--- ANALYSE DE LA DÉGRADATION DE L'IMAGE ---")
valeur_psnr = calculer_psnr(image_originale, image_stego)
print(f"PSNR mesuré : {valeur_psnr:.2f} dB")

if valeur_psnr > 40:
    print("-> Le PSNR est > 40 dB : La modification est mathématiquement indétectable à l'œil nu.")
else:
    print("-> Attention : Dégradation potentiellement visible.")

# ==========================================
# EXTRACTION ET DÉCODAGE
# ==========================================

print("\n--- DÉBUT DE L'EXTRACTION ---")

# Extraction physique depuis l'image stego
extrait_p1 = chiffrement_xor(extraire_lsb_vert(image_stego), cle_p1).decode('utf-8')
valeurs_y1 = list(map(int, extrait_p1.split(",")))
valeurs_y2 = parts_participant_2 # Le participant 2 fournit sa part directement

message_reconstruit = ""

for i in range(len(valeurs_y1)):
    parts_recues = [(1, valeurs_y1[i]), (2, valeurs_y2[i])]
    lettre_ascii = schema.reconstruction_solution(parts_recues, matrice_publique)
    message_reconstruit += chr(lettre_ascii)

print(f"Message décodé avec succès : '{message_reconstruit}'\n")

# ==========================================
# LA PREUVE VISUELLE
# ==========================================
print("Ouverture de la fenêtre de comparaison visuelle...")

fig, axs = plt.subplots(1, 2, figsize=(10, 5))

axs[0].imshow(image_originale)
axs[0].set_title("Image Originale (Couverture)")
axs[0].axis('off')

axs[1].imshow(image_stego)
axs[1].set_title(f"Image Stego (PSNR: {valeur_psnr:.2f} dB)")
axs[1].axis('off')

plt.tight_layout()
plt.show()



# ==========================================
# ÉTAPE 5 : EXPORTATION POUR LA PRÉSENTATION
# ==========================================
print("Sauvegarde des images")

# Sauvegarde au format PNG pour ne perdre aucune donnée (compression sans perte)
image_originale.save("image_originale.png")
image_stego.save("image_stego.png")

print("Images sauvegardées avec succès dans le dossier courant !")