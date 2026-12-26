# Fine-tuning multimodal : extraction de factures en JSON

Fine-tuning de `Qwen/Qwen2.5-VL-3B-Instruct` avec LoRA / QLoRA pour transformer l'image d'une facture en JSON structuré.
TP réalisé d'après le cours *Fine Tuning Multi Modal des LLMs* de Mohamed Youssfi (ENSET Mohammedia).

| Fichier | Rôle |
|---|---|
| `factures_fine_tuning_multimodal.ipynb` | Notebook complet et commenté |
| `generer_dataset.py` | Génère 300 factures fictives si `factures/` est absent |
| `nouvelles_factures/` | 3 factures jamais vues, pour le test final |
| `resultats/` | Courbes, scores, prédictions et adaptateur (créé par le notebook) |
| `COMPTE_RENDU.md` | Synthèse du TP |

## Matériel

Un GPU est nécessaire en pratique : NVIDIA (CUDA) ou Apple Silicon (MPS). Sous 12 Go de VRAM, le notebook passe seul en QLoRA 4 bits. Sans GPU, utiliser Google Colab.

## Exécution dans VS Code

1. Installer Python 3.11 à 3.13 et les extensions VS Code **Python** et **Jupyter**.
2. Ouvrir ce dossier, puis un terminal :

   ```bash
   python -m venv .venv
   .venv\Scripts\activate          # Windows
   source .venv/bin/activate       # macOS / Linux
   ```

3. **GPU NVIDIA sous Windows uniquement** : installer PyTorch avec la commande CUDA donnée par <https://pytorch.org/get-started/locally/>.
4. Installer le reste :

   ```bash
   pip install -r requirements.txt
   ```

5. Ouvrir le notebook, choisir le noyau `.venv` en haut à droite.
6. Mettre `RAPIDE = True` et cliquer sur **Run All** pour un essai court.
7. Remettre `RAPIDE = False`, **Restart**, puis **Run All** pour les vrais résultats.

Pour utiliser le dataset du professeur, placer son dossier `factures/` (avec `images/`, `train.jsonl`, `validation.jsonl`, `test.jsonl`) à la racine avant l'exécution.

## Exécution sur Google Colab (sans GPU local)

Après avoir poussé le projet sur GitHub, créer un notebook Colab, choisir *Exécution > Modifier le type d'exécution > GPU*, puis :

```python
!git clone https://github.com/VOTRE_COMPTE/fine-tuning-factures.git
%cd fine-tuning-factures
!pip install -q -r requirements.txt
!jupyter nbconvert --to notebook --execute --inplace --ExecutePreprocessor.timeout=-1 factures_fine_tuning_multimodal.ipynb
!rm -rf resultats/checkpoints && zip -qr resultats.zip resultats factures_fine_tuning_multimodal.ipynb
from google.colab import files; files.download("resultats.zip")
```

Décompresser `resultats.zip` dans le dossier local : on récupère le notebook exécuté et `resultats/`. (Dépôt privé : `git clone` demandera une authentification.)

## Problèmes fréquents

| Symptôme | Solution |
|---|---|
| `device` vaut `cpu` avec une carte NVIDIA | PyTorch installé sans CUDA : refaire l'étape 3 avec `--force-reinstall` |
| `CUDA out of memory` | Mettre `QLORA = True`, fermer les autres notebooks, ou réduire `768` à `512` dans `charger_processeur` |
| `ModuleNotFoundError` | Mauvais noyau : choisir `.venv` |
