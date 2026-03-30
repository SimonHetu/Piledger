import json
from pathlib import Path
import click
from piledger.balance_manager import BalanceManager
from piledger.ui_manager import UiManager
from .validation import check
from piledger.iter_reader import IterAccount, IterTxn


def load_config(journal: Path) -> tuple[list[Path], list[Path]]:
    """
    - Prend un chemin à journal.json
    - Lit le contenu du fichier et extrait les noms de fichier associé à "accounts" et "transactions"
    - Retourne un tuples contenant 2 objets Path, 1 pour transaction.csv et 1 pour account.csv
    """
    config = json.loads(journal.read_text(encoding="utf-8"))
    accounts = [path for path in config["accounts"]]
    transactions = [path for path in config["transactions"]]
    return accounts, transactions


@click.group()
def cli():
    """
    L'interface en ligne de commande de Piledger
    """

@cli.command("check")
@click.argument("journal", type=click.Path(exists=True, path_type=Path))
def check_cmd(journal: Path):
    """
    Valide les fichiers (comptes, transactions) référencés par journal.json.
    - Vérifie les types de comptes
    - Vérifie que chaque transaction est balancée
    - Vérifie que tous les comptes référencés existent
    """
    accounts_csv, transactions_csv = load_config(journal)
    
    check(accounts_csv, transactions_csv)
    # test_iter(accounts_csv, transactions_csv)
    


@cli.command("balancesheet")
@click.argument("journal", type=click.Path(exists=True, path_type=Path))
def balancesheet_cmd(journal: Path):
    """
    Affiche un bilan (actif/passif) calculé à partir des transactions.
    """
    try:
        accounts_csv, transactions_csv = load_config(journal)
        with (
            IterAccount(accounts_csv) as iter_account,
            IterTxn(transactions_csv) as iter_txn,
        ):
            bm = BalanceManager(iter_account, iter_txn, "actif", "passif")
            balances = bm.calculate_balances()
            total = bm.calculate_total(balances)

            UiManager.spin(0.5, "Calculating...")
            UiManager.display_balances(balances)
            UiManager.display_total_owned(total)
    except Exception as e:
        raise e


@cli.command("incomestatement")
@click.argument("journal", type=click.Path(exists=True, path_type=Path))
def incomestatement_cmd(journal: Path):
    """
    Affiche un état des résultats (revenus/dépenses) pour une année donnée.
    """

    accounts_csv, transactions_csv = load_config(journal)

    with (
        IterAccount(accounts_csv) as iter_account,
        IterTxn(transactions_csv) as iter_txn,
    ):
        bm = BalanceManager(iter_account, iter_txn, "revenu", "dépense")
        start_date = "2025-01-01"
        balances = bm.calculate_balances(start_date)

        UiManager.spin(0.5, "Calculating...")
        UiManager.display_balances(balances)
        UiManager.display_total_spending(bm.calculate_total(balances))


def test_iter(accounts: list[Path], transactions: list[Path]):
    
    with IterTxn(transactions) as iter_txn:
        for line in iter_txn:
            print(line)


def main():
    """
    Point d'entrée Python, appelle le groupe Click
    - Quand uv run main est exécuté (point d'entrée définit dans pyproject.toml)
    - Click analyse les arguments, trouve la sous-commandes appelée et appel la fonction correspondate.
    """
    cli()
