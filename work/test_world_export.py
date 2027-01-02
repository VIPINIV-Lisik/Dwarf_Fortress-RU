"""Verify -gen diagnostics and the single, opt-in classic retry without launching DF."""
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from world_check import attempt, checkpoint, exported_seeds


def check():
    with TemporaryDirectory() as folder:
        root = Path(folder)
        history = root/'region123-00250-01-01-world_history.txt'
        history.touch()
        assert checkpoint(root, 123, {}) == 'history'
        assert checkpoint(root, 124, {'parameters': 0.5}) == 'parameters'
        (root/'region123-00250-01-01-detailed.bmp').touch()
        assert checkpoint(root, 123, {}) == 'image'
        assert checkpoint(root, 123, {'world_file': 1}) == 'world-incomplete'
        assert checkpoint(root, 123, {'world_file': 1, 'exported': 2}) == 'saved'
    assert exported_seeds(b'[SEED:A][NAME_SEED:\xef]') == {'SEED': 'A', 'NAME_SEED': r'\xef'}
    args = ('Trial', 'full', 123, 65, 'SMALL ISLAND')
    with patch('world_check.run', return_value=False) as run:
        assert not attempt(*args)
        assert run.call_count == 1
    with patch('world_check.run', return_value=True) as run:
        assert attempt(*args, retry_classic=True)
        assert run.call_count == 1
    for outcome in (True, False):
        with patch('world_check.run', side_effect=[False, outcome]) as run:
            assert attempt(*args, retry_classic=True, years=250, profile='Q') is outcome
            first, second = run.call_args_list
            assert first.args == args and second.args == ('TrialClassic', *args[1:])
            assert first.kwargs == {'classic': False, 'years': 250, 'profile': 'Q'}
            assert second.kwargs == {**first.kwargs, 'classic': True}
    print('Export stages and isolated retry verified')


if __name__ == '__main__':
    check()
