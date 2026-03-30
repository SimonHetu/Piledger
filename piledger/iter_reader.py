"""
Lecteurs itératifs pour des fichiers CSV comptables.

Ce module définit une classe abstraite `IterReader` qui permet
de lire des CSV de manière concurrente,
en produisant des objets du domaine (Account, Posting, Transaction)
via un itérateur.

Deux implémentations concrètes sont fournies :
- `IterAccount` : lit les comptes depuis un CSV.
- `IterTxn`     : lit les postings depuis un CSV et retournes des transactions.
"""

from abc import ABC, abstractmethod
from pathlib import Path
from .models import Account, Posting, Transaction
from typing import Iterator
import csv
from queue import Queue
from concurrent.futures import ThreadPoolExecutor

SENTINEL = object()


class IterReader(ABC):
    """
    Classe de base abstraite pour des lecteurs CSV itératifs.

    Chaque lecteur soumet une ou plusieurs tâches `_read`
    à un ThreadPoolExecutor. Les objets parsés sont mis
    dans une queue et consommés via le protocole d’itérateur.

    Les sous-classes doivent implémenter `_read`.
    """

    def __init__(self, path: list[Path]):
        """
        Args:
            path (list[Path]): liste de chemins vers des fichiers CSV.
        """  
        self.path = [Path(p) for p in path]
        self.queue: Queue = Queue(maxsize=5)
        self.exec = ThreadPoolExecutor(max_workers=2)
        self.stop = False

    def __enter__(self):
        """Permet l’utilisation comme context manager (`with`)."""
        return self

    def __exit__(self, exc_type, exc_value, traceback):
        """
        Arrête le ThreadPoolExecutor à la sortie du contexte.

        Args:
            exc_type: type d’exception éventuelle.
            exc_value: valeur de l’exception éventuelle.
            traceback: traceback éventuel.
        """
        if self.exec:
            self.exec.shutdown(cancel_futures=True, wait=False)

    def __iter__(self) -> Iterator:
        """
        Itère sur les objets parsés depuis le/les CSV.

        Yields:
            objets du domaine (Account, Transaction…).
        """
        futs = [self.exec.submit(self._read, p) for p in self.path]
        sentinel_needed = len(futs)
        sentinel_received = 0

        while sentinel_received < sentinel_needed:
            item = self.queue.get()

            if item is SENTINEL:
                sentinel_received += 1
                continue

            yield item

        # Remonte les exceptions éventuelles depuis les threads
        for f in futs:
            exc = f.exception()
            if exc:
                raise exc

    @abstractmethod
    def _read(self, path: Path):
        """
        Méthode que doivent implémenter les sous-classes.

        Args:
            path (Path): chemin du fichier CSV à lire.
        """
        pass


class IterAccount(IterReader):
    """
    Lecteur itératif pour les fichiers CSV de comptes.

    CSV attendu : en-tête `id,name,type`
    Chaque ligne est convertie en objet `Account`.
    """

    def _read(self, path: Path):
        """Lit un fichier CSV de comptes et retourne des objets Account dans la queue."""
        try:
            with open(path, "r", encoding="utf-8", newline="") as f:
                rows = csv.DictReader(f)
                need = {"id", "name", "type"}
                if not rows.fieldnames or not need.issubset(rows.fieldnames):
                    raise ValueError(
                        "accounts.csv doit avoir comme en-tête: id,name,type"
                    )

                for row in rows:
                    if self.stop:
                        return

                    self.queue.put(
                        Account(id=row["id"], name=row["name"], type=row["type"]), timeout=0.2
                    )
        except Exception as e:
            self.stop = True
            raise e

        finally:
            self.queue.put(SENTINEL, timeout= 0.1)


class IterTxn(IterReader):
    """
    Lecteur itératif pour les fichiers CSV de transactions.

    CSV attendu : en-tête `id,date,compte,montant`
    Les lignes sont regroupées en `Transaction`,
    chaque transaction contenant un ou plusieurs `Posting`.
    """

    def _read(self, path: Path):
        """Lit un fichier CSV de transactions et retourne des objets Transaction dans la queue."""
        try:
            with open(path, "r", encoding="utf-8", newline="") as f:
                rows = csv.DictReader(f)
                need = {"id", "date", "compte", "montant"}
                if not rows.fieldnames or not need.issubset(rows.fieldnames):
                    raise ValueError(
                        "transactions.csv doit avoir comme en-tête: id,date,compte, montant"
                    )

                # On initialise la première Transaction AVANT la boucle
                current_txn = Transaction(id="0", postings=[])

                for row in rows:
                    if self.stop:
                        return
                    # Pas besoin d'extraire le id dans une autre variable on peu simplement la comparer
                    if row["id"] == current_txn.id:
                        # Si le id concorde on l'ajoute a la transactions
                        current_txn.postings.append(
                            Posting(
                                row["id"],
                                row["date"],
                                row["compte"],
                                row["montant"],
                            )
                        )
                    else:
                        # Sinon on met la transaction dans la queue et on en créer une nouvelle
                        self.queue.put(current_txn, timeout=0.2)
                        current_txn = Transaction(id=row["id"])
                        current_txn.postings.append(
                            Posting(
                                row["id"],
                                row["date"],
                                row["compte"],
                                row["montant"],
                            )
                        )
                        continue
                # Si c'est la derniere transaction
                if current_txn is not None:
                    self.queue.put(current_txn, timeout=0.2)

        except Exception as e:
            self.stop = True
            raise e

        finally:
            self.queue.put(SENTINEL, timeout=0.1)

