"""The Windows port, checked on any system: what only Windows code paths use is faked."""
import asyncio, socket, sys
from types import SimpleNamespace
from pesserver import gamesetup, hostctl, httpgate, netsetup


def test_no_updater_on_windows(monkeypatch):
    monkeypatch.setattr(hostctl.sys, "platform", "win32")
    monkeypatch.setattr(hostctl, "program", lambda: sys.executable)
    ok, why = hostctl.manageable()
    assert hostctl.asset() is None and not ok and "Windows" in why


def test_game_running_asks_tasklist(monkeypatch):
    monkeypatch.setattr(gamesetup.sys, "platform", "win32")
    monkeypatch.setattr(gamesetup.subprocess, "CREATE_NO_WINDOW", 0, raising=False)
    for out, want in ((b'"PES2021.exe","4711","Console","1","2.000 K"\r\n', True), (b"INFO: No tasks\r\n", False)):
        monkeypatch.setattr(gamesetup.subprocess, "run", lambda *a, _o=out, **k: SimpleNamespace(returncode=0, stdout=_o))
        assert gamesetup.game_running() is want


def test_lan_without_a_router(monkeypatch):
    for own, want in ((["127.0.0.1", "169.254.7.7", "192.168.5.20"], "192.168.5.20"), (["127.0.0.1"], "127.0.0.1")):
        monkeypatch.setattr(netsetup.socket, "gethostbyname_ex", lambda n, _o=own: (n, [], _o))
        assert netsetup._lan_ip_no_route() == want


def test_mux_socket_closes_after_its_task_on_windows(monkeypatch):
    monkeypatch.setattr(httpgate.sys, "platform", "win32")

    async def go():
        sock = socket.create_server(("127.0.0.1", 0)); sock.setblocking(False)
        t = asyncio.ensure_future(asyncio.get_running_loop().sock_accept(sock))
        await asyncio.sleep(0)
        httpgate._MuxServer(sock, t).close()
        assert sock.fileno() != -1
        await asyncio.sleep(0.05)
        assert sock.fileno() == -1
    asyncio.run(go())
