from __future__ import annotations
import json
from pathlib import Path
import pytest


@pytest.fixture
def sample_data(tmp_path: Path):
    """
    Construire un ensemble minimal de comptes/transactions/journal sur le disque, et retourner les chemins.
    """
    acc = tmp_path / "accounts.csv"
    tx  = tmp_path / "transactions.csv"
    j   = tmp_path / "journal.json"

    acc.write_text(
        "id,name,type\n"
        "1001,Compte courant,actif\n"
        "2001,Carte de crédit,passif\n"
        "3001,Solde d'ouverture,capitaux propres\n"
        "4001,Salaire compagnie ABC,revenu\n"
        "5001,Nourriture,dépense\n",
        encoding="utf-8",
    )

   
    tx.write_text(
        "id,date,compte,montant\n"
        "1,2025-01-01,Solde d'ouverture,-4000\n"
        "1,2025-01-01,Compte courant,4000\n"
        "2,2025-03-03,Carte de crédit,-400\n"
        "2,2025-03-03,Nourriture,400\n"
        "3,2025-04-15,Salaire compagnie ABC,-2000\n"
        "3,2025-04-15,Compte courant,2000\n",
        encoding="utf-8",
    )

    j.write_text(json.dumps({
        "transactions": tx.name,
        "accounts": acc.name,
    }, ensure_ascii=False), encoding="utf-8")

    return {"accounts": acc, "transactions": tx, "journal": j}
