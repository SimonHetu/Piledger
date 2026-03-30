from pathlib import Path
from piledger.reader import iter_accounts, iter_postings, group_postings_by_transaction


def test_reader_parses_accounts(sample_data):
    accs = list(iter_accounts(sample_data["accounts"]))
    names = {a.name for a in accs}
    assert {"Compte courant", "Carte de crédit", "Nourriture"} <= names


def test_reader_groups_transactions(sample_data):
    posts = list(iter_postings(sample_data["transactions"]))
    grouped = list(group_postings_by_transaction(iter(posts)))
    ids = [tid for tid, _ in grouped]
    assert ids == ["1", "2", "3"]
    # Chaque groupe doit avoir 2 Postings
    assert all(len(rows) == 2 for _, rows in grouped)
