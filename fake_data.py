from pathlib import Path
import random
import json
from datetime import datetime, timedelta

import pandas as pd
import numpy as np


# --------------------- PARAMÈTRES GLOBAUX ---------------------

N_CLIENTS = 5000
N_COMMANDES = 20000
N_TRANSACTIONS = 40000
N_LOGS = 8000

PROJECT_ROOT = Path(__file__).resolve().parent
RAW_DIR = PROJECT_ROOT / "data" / "raw"


def random_date(start: datetime, end: datetime) -> datetime:
    """Retourne une date aléatoire entre start et end."""
    delta = end - start
    random_days = random.randrange(delta.days)
    random_seconds = random.randrange(24 * 60 * 60)
    return start + timedelta(days=random_days, seconds=random_seconds)


def generate_clients() -> pd.DataFrame:
    prenoms = [
        "Malek", "Marwa", "Fedi", "Sophie", "Lucas", "Amina",
        "Jean", "Claire", "Romain", "Latifa", "Thomas", "Inès",
        "Karim", "Lea", "Julie", "Nicolas", "Hélène", "Pierre",
        "Chaima", "Greg", "Benjamin"
    ]
    noms = [
        "Ouelbani", "Dupont", "Martin", "Bernard", "Dubois", "Thomas",
        "Robert", "Petit", "Durand", "Leroy", "Moreau", "Simon",
        "Laurent", "Lefebvre", "Nguyen", "Diallo", "Fontaine"
    ]
    villes = [
        ("Paris", "75001"),
        ("Lyon", "69001"),
        ("Marseille", "13001"),
        ("Toulouse", "31000"),
        ("Bordeaux", "33000"),
        ("Lille", "59000"),
        ("Nantes", "44000"),
        ("Strasbourg", "67000"),
        ("Montpellier", "34000"),
        ("Nice", "06000")
    ]
    segments = ["B2C", "B2B", "VIP", "Standard"]

    clients = []
    start_date = datetime(2020, 1, 1)
    end_date = datetime(2024, 12, 31)

    for client_id in range(1, N_CLIENTS + 1):
        prenom = random.choice(prenoms)
        nom = random.choice(noms)
        ville, cp = random.choice(villes)
        date_inscription = random_date(start_date, end_date).date()
        segment = random.choices(segments, weights=[0.6, 0.1, 0.1, 0.2])[0]

        clients.append(
            {
                "client_id": client_id,
                "prenom": prenom,
                "nom": nom,
                "ville": ville,
                "code_postal": cp,
                "date_inscription": date_inscription.isoformat(),
                "segment": segment,
            }
        )

    return pd.DataFrame(clients)


def generate_commandes(clients_df: pd.DataFrame) -> pd.DataFrame:
    statuts = ["payée", "en attente", "annulée", "remboursée"]
    modes_paiement = ["CB", "Virement", "PayPal", "Prélèvement"]
    canaux = ["web", "mobile", "magasin"]

    commandes = []
    start_date = datetime(2021, 1, 1)
    end_date = datetime(2024, 12, 31)

    client_ids = clients_df["client_id"].tolist()

    for commande_id in range(100000, 100000 + N_COMMANDES):
        client_id = random.choice(client_ids)
        date_commande = random_date(start_date, end_date)
        montant = round(np.random.gamma(shape=2.0, scale=60.0), 2)  # distrib. un peu réaliste
        statut = random.choices(statuts, weights=[0.7, 0.15, 0.1, 0.05])[0]
        mode_paiement = random.choices(modes_paiement, weights=[0.6, 0.1, 0.2, 0.1])[0]
        canal = random.choices(canaux, weights=[0.6, 0.3, 0.1])[0]

        commandes.append(
            {
                "commande_id": commande_id,
                "client_id": client_id,
                "date_commande": date_commande.isoformat(),
                "montant": float(montant),
                "statut": statut,
                "mode_paiement": mode_paiement,
                "canal": canal,
            }
        )

    return pd.DataFrame(commandes)


def generate_transactions(commandes_df: pd.DataFrame) -> pd.DataFrame:
    types_tx = ["CB", "Virement", "PayPal", "Prélèvement"]
    transactions = []

    commande_rows = commandes_df.sample(
        n=min(len(commandes_df), N_TRANSACTIONS // 2), replace=True, random_state=42
    )

    tx_id_counter = 1
    for _, row in commande_rows.iterrows():
        # chaque commande peut avoir 1 à 3 transactions (acompte, split, etc.)
        nb_tx = random.randint(1, 3)
        reste = row["montant"]

        for _ in range(nb_tx):
            if reste <= 0:
                break

            if nb_tx == 1:
                montant_tx = reste
            else:
                montant_tx = round(max(1, reste * random.uniform(0.2, 0.8)), 2)
                reste = round(max(0, reste - montant_tx), 2)

            transactions.append(
                {
                    "transaction_id": f"T{tx_id_counter:07d}",
                    "commande_id": row["commande_id"],
                    "client_id": row["client_id"],
                    "type": random.choice(types_tx),
                    "montant": float(montant_tx),
                    "date_transaction": row["date_commande"],
                }
            )
            tx_id_counter += 1

            if len(transactions) >= N_TRANSACTIONS:
                break

        if len(transactions) >= N_TRANSACTIONS:
            break

    return pd.DataFrame(transactions)


def generate_logs_api() -> list:
    endpoints = ["/clients", "/commandes", "/transactions", "/auth/login", "/auth/logout"]
    methods = ["GET", "POST", "PUT", "DELETE"]
    statuses = [200, 201, 204, 400, 401, 403, 404, 500]

    logs = []
    start_date = datetime(2023, 1, 1)
    end_date = datetime(2024, 12, 31)

    for event_id in range(1, N_LOGS + 1):
        dt = random_date(start_date, end_date)
        endpoint = random.choice(endpoints)
        method = random.choices(methods, weights=[0.7, 0.15, 0.1, 0.05])[0]
        status = random.choices(statuses, weights=[0.7, 0.05, 0.05, 0.1, 0.03, 0.02, 0.03, 0.02])[0]
        duration_ms = int(abs(np.random.normal(loc=250, scale=120)))

        logs.append(
            {
                "event_id": event_id,
                "timestamp": dt.isoformat(),
                "endpoint": endpoint,
                "method": method,
                "status": status,
                "duration_ms": duration_ms,
            }
        )

    return logs


def main():
    print("📂 Création du dossier data/raw...")
    RAW_DIR.mkdir(parents=True, exist_ok=True)

    # Clients
    print("👥 Génération des clients...")
    clients_df = generate_clients()
    clients_path = RAW_DIR / "clients.csv"
    clients_df.to_csv(clients_path, sep=";", index=False, encoding="utf-8")
    print(f"   → {clients_path} ({len(clients_df):,} lignes)")

    # Commandes
    print("🧾 Génération des commandes...")
    commandes_df = generate_commandes(clients_df)
    commandes_path = RAW_DIR / "commandes.xlsx"
    with pd.ExcelWriter(commandes_path, engine="openpyxl") as writer:
        commandes_df.to_excel(writer, sheet_name="Commandes", index=False)
    print(f"   → {commandes_path} ({len(commandes_df):,} lignes)")

    # Transactions
    print("💳 Génération des transactions...")
    transactions_df = generate_transactions(commandes_df)
    transactions_path = RAW_DIR / "transactions.parquet"
    transactions_df.to_parquet(transactions_path, index=False)
    print(f"   → {transactions_path} ({len(transactions_df):,} lignes)")

    # Logs API
    print("📡 Génération des logs API...")
    logs = generate_logs_api()
    logs_path = RAW_DIR / "log_api.json"
    with open(logs_path, "w", encoding="utf-8") as f:
        json.dump(logs, f, ensure_ascii=False, indent=4)
    print(f"   → {logs_path} ({len(logs):,} lignes)")

    print("\n✅ Données brutes générées dans data/raw/")


if __name__ == "__main__":
    main()
