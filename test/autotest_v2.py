#!/usr/bin/env python3

"""
NOTE: .github/workflows/make-check.yml at DMTCP_ROOT calls autotest.py
"""

import os
import subprocess
import sys
import pytest

# ----- ARCHITECTURES -----

I_386 = "i386"
I_486 = "i486"
I_586 = "i586"
I_686 = "i686"
ARM = "arm"
ARM_V7 = "armv7"
ARM_V7L = "armv7l"
AARCH64 = "aarch64"

# List of slower CPU architectures
SLOWER_CPU = [I_386, I_486, I_586, I_686, ARM_V7, ARM_V7L, AARCH64]

# ----- TEST CONFIGURATION -----

# Get system information - machine architecture and processor type
uname_m = subprocess.run(["uname", "-m"], capture_output=True, text=True).stdout.strip()
uname_p = subprocess.run(["uname", "-p"], capture_output=True, text=True).stdout.strip()

# Number of times to try dmtcp_restart
RETRIES = 2

# Reset to 15 on STRESS flag to keep output within 80 columns
DEFAULT_TESTNAME_WIDTH = 20

# Sleep after each program startup in secs
DEFAULT_S = 0.3
if uname_p[0:3] == ARM:  # if ARM architecture, increase sleep time
    DEFAULT_S *= 2
if uname_m in SLOWER_CPU:  # if slower CPU architecture, increase sleep time
    DEFAULT_S *= 4
S = DEFAULT_S  # apply calculated sleep times

# Sleep before first ckpt
DEFAULT_POST_LAUNCH_SLEEP = 0.0
POST_LAUNCH_SLEEP = 0.0

# Sleeping after launching restart, but before checking it
DEFAULT_POST_RESTART_SLEEP = 0.0
POST_RESTART_SLEEP = 0.0

# Max time to wait for ckpt/restart to finish in secs
TIMEOUT = 10
# Raise this value when /usr/lib/locale/locale-archive is 100MB.
# This can happen on Red Hat-derived distros.
if (
    os.path.exists("/usr/lib/locale/locale-archive")
    and os.path.getsize("/usr/lib/locale/locale-archive") > 10e6
):
    TIMEOUT *= int(os.path.getsize("/usr/lib/locale/locale-archive") / 10e6)

# Interval between checks for ckpt/restart complete
INTERVAL = 0.1

# Buffers for process i/o
BUFFER_SIZE = 4096 * 8

# Run (most) tests with user default (usually with gzip enable)
GZIP = os.getenv("DMTCP_GZIP") or "1"

# Warn if can't create a file of size:
REQUIRE_MB = 50
REQUIRE_TMP_MB = 10

# Binaries
BIN = "./bin/"

# cmdline string to launch coord: times out after 3 hours to prevent runaways
coordinator_cmdline = BIN + "dmtcp_coordinator --timeout 10800 --daemon"
command_cmdline = BIN + "dmtcp_command"  # -p " + str(coordinator_port)

# Checkpoint command to send to coordinator
CKPT_CMD = "c"

"""
######################################
TEST PARAMETERS SET BY CONFIG FIXTURES 
######################################
"""
CYCLES = 2
SLOW = 0  # set value of SLOW in autotest_config.py
VERBOSE = 0

"""
######################################
-- FUNCTIONS TO SET TEST PARAMETERS --
######################################
"""


def set_stress_cycles(config):
    global CYCLES
    if config.STRESS:
        CYCLES = 100000


def set_slow_exec(config):
    global SLOW, TIMEOUT
    SLOW = pow(5, config.SLOW)
    TIMEOUT *= SLOW


def set_verbose(config):
    global VERBOSE
    if config.VERBOSE:
        VERBOSE = 1


"""
######################################
----------- TEST FIXTURES -----------
######################################
"""


# get the testconfig if the test is run from main dir or test directory
@pytest.fixture(scope="session")
def config():
    """Fixture to load autotest configuration"""
    try:
        sys.path += [os.getenv("PWD") + "/test", os.getenv("PWD")]
        import autotest_config

        if autotest_config.USE_TEST_SUITE == "no":
            pytest.exit(
                "\n*** DMTCP test suite is disabled. To re-enable the test suite,\n"
                + "***  re-configure _without_ './configure --disable-test-suite'\n"
            )
        set_stress_cycles(autotest_config)
        set_slow_exec(autotest_config)
        set_verbose(autotest_config)
        return autotest_config
    except ModuleNotFoundError as e:
        pytest.exit(f"\n*** Error importing autotest_config.py: {e}")


@pytest.fixture(scope="session")
def dmtcp_coordinator():
    # cmdline string to launch coord: times out after 3 hours to prevent runaways
    pass


"""
######################################
------- TEST UTILITY FUNCTIONS -------
######################################
"""


def run_cmd(cmd: str, verbose=False):
    if verbose:
        print("Launching... ", cmd)


def split_with_quotes():
    pass


# ----- TEST CASES -----
class TestDMTCP:

    def test_dmtcp_mock(self, config):
        pytest.exit(f"STRESS CYCLES: {CYCLES}, SLOW EXEC: {SLOW}\n")

    def test_dmtcp1(self, config):
        pass


class TestMutex:
    pass


class TestPThread:
    pass


if __name__ == "__main__":
    sys.exit(pytest.main([__file__] + sys.argv[1:]))
