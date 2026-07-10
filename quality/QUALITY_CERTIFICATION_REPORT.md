# Rapport de certification qualite - main.mart_credit_scoring

**Certifie par :** Membre 3 - Qualite des donnees
**Table certifiee :** main.mart_credit_scoring
**Resultat :** CLEAN - 55/55 tests qualite PASS, contrat de donnees applique

---

## 1. Resume executif

Le mart mart_credit_scoring (1000 clients, 13 colonnes) a ete audite selon 3 axes : completude, validite des valeurs, coherence inter-colonnes. Aucune anomalie detectee. Le dataset est certifie pret pour la consommation par Membre 4 (Machine Learning), a l'exception de l'absence de variable cible (voir section 5).

## 2. Couverture des tests

| Couche | Modele | Nb tests | Resultat |
|---|---|---|---|
| Staging | stg_clients | 12 | PASS 12/12 |
| Staging | stg_credit_history | 13 | PASS 13/13 |
| Mart | mart_credit_scoring | 28 | PASS 28/28 |
| Mart | tests singuliers (integrite globale) | 2 | PASS 2/2 |
| **Total** | | **55** | **PASS 55/55** |

Types de tests appliques :
- **Completude** : not_null sur toutes les colonnes (13/13)
- **Unicite** : client_id unique dans staging et mart
- **Validite de domaine** : accepted_values sur les 8 colonnes categorielles
- **Validite de plage** : within_range sur age (18-100), duree (1-120 mois), job_code (0-3)
- **Positivite metier** : positive_value sur montant, duree, mensualite
- **Integrite referentielle** : relationships - chaque client_id du mart existe dans stg_clients
- **Coherence de derivation** (test singulier) : amount_per_month = credit_amount / duration a 0.01 pres
- **Parite de volumetrie** (test singulier) : le mart contient exactement le meme nombre de lignes que raw_clients

## 3. Profil des donnees

- **Volumetrie** : 1000 clients, 0 doublon, 0 valeur nulle sur les 13 colonnes.
- **Age** : min 19, mediane 33, max 75.
- **Montant du credit** : min 250, mediane 2320, max 18424.
- **Duree** : min 4 mois, mediane 18 mois, max 72 mois.
- **Mensualite derivee** : min 24.06, mediane 130.34, max 2482.67.

Repartition des colonnes categorielles cles :

| job_level | n |
|---|---|
| skilled | 630 |
| unskilled_resident | 200 |
| highly_skilled | 148 |
| unskilled_non_resident | 22 |

| saving_accounts | n |
|---|---|
| little | 603 |
| none | 183 |
| moderate | 103 |
| quite rich | 63 |
| rich | 48 |

Aucune classe residuelle ou valeur hors-domaine detectee - coherent avec les tests accepted_values tous PASS.

## 4. Contrat de donnees

Le schema (13 colonnes, types, contraintes de nullabilite) est fige et applique techniquement via contract: {enforced: true}. Detail complet dans DATA_CONTRACT.md.

## 5. Limitation ouverte (non bloquante pour la certification, bloquante pour M4)

Le dataset German Credit ne contient pas de colonne cible (label risque/defaut de paiement). Ceci n'affecte pas la certification qualite des 13 colonnes existantes, qui sont toutes completes et valides. C'est une limitation du dataset source a traiter au niveau de l'equipe avant l'entrainement d'un modele (deux options documentees dans DATA_CONTRACT.md, section 4).

## 6. Reproductibilite

```bash
cd transformation/karar_credit_scoring
dbt run
dbt test
dbt docs generate && dbt docs serve --port 8081
```

## 7. Certification

Le dataset main.mart_credit_scoring est certifie clean et documente : tests qualite exhaustifs tous PASS, contrat de donnees applique, lineage documente, limitations connues explicitees.
