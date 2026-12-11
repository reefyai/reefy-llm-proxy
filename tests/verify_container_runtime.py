"""Verify the installed TLS, trust store, and FastAPI stack in the image."""

import hashlib
from importlib import metadata, util
import re
import ssl
import unittest

WITHDRAWN_ROOTS = {
    '86a1ecba089c4a8d3bbe2734c612ba341d813e043cf9e8a862cd5c57a36bbe6b',
    'd7a7a0fb5d7e2731d771e9484ebcdef71d5f0c3e0a2948782bc83ee0ea699ef4',
    '7dd78d5f4f13459a83dff9abbba62edbaf6f2d102bf257fd712f4d9f2746ed8d',
    'f2edaaff3d9b701fb4d14c9f285f8c0bad90fc3bcc1fa07d47f4718edaba34a5',
}


class ContainerRuntimeTests(unittest.TestCase):
    def test_python_uses_patched_system_openssl(self):
        match = re.match(r'OpenSSL (\d+)\.(\d+)\.(\d+)\b', ssl.OPENSSL_VERSION)
        self.assertIsNotNone(match, ssl.OPENSSL_VERSION)
        self.assertGreaterEqual(tuple(map(int, match.groups())), (3, 5, 10))

    def test_http_stack_and_certifi_meet_security_floors(self):
        for name, minimum in {
            'fastapi': (0, 167, 0),
            'starlette': (1, 10, 0),
            'certifi': (2026, 10, 19),
        }.items():
            with self.subTest(package=name):
                version = metadata.version(name)
                self.assertGreaterEqual(tuple(map(int, version.split('.'))), minimum)

    def test_system_and_httpx_trust_stores_exclude_withdrawn_roots(self):
        import certifi

        for name, ca_file in {'system': None, 'certifi': certifi.where()}.items():
            with self.subTest(store=name):
                store = ssl.create_default_context(cafile=ca_file)
                fingerprints = {hashlib.sha256(cert).hexdigest()
                                for cert in store.get_ca_certs(binary_form=True)}
                self.assertTrue(fingerprints)
                self.assertFalse(fingerprints & WITHDRAWN_ROOTS)

    def test_pip_is_absent_from_runtime(self):
        self.assertIsNone(util.find_spec('pip'))


if __name__ == '__main__':
    unittest.main()
