# Compte rendu : fine-tuning multimodal de Qwen2.5-VL-3B

> Les passages **[À COMPLÉTER]** dépendent de votre exécution (`resultats/comparaison.csv`, `erreurs_apres.csv`, `historique.png`).

## 1. Objectif et méthode

Extraire automatiquement les données d'une facture (image) sous forme de JSON structuré. Le modèle est spécialisé par **SFT** avec **LoRA** sur 240 factures ; 30 servent à la validation et 30 au test. Le même prompt et les mêmes factures de test sont utilisés avant et après.

- Matériel utilisé : **[À COMPLÉTER : GPU, VRAM, LoRA ou QLoRA]**
- Dataset utilisé : **[À COMPLÉTER : celui du professeur ou `generer_dataset.py`]**

## 2. Concepts

| Notion | Principe |
|---|---|
| Pré-entraînement continu | Poursuivre l'entraînement sur des textes bruts d'un domaine |
| SFT | Entraîner sur des paires question / réponse attendue |
| RLHF, DPO, PPO | Aligner le modèle sur des préférences. PPO est un algorithme de renforcement utilisé en RLHF ; DPO apprend directement des paires de réponses préférées / rejetées |
| Full fine-tuning | Tous les poids sont entraînés : coûteux en mémoire |
| PEFT | Seule une petite partie des paramètres est entraînée |

### Fine-tuning, LoRA, QLoRA, quantification, distillation

| Technique | Principe | Objectif | Entraînement ? |
|---|---|---|---|
| Fine-tuning | Ajuster les poids sur une tâche | Spécialiser le modèle | Oui |
| LoRA | Geler W et entraîner A et B : W' = W + (α/r)·BA | Réduire les paramètres à entraîner | Oui |
| QLoRA | LoRA sur un modèle de base quantifié en 4 bits (NF4) | Réduire la VRAM du fine-tuning | Oui |
| Quantification | Coder les poids sur moins de bits | Réduire l'empreinte mémoire | Pas forcément |
| Distillation | Un élève imite un professeur | Obtenir un modèle plus compact | Oui (l'élève) |

Ces techniques se combinent : on peut par exemple distiller vers un élève entraîné avec LoRA, puis le quantifier.

### Les trois types de distillation (professeur 72B vers élève 3B)

- **Hard (réponses)** : les réponses du professeur deviennent les données d'entraînement de l'élève. Simple, possible même via une API.
- **Soft (probabilités)** : l'élève minimise la divergence de Kullback-Leibler avec la distribution des tokens du professeur. Plus riche, mais demande l'accès aux logits et un vocabulaire compatible.
- **Feature (représentations)** : l'élève reproduit des couches internes du professeur. Demande l'accès au modèle, et une projection si les dimensions diffèrent.

## 3. Hyperparamètres

Le rôle de chaque hyperparamètre est détaillé dans la section 9 du notebook. Points essentiels : `r = 8` et `alpha = 16` (facteur 2), modules `q_proj` et `v_proj`, `learning_rate = 1e-4`, batch effectif de 4, 2 époques, soit 240 × 2 / 4 = 120 pas.

## 4. Résultats

| Métrique | Avant (%) | Après (%) | Gain (points) |
|---|---|---|---|
| JSON strict | [À COMPLÉTER] | | |
| Dates ISO | | | |
| Champs exacts | | | |
| Facture exacte | | | |
| Numéro exact | | | |
| TTC exact | | | |
| Lignes exactes | | | |

**Référence du cours** (ce ne sont pas mes résultats ; mêmes noms de métriques, mais « JSON strict » y est moins exigeant) :

| Métrique | Avant (%) | Après (%) | Gain (points) |
|---|---|---|---|
| JSON strict | 100,00 | 100,00 | 0,00 |
| Champs exacts | 98,47 | 99,75 | 1,29 |
| Facture exacte | 63,33 | 93,33 | 30,00 |
| Numéro exact | 100,00 | 100,00 | 0,00 |
| TTC exact | 100,00 | 100,00 | 0,00 |
| Lignes exactes | 73,33 | 93,33 | 20,00 |

Dans cette référence, « Facture exacte » progresse beaucoup plus que « Champs exacts » : une seule erreur sur une trentaine de champs suffit à rendre toute la facture fausse. Avec 30 factures de test, une facture vaut 3,33 points : les petits écarts sont donc à interpréter avec prudence.

**Interprétation de mes résultats :** [À COMPLÉTER]

## 5. Courbes d'apprentissage

![Historique](resultats/historique.png)

**[À COMPLÉTER : évolution des deux loss, meilleure époque, surapprentissage éventuel, stabilité du gradient]**

## 6. Exemples sur de nouvelles factures

**[À COMPLÉTER : un exemple tiré de `resultats/predictions_nouvelles.json`]**

## 7. Erreurs et difficultés

**[À COMPLÉTER à partir de `erreurs_apres.csv` : champs concernés, causes probables, difficultés techniques rencontrées]**

## 8. Améliorations possibles

- Diversifier les mises en page, scans, rotations et photos : ici toutes les factures se ressemblent, les scores ne prédisent donc pas ceux de factures réelles.
- Augmenter le jeu de test pour des scores plus fiables.
- Contrôler la cohérence : quantité × prix = montant, HT + TVA = TTC.
- Imposer un schéma JSON pendant la génération.
- Comparer plusieurs valeurs de `r`, de `learning_rate` et de modules ciblés.

## 9. Intégration dans une IA agentique

Le modèle fine-tuné devient un **outil** appelé par un agent :

1. l'agent reçoit une facture et appelle l'outil d'extraction ;
2. un contrôle vérifie le schéma et les totaux ; en cas d'écart, la facture part en validation humaine ;
3. le JSON validé est enregistré et indexé ;
4. un RAG multimodal permet ensuite d'interroger les factures.

La même démarche s'applique au diagnostic de pannes à partir de photos ou de captures d'écran d'équipements.
