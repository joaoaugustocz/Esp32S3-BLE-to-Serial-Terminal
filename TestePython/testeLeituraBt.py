# ble_terminal_win_compat.py
import asyncio
import sys
from bleak import BleakScanner, BleakClient

DEVICE_NAME = "ESP32S3-BLEUART"
SERVICE_UUID = "6E400001-B5A3-F393-E0A9-E50E24DCCA9E".lower()
TX_CHAR_UUID = "6E400003-B5A3-F393-E0A9-E50E24DCCA9E".lower()

def handle_notify(_, data: bytearray):
    sys.stdout.write(data.decode("utf-8", errors="ignore"))
    sys.stdout.flush()

async def scan_devices(timeout=12.0):
    print(f"Varredura BLE por {timeout}s...")
    devices = await BleakScanner.discover(timeout=timeout)
    if not devices:
        print("Nada encontrado. Dê reset no ESP e tente de novo.")
    return devices

def print_devices(devices):
    print("\nDispositivos vistos:")
    for i, d in enumerate(devices):
        print(f"[{i:02d}] {d.name or '(sem nome)'}  [{d.address}]")

def pick_device(devices):
    for d in devices:
        if d.name and DEVICE_NAME in d.name:
            print(f"\nAuto-selecionado por nome: {d.name} [{d.address}]")
            return d
    print("\nDigite o índice ou o endereço do dispositivo desejado:")
    choice = input("> ").strip()
    if choice.isdigit():
        idx = int(choice)
        if 0 <= idx < len(devices):
            return devices[idx]
    for d in devices:
        if d.address.lower() == choice.lower():
            return d
    print("Escolha inválida.")
    return None

async def dump_services(client):
    # Compat: algumas versões expõem .services direto; outras precisam get_services()
    services = None
    try:
        services = client.services  # pode já estar preenchido na tua versão
        if services is None:
            raise AttributeError
    except Exception:
        # tenta método antigo/novo
        try:
            services = await client.get_services()  # se existir
        except Exception:
            services = None

    if services is None:
        print("\n[debug] Não consegui obter a lista de serviços via API desta versão do Bleak.")
        print("Mas podemos seguir tentando start_notify por UUID mesmo.")
        return

    print("\nServiços/characteristics expostos:")
    for srv in services:
        print(f"  SVC {srv.uuid}")
        for ch in srv.characteristics:
            print(f"    CH  {ch.uuid}  props={ch.properties}")

async def connect_and_listen(dev):
    print(f"\nConectando em {dev.name or '(sem nome)'} [{dev.address}]...")
    async with BleakClient(dev) as client:
        if not client.is_connected:
            print("Falha ao conectar.")
            return
        print("Conectado.")

        # 1) Tenta assinar direto por UUID (caminho mais robusto/portável)
        try:
            await client.start_notify(TX_CHAR_UUID, handle_notify)
            print(f"Notify iniciado em {TX_CHAR_UUID}. Lendo... (Ctrl+C p/ sair)")
            try:
                while True:
                    await asyncio.sleep(1)
            except KeyboardInterrupt:
                print("\nParando notify...")
                await client.stop_notify(TX_CHAR_UUID)
            return
        except Exception as e:
            print(f"\nstart_notify por UUID falhou: {e}")
            print("Vou listar serviços para debug...")

        # 2) Se falhou, mostra serviços para descobrirmos o UUID que o Windows expôs
        await dump_services(client)

async def main():
    devices = await scan_devices(timeout=6.0)
    if not devices:
        return
    print_devices(devices)
    dev = pick_device(devices)
    if not dev:
        return
    await connect_and_listen(dev)

if __name__ == "__main__":
    # Em alguns Windows + Python, ajuda usar o SelectorPolicy (normalmente o Bleak já cuida)
    # import asyncio, platform
    # if platform.system() == "Windows":
    #     asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    asyncio.run(main())
