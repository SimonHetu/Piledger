import time
from rich.console import Console
import rich


class UiManager:
    @staticmethod
    def spin(seconds: float, message: str):
        """
        Display a Rich spinner with a status message for a given duration.

        Args:
            seconds (int): Number of seconds to keep the spinner active.

        """
        c = Console()
        with c.status(f"[bold yellow]{message}[/bold yellow]", spinner="dots"):
            time.sleep(seconds)

    @staticmethod
    def print(string: str, color: str):
        """
        Print a string in the given color using Rich.

        The string may also contain emoji shortcodes
        (e.g., ":tada:" → 🎉, ":snake:" → 🐍).

        Args:tring (str): The text to display. Can include emoji shortcodes.

        """
        rich.print(f"[{color}]{string}[/{color}]")

    @staticmethod
    def display_balances(balances: dict):
        """
        Display the balance of each account in a dictionary.

        Args:
            balances (dict): A mapping of accounts (keys) to their
                             balance values (float or Decimal).
        """
        print(f"{10 * '='}Accounts balance{10 * '='}")
        for compte, total in balances.items():
            if compte.type == "actif" or compte.type == "revenu":
                UiManager.print(f"Account {compte.name}: {total:.2f}$", "green bold")
            else:
                UiManager.print(f"Account {compte.name}: {total:.2f}$", "red bold")

    @staticmethod
    def display_total_spending(total: float):
        """
        Display a summary of the overall financial position.

        The function flips the sign of the total to compute the net balance:
        - If the result is positive, the user saved more than they spent.
        - If the result is negative, the user spent more than they earned.

        Args:
            total (float): The net total.
        """
        print(f"{10 * '='}Statement{10 * '='}")
        if total >= 0:
            UiManager.print(
                f"✅ Strong financial position: you saved {total:.2f}$ more than you spent.",
                "green bold",
            )
        else:
            UiManager.print(
                f"⚠️ Negative financial position: you spent {abs(total):.2f}$ more than you earned.",
                "red bold",
            )

    @staticmethod
    def display_total_owned(total: float):
        """
        Display a summary of the overall networth.

        Args:
            total (float): The net total.
        """

        print(f"{10 * '='}Statement{10 * '='}")

        if total >= 0:
            UiManager.print(f"✅ You own {total:.2f}$ more than you owe.", "green bold")
        else:
            UiManager.print(
                f"⚠️ You owe {abs(total):.2f}$ more than you own.", "red bold"
            )
