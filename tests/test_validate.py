import pytest
from piledger.validation import check


def test_check_happy_path(sample_data):
    # Ne doit pas lever d’exception si c’est le cas, c’est un échec.
    check(sample_data["accounts"], sample_data["transactions"])


def test_check_unknown_account(sample_data, tmp_path):
    # Copie le fichier de transactions de test 
    bad_tx = tmp_path / "bad_transactions.csv"
    content = sample_data["transactions"].read_text(encoding="utf-8").splitlines(True)

    # Remplace la première écriture de la transaction id 2 par un compte inconnu
    for i, line in enumerate(content):
        if line.startswith("2,"):
            content[i] = "2,2025-03-03,Inconnu,-400\n"
            break

    bad_tx.write_text("".join(content), encoding="utf-8")

    from piledger.validation import check
    with pytest.raises(SystemExit) as e:
        check(sample_data["accounts"], bad_tx)

    assert "Compte inconnu" in str(e.value)



def test_check_unbalanced_transaction(sample_data, tmp_path):
    # Casse l’équilibrage en modifiant un montant
    bad_tx = tmp_path / "unbalanced.csv"
    txt = sample_data["transactions"].read_text(encoding="utf-8").replace(",400\n", ",401\n", 1)
    bad_tx.write_text(txt, encoding="utf-8")

    with pytest.raises(SystemExit) as e:
        check(sample_data["accounts"], bad_tx)
    assert "n'est pas balancée" in str(e.value)
