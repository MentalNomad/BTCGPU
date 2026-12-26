#!/usr/bin/env python3
# Copyright (c) 2026 The Bitcoin Gold developers
# Distributed under the MIT software license, see the accompanying
# file COPYING or http://www.opensource.org/licenses/mit-license.php.
"""Test PSBT signing across BTCGPU's ForkID activation boundary."""

from decimal import Decimal
from io import BytesIO

from test_framework.messages import CTransaction
from test_framework.test_framework import BitcoinTestFramework
from test_framework.util import assert_equal, hex_str_to_bytes


class PSBTForkIDTest(BitcoinTestFramework):
    def set_test_params(self):
        self.setup_clean_chain = True
        self.num_nodes = 2
        self.extra_args = [["-btgheight=2000"], ["-btgheight=1"]]

    def skip_test_if_missing_module(self):
        self.skip_if_no_wallet()

    def run_test(self):
        self.disconnect_nodes(0, 1)
        self._test_psbt_signing(self.nodes[0], "ALL|ANYONECANPAY", 0x81)
        self._test_psbt_signing(self.nodes[1], "ALL|FORKID|ANYONECANPAY", 0xc1)

    def _test_psbt_signing(self, node, sighash, expected_sighash):
        node.generate(101)
        destination = node.getnewaddress()
        rawtx = node.createrawtransaction([], {destination: Decimal("1")})
        psbt = node.converttopsbt(node.fundrawtransaction(rawtx)["hex"])
        processed = node.walletprocesspsbt(psbt, True, sighash)

        assert_equal(processed["complete"], True)
        rawtx = node.finalizepsbt(processed["psbt"])["hex"]
        assert_equal(self._signature_hashtype(rawtx), expected_sighash)

        payment = node.send(outputs=[{destination: Decimal("1")}], options={"replaceable": True})
        assert_equal(payment["complete"], True)
        assert payment["txid"] in node.getrawmempool()
        default_sighash = expected_sighash & ~0x80
        assert_equal(self._signature_hashtype(node.gettransaction(payment["txid"])["hex"]), default_sighash)

    @staticmethod
    def _signature_hashtype(rawtx):
        tx = CTransaction()
        tx.deserialize(BytesIO(hex_str_to_bytes(rawtx)))
        if tx.vin[0].scriptSig:
            signature_length = tx.vin[0].scriptSig[0]
            return tx.vin[0].scriptSig[signature_length]
        return tx.wit.vtxinwit[0].scriptWitness.stack[0][-1]


if __name__ == '__main__':
    PSBTForkIDTest().main()
