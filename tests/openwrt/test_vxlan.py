import unittest

from netjsonconfig import OpenWrt
from netjsonconfig.utils import _TabsMixin


class TestVxlan(unittest.TestCase, _TabsMixin):
    maxDiff = None

    def test_render_vxlan(self):
        o = OpenWrt(
            {
                "interfaces": [
                    {
                        "name": "vxlan1",
                        "type": "vxlan",
                        "vtep": "10.0.0.1",
                        "port": 4789,
                        "vni": 1,
                        "tunlink": "wg0",
                        "rxcsum": True,
                        "txcsum": True,
                        "mtu": 1280,
                        "ttl": 64,
                    }
                ]
            }
        )
        expected = self._tabs("""package network

config interface 'vxlan1'
    option ifname 'vxlan1'
    option mtu '1280'
    option peeraddr '10.0.0.1'
    option port '4789'
    option proto 'vxlan'
    option rxcsum '1'
    option ttl '64'
    option tunlink 'wg0'
    option txcsum '1'
    option vid '1'
""")
        self.assertEqual(o.render(), expected)

    def test_parse_vxlan(self):
        native = self._tabs("""package network

config interface 'vxlan1'
    option ifname 'vxlan1'
    option mtu '1280'
    option peeraddr '10.0.0.1'
    option port '4789'
    option proto 'vxlan'
    option rxcsum '1'
    option ttl '64'
    option tunlink 'wg0'
    option txcsum '1'
    option vid '1'
""")
        expected = {
            "interfaces": [
                {
                    "name": "vxlan1",
                    "type": "vxlan",
                    "vtep": "10.0.0.1",
                    "port": 4789,
                    "vni": 1,
                    "tunlink": "wg0",
                    "rxcsum": True,
                    "txcsum": True,
                    "mtu": 1280,
                    "ttl": 64,
                }
            ]
        }
        o = OpenWrt(native=native)
        self.assertEqual(o.config, expected)

    def test_render_vxlan_with_variables(self):
        o = OpenWrt(
            {
                "interfaces": [
                    {
                        "type": "vxlan",
                        "name": "vxlan2",
                        "vtep": "{{ vtep_e9081f8d67c8470d850ceb9c33bd0314 }}",
                        "port": 4789,
                        "vni": "{{ vni_e9081f8d67c8470d850ceb9c33bd0314 }}",
                        "tunlink": "wg0",
                        "rxcsum": False,
                        "txcsum": False,
                        "mtu": 1280,
                        "ttl": 64,
                    }
                ]
            },
            context={
                "vtep_e9081f8d67c8470d850ceb9c33bd0314": "10.0.0.2",
                "vni_e9081f8d67c8470d850ceb9c33bd0314": "2",
            },
        )
        expected = self._tabs("""package network

config interface 'vxlan2'
    option ifname 'vxlan2'
    option mtu '1280'
    option peeraddr '10.0.0.2'
    option port '4789'
    option proto 'vxlan'
    option rxcsum '0'
    option ttl '64'
    option tunlink 'wg0'
    option txcsum '0'
    option vid '2'
""")
        self.assertEqual(o.render(), expected)

    def test_render_vxlan_with_static_ip(self):
        o = OpenWrt(
            {
                "interfaces": [
                    {
                        "name": "vxlan1",
                        "type": "vxlan",
                        "vtep": "10.0.0.1",
                        "port": 4789,
                        "vni": 1,
                        "tunlink": "wg0",
                        "rxcsum": True,
                        "txcsum": True,
                        "mtu": 1280,
                        "ttl": 64,
                        "addresses": [
                            {
                                "proto": "static",
                                "family": "ipv4",
                                "address": "10.10.0.1",
                                "mask": 24,
                            }
                        ],
                    }
                ]
            }
        )
        expected = self._tabs("""package network

config interface 'vxlan1'
    option ifname 'vxlan1'
    option mtu '1280'
    option peeraddr '10.0.0.1'
    option port '4789'
    option proto 'vxlan'
    option rxcsum '1'
    option ttl '64'
    option tunlink 'wg0'
    option txcsum '1'
    option vid '1'

config interface 'vxlan1_static'
    option ifname '@vxlan1'
    option ipaddr '10.10.0.1'
    option netmask '255.255.255.0'
    option proto 'static'
""")
        self.assertEqual(o.render(), expected)

    def test_render_vxlan_with_static_ip_and_gateway(self):
        o = OpenWrt(
            {
                "interfaces": [
                    {
                        "name": "vxlan1",
                        "type": "vxlan",
                        "network": "vx_net",
                        "vtep": "10.0.0.1",
                        "port": 4789,
                        "vni": 1,
                        "tunlink": "wg0",
                        "addresses": [
                            {
                                "proto": "static",
                                "family": "ipv4",
                                "address": "10.10.0.1",
                                "mask": 24,
                                "gateway": "10.10.0.254",
                            },
                            {
                                "proto": "static",
                                "family": "ipv6",
                                "address": "fd00::1",
                                "mask": 64,
                            },
                        ],
                    }
                ]
            }
        )
        expected = self._tabs("""package network

config interface 'vx_net'
    option ifname 'vxlan1'
    option peeraddr '10.0.0.1'
    option port '4789'
    option proto 'vxlan'
    option tunlink 'wg0'
    option vid '1'

config interface 'vx_net_static'
    option gateway '10.10.0.254'
    option ifname '@vx_net'
    option ip6addr 'fd00::1/64'
    option ipaddr '10.10.0.1'
    option netmask '255.255.255.0'
    option proto 'static'
""")
        self.assertEqual(o.render(), expected)

    def test_parse_vxlan_with_static_ip(self):
        for device_option in ("ifname", "device"):
            native = self._tabs(f"""package network

config interface 'vxlan1'
    option ifname 'vxlan1'
    option mtu '1280'
    option peeraddr '10.0.0.1'
    option port '4789'
    option proto 'vxlan'
    option rxcsum '1'
    option ttl '64'
    option tunlink 'wg0'
    option txcsum '1'
    option vid '1'

config interface 'vxlan1_static'
    option {device_option} '@vxlan1'
    option ipaddr '10.10.0.1'
    option netmask '255.255.255.0'
    option proto 'static'
""")
            expected = {
                "interfaces": [
                    {
                        "name": "vxlan1",
                        "type": "vxlan",
                        "vtep": "10.0.0.1",
                        "port": 4789,
                        "vni": 1,
                        "tunlink": "wg0",
                        "rxcsum": True,
                        "txcsum": True,
                        "mtu": 1280,
                        "ttl": 64,
                        "addresses": [
                            {
                                "address": "10.10.0.1",
                                "mask": 24,
                                "proto": "static",
                                "family": "ipv4",
                            }
                        ],
                    }
                ]
            }
            with self.subTest(device_option=device_option):
                o = OpenWrt(native=native)
                self.assertEqual(o.config, expected)
