"""
DFA generator and simulator

Файл: dfa_generator_and_simulator.py

Этот скрипт умеет:
 1) Сгенерировать детерминированный конечный автомат (ДКА) и сохранить его в CSV-файл в табличном виде.
 2) Сгенерировать набор цепочек (последовательностей) и сохранить их в CSV-файл.
 3) Прочитать ДКА из CSV и прогнать на нём цепочки, вывести для каждой — принимается или нет.

Формат CSV автомата (таблица переходов):
 - Первая строка: заголовок. Первый столбец называется "state", далее столбцы — символы алфавита.
 - Каждая последующая строка — состояние автомата. В первой колонке — метка состояния (строка).
   В ячейках под символами — имя состояния, в которое переход по этому символу из текущего состояния.
 - Дополнительный метаданные (start_state и accept_states) записаны как комментарии в начале файла
   в виде строк, начинающихся с '#', например:
   # start_state=S0
   # accept_states=S2;S3

Пример файла автомата (CSV):
# start_state=S0
# accept_states=S2;S3
state,0,1
S0,S1,S0
S1,S2,S1
S2,S2,S3
S3,S3,S2

Формат CSV цепочек:
 - Одна колонка "word" — цепочка как последовательность символов (без пробелов).
 - Пустая строка означает пустую цепочку (epsilon).

Примеры запуска:
  # Сгенерировать автомат и 20 цепочек
  python dfa_generator_and_simulator.py --gen --states 5 --alphabet 0,1 --out-dfa dfa.csv --out-words words.csv --words 20

  # Запустить симулятор: прочитать dfa.csv и words.csv
  python dfa_generator_and_simulator.py --run --in-dfa dfa.csv --in-words words.csv

  # И всё в одном: сгенерировать и тут же прогнать
  python dfa_generator_and_simulator.py --gen --run --states 6 --alphabet a,b --words 30

"""

import csv
import random
import argparse
from typing import Dict, List, Tuple, Set


def generate_dfa(states: List[str], alphabet: List[str], start_state: str, accept_states: Set[str]) -> Dict[str, Dict[str, str]]:
    """Создаёт детерминированный автомат: словарь state -> (symbol -> next_state)."""
    transitions: Dict[str, Dict[str, str]] = {}
    for s in states:
        transitions[s] = {}
        for a in alphabet:
            transitions[s][a] = random.choice(states)
    return transitions


def write_dfa_csv(path: str, transitions: Dict[str, Dict[str, str]], start_state: str, accept_states: Set[str], alphabet: List[str]):
    """Сохраняет DFA в CSV в табличном виде с метаданными в виде комментированных строк."""
    with open(path, 'w', newline='', encoding='utf-8') as f:
        # metadata
        f.write(f"# start_state={start_state}\n")
        f.write(f"# accept_states={';'.join(sorted(accept_states))}\n")
        writer = csv.writer(f)
        writer.writerow(['state'] + alphabet)
        for s, row in transitions.items():
            writer.writerow([s] + [row[a] for a in alphabet])


def read_dfa_csv(path: str) -> Tuple[List[str], List[str], str, Set[str], Dict[str, Dict[str, str]]]:
    """Читает DFA из CSV формата, возвращает (states, alphabet, start_state, accept_states, transitions)."""
    start_state = None
    accept_states: Set[str] = set()
    transitions: Dict[str, Dict[str, str]] = {}
    with open(path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
    # parse metadata lines beginning with '#'
    data_lines = []
    for ln in lines:
        if ln.startswith('#'):
            ln2 = ln[1:].strip()
            if ln2.startswith('start_state='):
                start_state = ln2.split('=', 1)[1]
            elif ln2.startswith('accept_states='):
                v = ln2.split('=', 1)[1].strip()
                if v:
                    accept_states = set(v.split(';'))
        elif ln.strip() == '':
            continue
        else:
            data_lines.append(ln)
    if not data_lines:
        raise ValueError('CSV with transitions is empty')
    reader = csv.reader(data_lines)
    header = next(reader)
    if len(header) < 2 or header[0].strip().lower() != 'state':
        raise ValueError('CSV header must start with "state", then symbols of alphabet')
    alphabet = [h.strip() for h in header[1:]]
    states = []
    for row in reader:
        if len(row) < 1:
            continue
        s = row[0].strip()
        states.append(s)
        transitions[s] = {}
        for i, a in enumerate(alphabet):
            if i+1 < len(row):
                transitions[s][a] = row[i+1].strip()
            else:
                transitions[s][a] = ''
    if start_state is None:
        # default start state is first in list
        start_state = states[0]
    return states, alphabet, start_state, accept_states, transitions


def generate_words(alphabet: List[str], count: int, min_len: int = 0, max_len: int = 10) -> List[str]:
    words = []
    for _ in range(count):
        L = random.randint(min_len, max_len)
        word = ''.join(random.choice(alphabet) for _ in range(L))
        words.append(word)
    return words


def write_words_csv(path: str, words: List[str]):
    with open(path, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['word'])
        for w in words:
            writer.writerow([w])


def read_words_csv(path: str) -> List[str]:
    words: List[str] = []
    with open(path, 'r', encoding='utf-8') as f:
        reader = csv.reader(f)
        header = next(reader, None)
        # accept header with 'word' or no header
        for row in reader:
            if not row:
                words.append('')
            else:
                words.append(row[0])
    return words


def simulate_dfa(start_state: str, accept_states: Set[str], transitions: Dict[str, Dict[str, str]], alphabet: List[str], word: str) -> bool:
    """Запуск DFA на одной цепочке. Возвращает True если принимается."""
    cur = start_state
    for ch in word:
        if ch not in alphabet:
            # symbol not in alphabet -> reject (design choice)
            return False
        nxt = transitions.get(cur, {}).get(ch, '')
        if nxt == '':
            # не определён переход -> reject
            return False
        cur = nxt
    return cur in accept_states


def run_simulation(dfa_path: str, words_path: str, show_details: bool = True) -> List[Tuple[str, bool]]:
    states, alphabet, start_state, accept_states, transitions = read_dfa_csv(dfa_path)
    words = read_words_csv(words_path)
    results: List[Tuple[str, bool]] = []
    for w in words:
        ok = simulate_dfa(start_state, accept_states, transitions, alphabet, w)
        results.append((w, ok))
    if show_details:
        print(f"DFA loaded: states={len(states)}, alphabet={alphabet}, start={start_state}, accept={sorted(accept_states)}")
        print("Results:")
        for w, ok in results:
            disp = w if w != '' else 'ε'
            print(f" {disp:10} -> {'ACCEPT' if ok else 'REJECT'}")
    return results


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='DFA generator and simulator')
    parser.add_argument('--gen', action='store_true', help='generate DFA and words')
    parser.add_argument('--run', action='store_true', help='run simulator (reads CSV files)')

    # generation options
    parser.add_argument('--states', type=int, default=4, help='number of states to generate')
    parser.add_argument('--alphabet', type=str, default='0,1', help='comma-separated alphabet symbols (single-char recommended)')
    parser.add_argument('--accept-prob', type=float, default=0.3, help='probability for a state to be accepting')
    parser.add_argument('--out-dfa', type=str, default='dfa.csv', help='output csv for generated dfa')
    parser.add_argument('--out-words', type=str, default='words.csv', help='output csv for generated words')
    parser.add_argument('--words', type=int, default=20, help='number of words to generate')
    parser.add_argument('--min-len', type=int, default=0, help='min length of generated words')
    parser.add_argument('--max-len', type=int, default=10, help='max length of generated words')

    # run options
    parser.add_argument('--in-dfa', type=str, default='dfa.csv', help='input dfa csv path')
    parser.add_argument('--in-words', type=str, default='words.csv', help='input words csv path')
    parser.add_argument('--no-details', action='store_true', help='do not print details of results')

    args = parser.parse_args()

    if not args.gen and not args.run:
        parser.print_help()
        print('\nExample: --gen --run --states 5 --alphabet 0,1 --words 20')
        raise SystemExit(0)

    if args.gen:
        # prepare states and alphabet
        alphabet = [s for s in (x.strip() for x in args.alphabet.split(',')) if s != '']
        if not alphabet:
            raise SystemExit('Empty alphabet')
        states = [f'S{i}' for i in range(args.states)]
        start_state = states[0]
        accept_states = set(s for s in states if random.random() < args.accept_prob)
        if not accept_states:
            # ensure at least one accepting
            accept_states.add(states[-1])
        transitions = generate_dfa(states, alphabet, start_state, accept_states)
        write_dfa_csv(args.out_dfa, transitions, start_state, accept_states, alphabet)
        words = generate_words(alphabet, args.words, args.min_len, args.max_len)
        write_words_csv(args.out_words, words)
        print(f'Generated DFA -> {args.out_dfa}; {len(states)} states, alphabet={alphabet}, accept_states={sorted(accept_states)}')
        print(f'Generated {len(words)} words -> {args.out_words}')

    if args.run:
        dfa_path = args.in_dfa if not args.gen else args.out_dfa
        words_path = args.in_words if not args.gen else args.out_words
        run_simulation(dfa_path, words_path, show_details=not args.no_details)
