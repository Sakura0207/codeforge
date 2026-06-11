import pytest
from codeforge.core.kernel import Kernel, Service

class FakeService(Service):
    def __init__(self):
        self.booted = False
        self.shutdown_called = False

    @property
    def name(self) -> str:
        return "fake"

    async def boot(self) -> None:
        self.booted = True

    async def shutdown(self) -> None:
        self.shutdown_called = True

@pytest.mark.asyncio
async def test_kernel_register_and_boot():
    kernel = Kernel()
    svc = FakeService()
    kernel.register(svc)
    assert kernel.get_service("fake") is svc

@pytest.mark.asyncio
async def test_kernel_boot_shutdown_order():
    kernel = Kernel()
    svc = FakeService()
    kernel.register(svc)
    await kernel.boot()
    assert svc.booted
    assert not svc.shutdown_called
    await kernel.shutdown()
    assert svc.shutdown_called
