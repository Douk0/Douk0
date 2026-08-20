import requests
import json
from datetime import datetime, timedelta

def get_mock_data():
    """
    Fournit des données factices pour la démonstration si aucune API n'est disponible.
    On simule des matchs de Ligue Europa (EL) et Ligue Conférence (ECL).
    """
    return [
        {
            "competition": "Europa League",
            "home_team": "Olympique de Marseille",
            "away_team": "Villarreal",
            "home_form": [1, 1, 1, 0, 1], # 1 = win, 0 = draw, -1 = loss
            "away_form": [0, 1, -1, 1, 0],
            "home_standing": 2,
            "away_standing": 4,
            "home_goal_diff": 12,
            "away_goal_diff": 3
        },
        {
            "competition": "Europa League",
            "home_team": "AC Milan",
            "away_team": "AS Roma",
            "home_form": [1, 1, 0, 1, 1],
            "away_form": [1, 0, 1, 1, 0],
            "home_standing": 1,
            "away_standing": 3,
            "home_goal_diff": 15,
            "away_goal_diff": 8
        },
        {
            "competition": "Europa Conference League",
            "home_team": "Aston Villa",
            "away_team": "Lille OSC",
            "home_form": [1, -1, 1, 1, -1],
            "away_form": [1, 1, 0, 0, 1],
            "home_standing": 1,
            "away_standing": 2,
            "home_goal_diff": 10,
            "away_goal_diff": 7
        },
        {
            "competition": "Europa Conference League",
            "home_team": "Club Brugge",
            "away_team": "PAOK",
            "home_form": [0, 1, 1, 0, 1],
            "away_form": [1, -1, 0, 1, 1],
            "home_standing": 1,
            "away_standing": 1,
            "home_goal_diff": 14,
            "away_goal_diff": 9
        },
         {
            "competition": "Europa League",
            "home_team": "Bayer Leverkusen",
            "away_team": "West Ham",
            "home_form": [1, 1, 1, 1, 1],
            "away_form": [-1, 0, 1, -1, 0],
            "home_standing": 1,
            "away_standing": 3,
            "home_goal_diff": 25,
            "away_goal_diff": 1
        }
    ]

def fetch_data(api_key=None):
    """
    Récupère les données des matchs. Utilise les données factices par défaut
    car nous n'avons pas de clé API valide fournie.
    """
    if not api_key:
        return get_mock_data()
    return get_mock_data()

def calculate_score(team_form, standing, goal_diff):
    """
    Calcule un score de force pour une équipe basé sur :
    - La forme des 5 derniers matchs (victoire = 3, nul = 1, défaite = 0)
    - Le classement
    - La différence de buts
    """
    form_points = sum([3 if f == 1 else 1 if f == 0 else 0 for f in team_form])

    # Un meilleur classement (plus petit) donne plus de points
    standing_points = max(0, 10 - standing)

    # Différence de buts pondérée
    goal_diff_points = goal_diff * 0.5

    return form_points + standing_points + goal_diff_points

def analyze_matches(matches):
    """
    Analyse les matchs et génère des pronostics basés sur les scores.
    """
    predictions = []

    for match in matches:
        home_score = calculate_score(match['home_form'], match['home_standing'], match['home_goal_diff'])
        away_score = calculate_score(match['away_form'], match['away_standing'], match['away_goal_diff'])

        # Avantage à domicile (+10% au score)
        home_score *= 1.1

        score_difference = home_score - away_score
        total_score = home_score + away_score

        # Calcul de la probabilité relative (simplifiée)
        home_prob = (home_score / total_score) * 100 if total_score > 0 else 33
        away_prob = (away_score / total_score) * 100 if total_score > 0 else 33

        if score_difference > 15:
             prediction = f"Victoire {match['home_team']}"
             confidence = home_prob
        elif score_difference < -15:
             prediction = f"Victoire {match['away_team']}"
             confidence = away_prob
        elif abs(score_difference) <= 5:
             prediction = "Match Nul"
             confidence = 50 + (5 - abs(score_difference)) * 2 # Estimation arbitraire pour le nul
        elif score_difference > 0:
             prediction = f"Victoire {match['home_team']} ou Nul (1X)"
             confidence = home_prob + 15
        else:
             prediction = f"Victoire {match['away_team']} ou Nul (X2)"
             confidence = away_prob + 15

        predictions.append({
            "match": f"{match['home_team']} vs {match['away_team']}",
            "competition": match['competition'],
            "prediction": prediction,
            "confidence": min(99.9, round(confidence, 1)), # Plafonné à 99.9% (jamais 100% dans le sport)
            "score_diff": round(score_difference, 1)
        })

    # Trier par score de confiance décroissant
    predictions.sort(key=lambda x: x['confidence'], reverse=True)
    return predictions

def main():
    print("==========================================================")
    print("⚽ ANALYSE ET PRONOSTICS : LIGUE EUROPA & CONFÉRENCE ⚽")
    print("==========================================================\n")
    print("AVERTISSEMENT : Ces pronostics sont basés sur un modèle statistique de démonstration.")
    print("Aucun pronostic sportif n'est fiable à 100%. Jouez avec modération.\n")

    data = fetch_data()
    predictions = analyze_matches(data)

    print(f"📍 Nombre de matchs analysés : {len(data)}")
    print("\n🏆 LES MEILLEURS PRONOSTICS 🏆")
    print("-" * 55)

    # Afficher le top des pronostics (ceux avec la confiance la plus élevée)
    for i, p in enumerate(predictions, 1):
        # On peut considérer qu'un bon prono a une confiance > 65% par exemple
        if p['confidence'] >= 65.0:
             print(f"{i}. [{p['competition']}] {p['match']}")
             print(f"   => Pronostic : {p['prediction']}")
             print(f"   => Indice de confiance statistique : {p['confidence']}%\n")

    print("-" * 55)
    print("💡 Note : Les résultats sont calculés selon la forme récente, le classement et la différence de buts.")

if __name__ == "__main__":
    main()
