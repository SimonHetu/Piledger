# PiLedger
PiLedger est un logiciel de comptabilité en ligne de commande.  
Il permet de **valider**, **analyser** et **générer des rapports** financiers à partir de fichiers CSV.

- **check**  
  Vérifie l’intégrité du journal(json) :
  - Types de comptes valides (`actif`, `passif`, `revenu`, `dépense`)  
  - Transactions équilibrées (somme = 0)  
  - Comptes référencés existants

- **balancesheet**  
  Génère un **bilan** (actif et passif) à partir des données.

- **incomestatement**  
  Génère un **compte de résultat** (revenus et dépenses) filtré par année.
