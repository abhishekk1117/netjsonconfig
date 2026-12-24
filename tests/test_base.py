import unittest
from io import BytesIO

from netjsonconfig.backends.base.backend import BaseBackend
from netjsonconfig.backends.base.parser import BaseParser
from netjsonconfig.backends.base.renderer import BaseRenderer
from netjsonconfig.exceptions import ValidationError
from netjsonconfig.schema import schema


class BaseBackendWithSchema(BaseBackend):
    schema = schema


class TestBase(unittest.TestCase):
    """
    tests for netjsonconfig.backends.base
    """

    def test_generate(self):
        b = BaseBackend({})
        with self.assertRaises(NotImplementedError):
            b.generate()

    def test_cleanup(self):
        b = BaseBackend({})
        r = BaseRenderer(b)
        self.assertEqual(r.cleanup(""), "")

    def test_parse_text_not_implemented(self):
        with self.assertRaises(NotImplementedError):
            BaseParser("")

    def test_parse_tar_not_implemented(self):
        with self.assertRaises(NotImplementedError):
            BaseParser(BytesIO())

    def test_base_backend_parse_not_implemented(self):
        with self.assertRaises(NotImplementedError):
            BaseBackend(native="")

    def test_validate_file_paths(self):
        b = BaseBackendWithSchema(
            {
                "files": [
                    {"path": "/etc/config/network", "mode": "0644", "contents": ""},
                    {"path": "etc/openvpn/client.conf", "mode": "0644", "contents": ""},
                    {"path": "{{cert_path_abc123}}", "mode": "0644", "contents": ""},
                    {
                        "path": "/etc/{{cert_path_abc123}}",
                        "mode": "0644",
                        "contents": "",
                    },
                ]
            }
        )
        b.validate()

    def test_validate_file_paths_rejects_invalid_paths(self):
        invalid_paths = [
            "tmp/x; reboot",
            "../../../etc/passwd",
            "tmp/a b",
            "tmp/file\n",
            "tmp/$(reboot)",
            "//etc/passwd",
            "///etc/passwd",
            "tmp//file",
            "tmp/./file",
            "tmp/{file}",
            "tmp/{{file}",
            "tmp/file}}",
        ]
        for path in invalid_paths:
            with self.subTest(path=path):
                b = BaseBackendWithSchema(
                    {"files": [{"path": path, "mode": "0644", "contents": ""}]}
                )
                with self.assertRaises(ValidationError) as context:
                    b.validate()
                self.assertIn("Invalid file path", context.exception.message)

    def test_validate_dns_servers_valid(self):
        valid_servers = [
            "8.8.8.8",
            "2001:4860:4860::8888",
            "::1",
            "dns.google",
            "localhost",
        ]
        b = BaseBackendWithSchema({"dns_servers": valid_servers})
        b.validate()

    def test_validate_dns_servers_with_context(self):
        b = BaseBackendWithSchema(
            {"dns_servers": ["{{ dns }}"]}, context={"dns": "1.1.1.1"}
        )
        b.validate()

    def test_validate_dns_servers_rejects_invalid(self):
        invalid_servers = [
            "hello world",
            "999.999.999.999",
            "1.2.3",
            "",
            "bad server!",
        ]
        for server in invalid_servers:
            with self.subTest(server=server):
                b = BaseBackendWithSchema({"dns_servers": [server]})
                with self.assertRaises(ValidationError) as context:
                    b.validate()
                self.assertIn("is not a 'ip_or_hostname'", context.exception.message)
