#!/usr/bin/env python3
# Copyright (c) 2026 The BTCGPU developers
# Distributed under the MIT software license, see the accompanying
# file COPYING or http://www.opensource.org/licenses/mit-license.php.
"""Test that low-work fork headers do not cause unrequested blocks to be processed."""

from test_framework.blocktools import create_block, create_coinbase
from test_framework.messages import CBlockHeader, msg_block, msg_headers
from test_framework.p2p import P2PInterface
from test_framework.test_framework import BitcoinTestFramework
from test_framework.util import assert_equal, assert_raises_rpc_error


class RejectLowWorkForkBlocksTest(BitcoinTestFramework):
    def set_test_params(self):
        self.setup_clean_chain = True
        self.num_nodes = 1

    def run_test(self):
        node = self.nodes[0]
        peer = node.add_p2p_connection(P2PInterface())

        # Build an active chain with substantially more work than the fork.
        node.generatetoaddress(6, node.get_deterministic_priv_key().address)
        active_tip = node.getbestblockhash()
        genesis_hash = node.getblockhash(0)
        fork_blocks = []
        previous_hash = int(genesis_hash, 16)
        fork_time = node.getblock(genesis_hash)['time'] + 1

        # These are valid BTCGPU/regtest headers, but the fork has less work
        # than the active chain and is not a candidate for the active tip.
        for height in range(1, 4):
            block = create_block(previous_hash, create_coinbase(height), fork_time)
            block.solve()
            fork_blocks.append(block)
            previous_hash = block.sha256
            fork_time += 1

        peer.send_and_ping(msg_headers([CBlockHeader(block) for block in fork_blocks]))

        assert_equal(node.getbestblockhash(), active_tip)
        fork_tip = fork_blocks[-1].hash
        assert {
            'height': len(fork_blocks),
            'hash': fork_tip,
            'branchlen': len(fork_blocks),
            'status': 'headers-only',
        } in node.getchaintips()

        # Delivering blocks from the low-work fork must not populate block
        # data or move the active chain when the node did not request them.
        for block in fork_blocks:
            peer.send_and_ping(msg_block(block))
            assert_raises_rpc_error(-1, 'Block not found on disk', node.getblock, block.hash)

        assert_equal(node.getbestblockhash(), active_tip)
        assert peer.is_connected


if __name__ == '__main__':
    RejectLowWorkForkBlocksTest().main()
