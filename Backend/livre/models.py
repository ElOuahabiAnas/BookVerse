# livre/models.py
import hashlib
import os

from django.db import models
from django.dispatch import receiver
from django.db.models.signals import pre_save
from PyPDF2 import PdfReader
from rake_nltk import Rake
import nltk
from nltk.corpus import stopwords
from nltk.tokenize import word_tokenize
nltk.download('stopwords')
nltk.download('stopwords')
nltk.download('punkt')
nltk.download('punkt_tab')
def upload_to_book_folder(instance, filename):
    """
    Custom upload function to upload files to `images/book_<id>/`.
    """
    # Use book ID for folder path, or 'temp' before saving the instance
    folder_name = f"images/book_{instance.id if instance.id else 'temp'}"
    return os.path.join(folder_name, filename)

class Livre(models.Model):
    titre = models.CharField(max_length=200)
    couverture_path = models.ImageField(upload_to=upload_to_book_folder, blank=True, null=True)
    auteur = models.CharField(max_length=100)
    est_disponible = models.BooleanField(default=True)
    utilisateur = models.ForeignKey('utilisateur.Utilisateur', on_delete=models.CASCADE, related_name='livres')
    type = models.CharField(max_length=20, blank=True, null=True)

    class Meta:
        db_table = 'livre'

    @staticmethod
    def get_attributes():
        return [field.name for field in Livre._meta.fields]

    def to_dict(self):
        return {
            'id': self.id,
            'titre': self.titre,
            'couverture_path': self.couverture_path.url if self.couverture_path else None,
            # Use `.url` to get the file URL
            'auteur': self.auteur,
            'est_disponible': self.est_disponible,
            'utilisateur_id':self.utilisateur.id
        }

    @classmethod
    def serialize_to_json(cls, query):
        return [livre.to_dict() for livre in query]

class LivrePhysique(Livre):  # Inherits from Livre
    dimensions = models.CharField(max_length=100)
    poids = models.DecimalField(max_digits=10, decimal_places=2)
    stock_vente = models.IntegerField(default=0)
    stock_emprunt = models.IntegerField(default=0)
    prix_vente = models.DecimalField(max_digits=10, decimal_places=2)
    prix_emprunt_par_jour = models.DecimalField(max_digits=10, decimal_places=2)
    taux_amende = models.DecimalField(max_digits=5, decimal_places=2)
    vendus = models.IntegerField(default=0)
    empruntes = models.IntegerField(default=0)

    class Meta:
        db_table = 'livrePhysique'

    @staticmethod
    def get_attributes():
        return [field.name for field in LivrePhysique._meta.fields]

    def to_dict(self):
        base_dict = super().to_dict()  # Get the dictionary from the parent (Livre)
        base_dict.update({
            'dimensions': self.dimensions,
            'poids': str(self.poids),
            'stock_vente': self.stock_vente,
            'stock_emprunt': self.stock_emprunt,
            'prix_vente': str(self.prix_vente),
            'prix_emprunt_par_jour': str(self.prix_emprunt_par_jour),
            'taux_amende': str(self.taux_amende),
            'vendus': self.vendus,
            'empruntes': self.empruntes,
        })
        return base_dict

    @classmethod
    def serialize_to_json(cls, query):
        return [livre.to_dict() for livre in query]

def upload_book_numerique(instance, filename):
    """
    Custom upload function to upload files to `images/book_<id>/`.
    """
    # Use book ID for folder path, or 'temp' before saving the instance
    folder_name = f"livres_pdf/book_{instance.id if instance.id else 'temp'}"
    return os.path.join(folder_name, filename)

class LivreNumerique(Livre):
    path_livre_pdf = models.FileField(upload_to=upload_book_numerique, blank=True, null=True)
    prix_vente = models.DecimalField(max_digits=10, decimal_places=2)
    mots_cles = models.TextField(blank=True, null=True)

    class Meta:
        db_table = 'livreNumerique'

    @staticmethod
    def get_attributes():
        return [field.name for field in LivreNumerique._meta.fields]

    def to_dict(self):
        base_dict = super().to_dict()  # Get the dictionary from the parent (Livre)
        base_dict.update({
            'path_livre_pdf': self.path_livre_pdf.url if self.path_livre_pdf else None,  # Use `.url` for file URL
            'prix_vente': str(self.prix_vente),
        })


        return base_dict

    def extraire_texte_du_pdf(self):
        """
        Extrait le texte d'un fichier PDF associé au livre numérique.
        :return: Le contenu textuel du PDF.
        """
        if not self.path_livre_pdf:
            raise ValueError("Aucun fichier PDF associé à ce livre numérique.")

        texte_pdf = ""
        try:
            with self.path_livre_pdf.open('rb') as fichier_pdf:
                reader = PdfReader(fichier_pdf)
                for page in reader.pages:
                    texte_pdf += page.extract_text()
        except Exception as e:
            raise ValueError(f"Erreur lors de l'extraction du texte du PDF : {str(e)}")

        return texte_pdf

    def extraire_mots_cles(self):
        """
           Extrait les 10 mots-clés les plus pertinents du texte d'un PDF, les nettoie et les retourne sous forme de mots séparés par des virgules.
           """
        try:
            # Extraire le texte du PDF
            texte = self.extraire_texte_du_pdf().strip()

            # Vérifier si le texte extrait est vide
            if not texte:
                raise ValueError("Le texte extrait du PDF est vide.")

            # Initialiser RAKE pour l'extraction de mots-clés
            rake = Rake()
            rake.extract_keywords_from_text(texte)

            # Extraire les phrases clés et les nettoyer
            mots_cles_liste = rake.get_ranked_phrases()

            if not mots_cles_liste:
                raise ValueError("Aucun mot-clé pertinent n'a été extrait.")

            # Nettoyer les mots-clés (enlever les doublons et la ponctuation)
            mots_cles_propres = []
            for mot in mots_cles_liste[:10]:  # Limiter à 10 mots-clés
                mot = mot.lower().strip(",. -")  # Enlever ponctuation et espaces superflus
                if len(mot) > 2 and mot not in mots_cles_propres:  # Enlever les doublons et mots courts
                    mots_cles_propres.append(mot)

            # Créer une chaîne de mots-clés séparés par des virgules
            mots_cles_final = ", ".join(mots_cles_propres)

            return mots_cles_final

        except Exception as e:
            # Gérer les erreurs (par exemple, si le PDF est vide ou si aucun mot-clé n'a été trouvé)
            return f"Erreur : {str(e)}"
    def sauvegarder_mots_cles(self):
        """
        Extrait et sauvegarde les mots-clés si le type est "article".
        """
        if self.type == "article":
            texte_pdf = self.extraire_texte_du_pdf()  # Extraire le texte du PDF
            try:
                mots_cles = self.extraire_mots_cles()  # Remplacez par la méthode qui plante
                print("Extraction réussie:", mots_cles)
            except Exception as e:
                print("Erreur exacte:", str(e))
                raise
            self.mots_cles = mots_cles  # Sauvegarder les mots-clés dans le champ
        else:
            self.mots_cles = None  # Si ce n'est pas un article, les mots-clés restent null
        self.save()

    @classmethod
    def serialize_to_json(cls, query):
        return [livre.to_dict() for livre in query]

class Category(models.Model):
    nom = models.CharField(max_length=255)

    class Meta:
        db_table = 'category'

    @staticmethod
    def get_attributes():
        return [field.name for field in Category._meta.fields]

    def to_dict(self):
        return {
            'id': self.id,
            'nom': self.nom,
        }

    @classmethod
    def serialize_to_json(cls, query):
        return [category.to_dict() for category in query]


class LivreCategory(models.Model):
    livre = models.ForeignKey(Livre, on_delete=models.CASCADE)
    category = models.ForeignKey(Category, on_delete=models.CASCADE)

    class Meta:
        db_table = 'livreCategory'

    @staticmethod
    def get_attributes():
        return [field.name for field in LivreCategory._meta.fields]

    def to_dict(self):
        return {
            'id': self.id,
            'livre_id': self.livre.id,
            'category_id': self.category.id,
        }

    @classmethod
    def serialize_to_json(cls, query):
        return [livre_category.to_dict() for livre_category in query]
