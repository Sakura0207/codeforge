from __future__ import annotations

import asyncio
from abc import ABC, abstractmethod
from typing import Any

from codeforge.core.config import Config, load_config
from codeforge.core.logger import get_logger


class Service(ABC):
    @property
    @abstractmethod
    def name(self) -> str:
        ...

    @abstractmethod
    async def boot(self) -> None:
        ...

    async def shutdown(self) -> None:
        pass  # optional


class Kernel:
    def __init__(self, config: Config | None = None) -> None:
        self.config = config or load_config({})
        self.logger = get_logger("codeforge.kernel", self.config.log_level)
        self._services: dict[str, Service] = {}
        self._boot_order: list[str] = []

    def register(self, service: Service) -> None:
        self._services[service.name] = service

    def get_service(self, name: str) -> Service:
        if name not in self._services:
            raise KeyError(f"Service '{name}' not registered")
        return self._services[name]

    async def boot(self) -> None:
        self.logger.info("Kernel booting...")
        for name, svc in self._services.items():
            self.logger.info("  Booting %s...", name)
            await svc.boot()
            self._boot_order.append(name)
        self.logger.info("Kernel ready")

    async def shutdown(self) -> None:
        self.logger.info("Kernel shutting down...")
        for name in reversed(self._boot_order):
            svc = self._services[name]
            self.logger.info("  Shutting %s...", name)
            await svc.shutdown()
        self.logger.info("Kernel stopped")
