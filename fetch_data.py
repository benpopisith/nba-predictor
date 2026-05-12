import pandas as pd
from sqlalchemy import create_engine
from nba_api.stats.static import players
from nba_api.stats.endpoints.playergamelogs import PlayerGameLogs


def get_player_id(player_name: str) -> int:
    all_players = players.get_players()
    match = [p for p in all_players if p['full_name'].lower() == player_name.lower()]
    if not match:
        raise ValueError(f"Player '{player_name}' not found.")
    return match[0]['id']

def fetch_game_logs(player_name:str) -> pd.DataFrame:
    player_id = get_player_id(player_name)
    logs = PlayerGameLogs(player_id_nullable=player_id, season_nullable='2024-25', season_type_nullable='Regular Season')
    df = logs.get_data_frames()[0]
    return df

def clean_logs(df: pd.DataFrame) -> pd.DataFrame:
    cols = [
        'SEASON_YEAR', 'PLAYER_ID', 'PLAYER_NAME', 'TEAM_ABBREVIATION', 'GAME_ID', 'GAME_DATE', 'MATCHUP', 'WL', 'MIN', 
        'PTS', 'FGM', 'FGA', 'FG3M', 'FG3A', 'FTM', 'FTA', 'REB', 'AST', 'TOV', 'STL', 'BLK', 'PLUS_MINUS'
    ]
    df = logs[cols]
    return df

def save_to_db(df: pd.DataFrame) -> None:
    engine = create_engine('sqlite:///data/nba.db')
    df.to_sql('game_logs', con=engine, if_exists='append', index=False)


if __name__ == '__main__':
    player_id = get_player_id("LeBron James")
    print(f"Lebron's Player ID: {player_id}")
    print()

    logs = fetch_game_logs("LeBron James")
    print(f"LeBron's Regular Season game log:")
    print(logs)
    print(logs.columns.to_list())
    print()

    filtered_logs = clean_logs(logs)
    print(filtered_logs)

    save_to_db(filtered_logs)

