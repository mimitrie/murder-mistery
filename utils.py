"""Utilitaires d'accès en lecture seule pour le capstone SQL Murder Mystery.

Ce module sert de pont entre ``SQLModel`` et ``pandas`` tout en garantissant que
``sql-murder-mystery.db`` ne soit jamais modifié par erreur.

Recommandations Module 1.3 :
    - Ouvrez ``SQLModel`` avec ``?mode=ro&uri=true`` et ``connect_args={"uri": True}``.
    - Passez vos requêtes sous forme de statements ``SQLModel`` (``select(...)``)
      à ``pd.read_sql_query(statement, conn)`` (jamais de SQL brut construit par f-string).
    - Inspectez le schéma via ``sqlalchemy.inspect(self.get_engine())``
      (``get_table_names()`` et ``get_columns(table_name)`` après liste blanche).
    - Pour tester une réponse via le trigger ``solution``, clonez d'abord la base
      lecture seule vers ``:memory:`` avec ``sqlite3.Connection.backup()`` dans
      ``check_solution()`` uniquement.
"""

from pathlib import Path

import pandas as pd
import sqlite3
from contextlib import closing
from sqlalchemy import inspect
from sqlmodel import create_engine
from sqlalchemy.engine import Engine
from sqlalchemy.sql.base import Executable

# TODO: Importer `sqlite3`, `contextlib.closing`, `sqlalchemy.inspect` et
#       `sqlmodel.create_engine` lorsque vous implémenterez les méthodes ci-dessous.

_LOCAL_DB_PATH = Path(__file__).resolve().parent / "sql-murder-mystery.db"
DEFAULT_DB_PATH = (
    _LOCAL_DB_PATH
    if _LOCAL_DB_PATH.is_file()
    else Path(__file__).resolve().parent.parent / "sql-murder-mystery.db"
)


class MurderMysteryExplorer:
    """Explorateur minimaliste en lecture seule pour ``sql-murder-mystery.db``."""

    def __init__(self, db_path: Path | str = DEFAULT_DB_PATH) -> None:
        """Initialise l'explorateur sur un fichier SQLite existant."""
        self.db_path = Path(db_path).resolve()
        if not self.db_path.is_file():
            raise FileNotFoundError(f"Base SQLite introuvable : {self.db_path}")

    # Exemple fourni : URL SQLite lecture seule pour `SQLModel.create_engine`
    @property
    def sqlmodel_url(self) -> str:
        """URL SQLite lecture seule pour ``SQLModel.create_engine``."""
        return f"sqlite:///{self.db_path.as_uri()}?mode=ro&uri=true"

    def get_engine(self) -> Engine:
        """Retourne un ``Engine`` SQLModel configuré en lecture seule."""
        return create_engine(
            self.sqlmodel_url,
            connect_args={"uri": True},
        )

    def query_df(self, statement: Executable) -> pd.DataFrame:
        """Exécute un statement ``SQLModel`` (``select(...)``) et retourne un ``DataFrame``."""
        #  Ouvrir une connexion via `with self.get_engine().connect() as conn:`,
        #       puis retourner `pd.read_sql_query(statement, conn)`.
        with self.get_engine().connect() as conn:
            return pd.read_sql_query(statement, conn)

    def list_tables(self) -> list[str]:
        """Liste les tables métier de la base (hors tables internes ``sqlite_%``)."""
        #  Utiliser `inspect(self.get_engine()).get_table_names()`,
        #       filtrer `not name.startswith("sqlite_")` et trier la liste.
        names = inspect(self.get_engine()).get_table_names()
        name_list = []
        for name in names:
            if not name.startswith("sqlite_"):
                name_list.append(name)
        return name_list

    def table_info(self, table_name: str) -> pd.DataFrame:
        """Retourne les colonnes d'une table après validation par liste blanche."""

        if table_name not in self.list_tables():
            raise ValueError("Table name not in tables list")

        colonnes = inspect(self.get_engine()).get_columns(table_name)

        return pd.DataFrame(
            [
                {
                    "name": colonne.get("name"),
                    "type": colonne.get("type"),
                    "nullable": colonne.get("nullable"),
                    "primary_key": colonne.get("primary_key", False),
                }
                for colonne in colonnes
            ]
        )


def check_solution(
    suspect_name: str,
    db_path: Path | str = DEFAULT_DB_PATH,
) -> str:
    """Teste un suspect via le trigger check_solution sur une copie en mémoire."""

    # 1. Résoudre le chemin et vérifier que le fichier existe
    db_path = Path(db_path).resolve()

    if not db_path.exists():
        raise FileNotFoundError(f"Base de données introuvable : {db_path}")

    # 2. Ouvrir la base source en lecture seule
    db_uri = f"{db_path.as_uri()}?mode=ro"

    with closing(sqlite3.connect(db_uri, uri=True)) as src_conn:
        # Ouvrir une base temporaire en mémoire
        with closing(sqlite3.connect(":memory:")) as mem_conn:
            # 3. Copier la base source en mémoire
            src_conn.backup(mem_conn)

            # 4. Insérer le nom du suspect avec un paramètre SQL
            mem_conn.execute(
                "INSERT INTO solution (user, value) VALUES (1, ?)", (suspect_name,)
            )

            # 5. Récupérer le résultat du trigger
            result = mem_conn.execute(
                "SELECT value FROM solution ORDER BY rowid DESC LIMIT 1"
            ).fetchone()

            if result is None:
                raise RuntimeError("Aucun résultat retourné par la table solution.")

            return result[0]
