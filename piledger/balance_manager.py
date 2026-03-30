from .iter_reader import IterAccount, IterTxn


class BalanceManager:
    """
    Gère les soldes des comptes en filtrant les comptes pertinents
    et en calculant leurs soldes ainsi que les totaux.
    """

    def __init__(
        self, account_iterator: IterAccount, txn_iterator: IterTxn, *account_types
    ):
        """
        Initialise un gestionnaire de soldes.

        Args:
            account_iterator (IterAccount): itérateur qui fournit des objets Account.
            txn_iterator (IterTxn): itérateur qui fournit des objets Transaction.
            *account_types (str): un ou plusieurs types de comptes (ex. "actif", "passif")
                                  à inclure lors du filtrage.
        """
        self.account_types = account_types
        self.account_iterator = account_iterator
        self.txn_iterator = txn_iterator

    def calculate_balances(self, start_date="2020-01-01") -> dict:
        """
        Calcule les soldes de tous les comptes filtrés.

        Parcourt toutes les transactions et ignore celles dont la date est
        antérieure à `start_date`. Pour chaque écriture (posting), met à jour
        le solde du compte correspondant.

        Args:
            start_date (str, optionnel): transactions antérieures à cette date
                                         (format YYYY-MM-DD) exclues.
                                         Par défaut "2020-01-01".

        Returns:
            dict: dictionnaire qui associe chaque objet Account à son solde calculé.
        """
        accounts = self._filter_accounts()
        for t in self.txn_iterator:
            for p in t.postings:
                if p.date < start_date:
                    continue
                matching_key = next(
                    (a for a in accounts if a.name == p.account_name), None
                )
                if matching_key:
                    accounts[matching_key] += abs(int(p.montant))
        return accounts

    def calculate_total(self, balances: dict) -> float:
        """
        Calcule le total global à partir des soldes des comptes.

        Args:
            balances (dict): dictionnaire qui associe chaque objet Account à son solde.

        Returns:
            float: somme de tous les soldes, après inversion du signe de chacun.
        """
        b = balances
        result = 0
        for a, total in b.items():
            if a.type == "passif" or a.type == "dépense":
                total = -total
            result += total
        return result

    def _filter_accounts(self) -> dict:
        """
        Filtre les comptes en fonction des types configurés.

        Returns:
            dict: dictionnaire qui associe les comptes sélectionnés
                  (correspondant aux types choisis) à un solde initialisé à 0.

        Raises:
            SystemExit: si aucun compte du type spécifié n’est trouvé.
        """
        accounts = {}

        for a in self.account_iterator:
            if any(a.type.lower() == a_type.lower() for a_type in self.account_types):
                accounts.update({a: 0})

        if accounts == {}:
            raise SystemExit(f"Aucun compte du type : {', '.join(self.account_types)}")
        else:
            return accounts

