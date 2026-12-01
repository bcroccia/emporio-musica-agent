"""Conversa pelo terminal. `--session` retoma uma conversa salva; `--once` lê uma mensagem do stdin."""
from __future__ import annotations

import argparse
import asyncio
import sys
import uuid

from emporio_agent.api.container import build_chat_service
from emporio_agent.application.chat_service import ChatService, InvalidMessageError

EXIT_WORDS = {"sair", "exit", "quit", "tchau"}
GREETING = "Empório da Música. Digite sua mensagem (ou 'sair')."


async def _interactive(service: ChatService, session_id: str, show_tools: bool) -> None:
    print(f"{GREETING}\nSessão: {session_id}\n")
    while True:
        try:
            text = input("Você: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if text.lower() in EXIT_WORDS:
            break
        if not text:
            continue
        try:
            result = await service.handle(session_id, text)
        except InvalidMessageError as error:
            print(f"[{error}]")
            continue
        suffix = f"   [ferramentas: {', '.join(result.tools_used)}]" if show_tools and result.tools_used else ""
        print(f"\nTom: {result.reply}{suffix}\n")


async def _once(service: ChatService, session_id: str) -> None:
    result = await service.handle(session_id, sys.stdin.read())
    print(result.reply)


async def _run(args: argparse.Namespace) -> None:
    service = build_chat_service()
    try:
        if args.once:
            await _once(service, args.session)
        else:
            await _interactive(service, args.session, args.show_tools)
    finally:
        await service.close()


def main() -> None:
    parser = argparse.ArgumentParser(description="Atendimento da Empório da Música pelo terminal")
    parser.add_argument("--session", default=f"cli-{uuid.uuid4().hex[:8]}")
    parser.add_argument("--once", action="store_true", help="lê uma mensagem do stdin e responde")
    parser.add_argument("--show-tools", action="store_true", help="mostra as ferramentas usadas em cada resposta")
    asyncio.run(_run(parser.parse_args()))


if __name__ == "__main__":
    main()
