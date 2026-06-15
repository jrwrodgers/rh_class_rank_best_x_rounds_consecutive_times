''' Class ranking method: Laps/Time, Best X rounds by consecutive times '''

import logging
from Database import RoundType
from eventmanager import Evt
from Results import RaceClassRankMethod
from RHUI import UIField, UIFieldType

logger = logging.getLogger(__name__)

def get_result_round_num(race_class, heat, race, source_round=None):
    if race_class.round_type == RoundType.GROUPED:
        return (heat.group_id + 1) if heat.group_id is not None else 1
    if source_round is not None:
        return source_round
    return race.round_id

def _best_round_sort_key(entry):
    return (
        -entry['consecutives_base'] if entry['consecutives_base'] else 0,
        entry['consecutives_raw'] if entry['consecutives_raw'] and entry['consecutives_raw'] > 0 else float('inf'),
        -entry['laps'],
        entry['total_time_raw'] if entry['total_time_raw'] and entry['total_time_raw'] > 0 else float('inf'),
    )

def _leaderboard_sort_key(entry):
    return (
        -entry['rounds_count'],
        entry['consecutives_raw'] if entry['consecutives_raw'] and entry['consecutives_raw'] > 0 else float('inf'),
        -entry['laps'],
    )

def _assign_positions(leaderboard):
    last_rank = None
    last_rounds = 0
    last_time = 0
    last_laps = 0
    for i, row in enumerate(leaderboard, start=1):
        pos = i
        if last_rounds == row['rounds_count'] and last_time == row['consecutives_raw'] and last_laps == row['laps']:
            pos = last_rank
        last_rank = pos
        last_rounds = row['rounds_count']
        last_time = row['consecutives_raw']
        last_laps = row['laps']
        row['position'] = pos

def _collect_pilot_results(rhapi, race_class, heats):
    pilotresults = {}

    for heat in heats:
        for race in rhapi.db.races_by_heat(heat.id):
            race_result = rhapi.db.race_results(race)
            if not race_result:
                logger.warning("Skipping race %s, result not available for class ranking", race.id)
                continue

            for pilotresult in race_result.get('by_consecutives', []):
                pilot_id = pilotresult['pilot_id']
                if pilot_id not in pilotresults:
                    pilotresults[pilot_id] = []

                entry = dict(pilotresult)
                source = dict(entry.get('consecutives_source') or {})
                source['round'] = get_result_round_num(race_class, heat, race, source.get('round'))
                entry['consecutives_source'] = source
                pilotresults[pilot_id].append(entry)

    return pilotresults

def _build_pilot_ranking(all_pilot_results, rounds, time_format, format_time):
    best_results = sorted(all_pilot_results, key=_best_round_sort_key)[:rounds]
    if not best_results:
        return None

    ranking = {
        'pilot_id': best_results[0]['pilot_id'],
        'callsign': best_results[0]['callsign'],
        'team_name': best_results[0]['team_name'],
        'node': best_results[0]['node'],
        'laps': 0,
        'starts': sum(race.get('starts', 0) for race in all_pilot_results),
        'consecutives_raw': 0,
        'rounds_count': len(best_results),
    }

    selected_rounds = []
    for race in best_results:
        ranking['laps'] += race['laps']
        if race['consecutives_raw']:
            ranking['consecutives_raw'] += race['consecutives_raw']

        round_num = race.get('consecutives_source', {}).get('round', 0)
        cons_base = race.get('consecutives_base', 0) or 0
        cons_time = race.get('consecutives_raw', 0) or 0
        cons_time_str = format_time(cons_time, time_format) if cons_time else '-'
        selected_rounds.append(F"{round_num}> {cons_base}/{cons_time_str}")

    ranking['consecutives'] = F"{ranking['rounds_count']}/{format_time(ranking['consecutives_raw'], time_format)}"
    ranking['selected_rounds'] = '<br>'.join(selected_rounds)
    return ranking

def rank_best_rounds_consecutives(rhapi, race_class, args):
    if 'rounds' not in args or not args['rounds'] or int(args['rounds']) < 1:
        return False, {}

    rounds = int(args['rounds'])
    consecutives_count = rhapi.db.option('consecutivesCount', 3, as_int=True)
    time_format = rhapi.config.get('UI', 'timeFormat')
    format_time = rhapi.utils.format_time_to_str

    pilotresults = _collect_pilot_results(rhapi, race_class, rhapi.db.heats_by_class(race_class.id))
    if not pilotresults:
        return False, {}

    leaderboard = []
    for all_pilot_results in pilotresults.values():
        ranking = _build_pilot_ranking(all_pilot_results, rounds, time_format, format_time)
        if ranking:
            leaderboard.append(ranking)

    if not leaderboard:
        return False, {}

    leaderboard = sorted(leaderboard, key=_leaderboard_sort_key)
    _assign_positions(leaderboard)

    meta = {
        'method_label': F"Best {rounds} Rounds ({consecutives_count} Consecutive)",
        'consecutives_count': consecutives_count,
        'rank_fields': [{
            'name': 'laps',
            'label': "Laps"
        },{
            'name': 'consecutives',
            'label': "Rounds / Time"
        },{
            'name': 'starts',
            'label': "Starts"
        },{
            'name': 'selected_rounds',
            'label': "Rounds"
        }]
    }

    return leaderboard, meta

def register_handlers(args):
    args['register_fn'](
        RaceClassRankMethod(
            "Laps/Time: Best X Rounds (Consecutive)",
            rank_best_rounds_consecutives,
            {
                'rounds': 3
            },
            [
                UIField('rounds', "Number of rounds", UIFieldType.BASIC_INT, placeholder="3"),
            ]
        )
    )

def initialize(rhapi):
    rhapi.events.on(Evt.CLASS_RANK_INITIALIZE, register_handlers)
