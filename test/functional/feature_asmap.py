#!/usr/bin/env python3
# Copyright (c) 2020 The Bitcoin Core developers
# Distributed under the MIT software license, see the accompanying
# file COPYING or http://www.opensource.org/licenses/mit-license.php.
"""Test asmap config argument for ASN-based IP bucketing.

Verify node behaviour and debug log when launching bitcoind in these cases:

1. `bitcoind` with no -asmap arg, using the embedded map

2. `bitcoind -asmap=<absolute path>`, using the unit test skeleton asmap

3. `bitcoind -asmap=<relative path>`, using the unit test skeleton asmap

4. `bitcoind -asmap/-asmap=1` using the embedded asmap

5. `bitcoind -asmap=0`, using legacy /16 bucketing

6. Explicit missing and unparsable external asmap files

The tests are order-independent.

"""
import os
import shutil

from test_framework.test_framework import BitcoinTestFramework
from test_framework.util import assert_equal

ASMAP = '../../src/test/data/asmap.raw' # path to unit test skeleton asmap
VERSION = 'fec61fa21a9f46f3b17bdcd660d7f4cd90b966aad3aec593c99b35f0aca15853'

def expected_messages(filename):
    return ['Opened asmap file "{}" (59 bytes) from disk'.format(filename),
            'Using external asmap version {} for IP bucketing'.format(VERSION)]

class AsmapTest(BitcoinTestFramework):
    def set_test_params(self):
        self.setup_clean_chain = False
        self.num_nodes = 1

    def test_without_asmap_arg(self):
        self.log.info('Test bitcoind with no -asmap arg passed')
        self.stop_node(0)
        with self.node.assert_debug_log(['Using embedded asmap version']):
            self.start_node(0)

    def test_asmap_with_absolute_path(self):
        self.log.info('Test bitcoind -asmap=<absolute path>')
        self.stop_node(0)
        filename = os.path.join(self.datadir, 'my-map-file.map')
        shutil.copyfile(self.asmap_raw, filename)
        with self.node.assert_debug_log(expected_messages(filename)):
            self.start_node(0, ['-asmap={}'.format(filename)])
        os.remove(filename)

    def test_asmap_with_relative_path(self):
        self.log.info('Test bitcoind -asmap=<relative path>')
        self.stop_node(0)
        name = 'ASN_map'
        filename = os.path.join(self.datadir, name)
        shutil.copyfile(self.asmap_raw, filename)
        with self.node.assert_debug_log(expected_messages(filename)):
            self.start_node(0, ['-asmap={}'.format(name)])
        os.remove(filename)

    def test_embedded_asmap(self):
        for arg in ['-asmap', '-asmap=', '-asmap=1']:
            self.log.info('Test bitcoind {} (using embedded map)'.format(arg))
            self.stop_node(0)
            with self.node.assert_debug_log(['Using embedded asmap version']):
                self.start_node(0, [arg])

    def test_asmap_disabled(self):
        self.log.info('Test bitcoind -asmap=0 with legacy bucketing')
        self.stop_node(0)
        with self.node.assert_debug_log(['ASmap disabled; using /16 prefix for IP bucketing']):
            self.start_node(0, ['-asmap=0'])

    def test_invalid_external_asmap(self):
        self.log.info('Test bitcoind explicit invalid asmap files')
        self.stop_node(0)
        missing = os.path.join(self.datadir, 'missing.map')
        msg = "Error: Could not find asmap file \"{}\"".format(missing)
        self.node.assert_start_raises_init_error(extra_args=['-asmap={}'.format(missing)], expected_msg=msg)
        invalid = os.path.join(self.datadir, 'invalid.map')
        with open(invalid, "w", encoding="utf-8") as f:
            f.write("")
        msg = "Error: Could not parse asmap file \"{}\"".format(invalid)
        self.node.assert_start_raises_init_error(extra_args=['-asmap={}'.format(invalid)], expected_msg=msg)
        os.remove(invalid)

    def test_rebucket_legacy_addrman(self):
        self.log.info('Test legacy peers.dat re-bucketing on embedded-map startup')
        self.stop_node(0)
        self.start_node(0, ['-asmap=0'])
        assert_equal(self.node.addpeeraddress('8.8.8.8', 8333), {'success': True})
        assert any(addr['address'] == '8.8.8.8' for addr in self.node.getnodeaddresses(0))
        self.stop_node(0)
        assert os.path.isfile(os.path.join(self.datadir, 'peers.dat'))
        with self.node.assert_debug_log(['Using embedded asmap version',
                                         'Bucketing method was updated, re-bucketing addrman entries from disk']):
            self.start_node(0, ['-debug=addrman'])
        assert any(addr['address'] == '8.8.8.8' for addr in self.node.getnodeaddresses(0))

    def run_test(self):
        self.node = self.nodes[0]
        self.datadir = os.path.join(self.node.datadir, self.chain)
        self.asmap_raw = os.path.join(os.path.dirname(os.path.realpath(__file__)), ASMAP)

        self.test_without_asmap_arg()
        self.test_asmap_with_absolute_path()
        self.test_asmap_with_relative_path()
        self.test_embedded_asmap()
        self.test_asmap_disabled()
        self.test_invalid_external_asmap()
        self.test_rebucket_legacy_addrman()


if __name__ == '__main__':
    AsmapTest().main()
