import json
from pathlib import Path

import pytest
from eth_utils import is_checksum_address

SNAPSHOT_DIR = Path(__file__).resolve().parents[1] / 'protocols' / 'balancer' / 'v1'


@pytest.mark.parametrize('path', sorted(SNAPSHOT_DIR.glob('*.json')), ids=lambda path: path.stem)
def test_balancer_snapshot(path: Path) -> None:
    data = json.loads(path.read_bytes())
    assert path.stem == f"{data['chain_id']}-{data['version']}"
    assert data['version'] in (1, 2, 3)
    assert 0 < data.get('baseline_block', data['block']) <= data['block']
    assert data['pools']

    used_addresses = set()
    for pool in data['pools']:
        assert 0 <= pool['decimals'] <= 255
        assert pool['name'] and pool['symbol']
        assert pool['tokens'] and pool['address'] not in pool['tokens']
        assert len(pool['tokens']) == len(set(pool['tokens']))
        assert all(is_checksum_address(token) for token in pool['tokens'])
        for address in (pool['address'], *pool['gauges']):
            assert is_checksum_address(address)
            assert address not in used_addresses
            used_addresses.add(address)
