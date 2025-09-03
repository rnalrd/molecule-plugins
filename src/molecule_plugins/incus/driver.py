#  Copyright (c) 2025 Leonardo Arena (rnalrd at gmail.com)
#
#  Permission is hereby granted, free of charge, to any person obtaining a copy
#  of this software and associated documentation files (the "Software"), to
#  deal in the Software without restriction, including without limitation the
#  rights to use, copy, modify, merge, publish, distribute, sublicense, and/or
#  sell copies of the Software, and to permit persons to whom the Software is
#  furnished to do so, subject to the following conditions:
#
#  The above copyright notice and this permission notice shall be included in
#  all copies or substantial portions of the Software.
#
#  THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
#  IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
#  FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
#  AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
#  LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING
#  FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER
#  DEALINGS IN THE SOFTWARE.
"""Incus Driver Module."""

import os

from typing import Dict

from molecule import logger
from molecule.api import Driver

LOG = logger.get_logger(__name__)


class Incus(Driver):
    """
    The class responsible for managing `Incus`_ containers.

    Molecule leverages Ansible's `lxd_container`_ module with Incus socket, by mapping
    variables from ``molecule.yml`` into ``create.yml`` and ``destroy.yml``.

    .. _`lxd_container`: https://docs.ansible.com/ansible/latest/collections/community/general/lxd_container_module.html
    .. _`Incus`: https://linuxcontainers.org/incus/introduction/
    .. _`incus_connection`: https://docs.ansible.com/ansible/latest/collections/community/general/incus_connection.html

    .. code-block:: yaml

        driver:
          name: incus
        platforms:
          - name: instance
            url: https://127.0.0.1:8443
            cert_file: /root/.config/incus/client.crt
            key_file: /root/.config/incus/client.key
            source:
              type: image
              mode: pull
              server: https://images.linuxcontainers.org
              protocol: simplestreams
              alias: ubuntu/noble/amd64
              architecture: x86_64
            config:
              limits.cpu: 2
            devices:
              kvm:
                path: /dev/kvm
                type: unix-char
            profiles:
              - default
            force_stop: True|False

    .. note:: With the environment variable ``INCUS_REMOTE`` the user can specify
              a remote Incus server to connect to. If not set, it defaults to "local".
              For more information, see `incus_connection`_.

    .. code-block:: bash

        $ pip install molecule-incus

    """

    def __init__(self, config=None) -> None:
        """Construct Incus."""
        super().__init__(config)
        self._name = "incus"

    @property
    def name(self):
        return self._name

    @name.setter
    def name(self, value):
        self._name = value

    @property
    def login_cmd_template(self):
        return "incus exec {instance} bash"

    @property
    def default_ssh_connection_options(self):
        return []

    def login_options(self, instance_name):
        return {"instance": instance_name}

    def ansible_connection_options(self, instance_name):
        return {
            "ansible_connection": "community.general.incus",
            "ansible_incus_remote": os.getenv("INCUS_REMOTE", "local"),
        }

    def sanity_checks(self):
        # FIXME(decentral1se): Implement sanity checks
        pass

    @property
    def default_safe_files(self):
        return []

    def template_dir(self):
        """Return path to its own cookiecutter templates.

        It is used by init command in order to figure out where to load the templates from.
        """
        return os.path.join(os.path.dirname(__file__), "cookiecutter")

    @property
    def required_collections(self) -> Dict[str, str]:
        """Return collections dict containing names and versions required."""
        return {"community.general": "6.6.0"}