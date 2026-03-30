from decimal import Decimal
from pathlib import Path
from .iter_reader import IterTxn, IterAccount
from piledger.ui_manager import UiManager

VALID_TYPES = {"actif", "passif", "revenu", "dépense", "capitaux propres"}
EPS = Decimal("0.001")


def check(accounts_csv: list[Path], transactions_csv: list[Path]) -> None:
    """
    - Validation stricte (sensible à la casse) des comptes et transactions
    - Chaque posting référence un compte existant (nom exact)
    - Chaque transaction est équilibrée à EPS
    - Lecture via IterAccount/IterTxn; plusieurs fichiers supportés.
    """
    acc_names_set: set[str] = set()
    with IterAccount(accounts_csv) as iter_account:
        for acc in iter_account:
            if acc.type not in VALID_TYPES:
                raise SystemExit(
                f"Type de compte invalide: {acc.type!r} for account {acc.name!r}(id {acc.id})."
            )
            acc_names_set.add(acc.name)
    
    # Itère les transactions et les valide 
    try:
        with IterTxn(transactions_csv) as iter_txn:
            for txn in iter_txn:
                # La somme des postings d'une transaction doit équivaloir à 0
                
                total = sum(Decimal(p.montant) for p in txn.postings)
                
                # La transaction doit balancer selon la tolérance EPS
                if abs(total) > EPS:
                    raise ValueError(
                        f"Transaction {txn.id} non équilibrée (total = {total})."
                    )
                # Tout les postings doivent referencer un nom de compte connu
                for p in txn.postings:
                    if p.account_name not in acc_names_set:
                        raise SystemExit(
                            f" Compte inconnu {p.account_name!r} dans la transaction {txn.id}."
                        )
            
    except Exception as e:
        raise e
    #raise SystemExit(f"Transaction {txn.id}: montant invalide ({e})")

    # Pretty Printing with UiManager
    UiManager.spin(0.5, message="Validating files...")
    UiManager.print(":white_check_mark: All check passed", color="bold green")
