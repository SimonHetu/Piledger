from decimal import Decimal
from piledger import reports


def test_balancesheet_prints_totals(sample_data, capsys):
    reports.balancesheet(sample_data["accounts"], sample_data["transactions"])
    out = capsys.readouterr().out
    # Doit lister les comptes d’actif/passif, et afficher un "Total:"
    assert "Compte courant" in out
    assert "Carte de crédit" in out
    assert "Total:" in out


def test_incomestatement_filters_year(sample_data, capsys):
    # année=2025 doit inclure nourriture (dépense) et salaire (revenu)
    reports.incomestatement(sample_data["accounts"], sample_data["transactions"], year=2025)
    out = capsys.readouterr().out
    assert "Nourriture" in out
    assert "Salaire compagnie ABC" in out

    # une autre année doit produire des lignes vides, mais afficher quand même "Total"
    reports.incomestatement(sample_data["accounts"], sample_data["transactions"], year=2024)
    out = capsys.readouterr().out
    assert "Nourriture" not in out and "Salaire compagnie ABC" not in out
    assert "Total:" in out
