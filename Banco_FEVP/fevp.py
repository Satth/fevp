import time
import os
from getpass import getpass
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey, Ed25519PublicKey
from cryptography.hazmat.primitives import serialization

# Simulação de um banco de dados global
banco_de_dados = []
contas = []


def cadastro_do_usuario():
    print('╔══════════════════════════════╗')
    print('║      CRIAR NOVA CONTA        ║')
    print('╠══════════════════════════════╣')
    saldo_do_user = float(input("Digite seu saldo total:  "))
    print("Digite seu nome completo")
    print('\033[33mNome de usuário: \033[0m ')
    username_user = input('>>  ').strip().lower()
    print("A senha deve ter no mínimo 6 caracteres no total, com letras maiúsculas, minúsculas, símbolos e números")
    print('\033[33mSenha:\033[0m')
    password_user = getpass(">>  ").strip()

    if len(password_user) < 6:
        print("A senha é muito curta")
        return

    for conta in banco_de_dados:
        if conta["username"] == username_user:
            print("Usuário já cadastrado! Tente outro nome.")
            return

    # Verificação de requisitos da senha
    tem_maiuscula = any(c.isupper() for c in password_user)
    tem_minuscula = any(c.islower() for c in password_user)
    tem_numero = any(c.isdigit() for c in password_user)
    tem_simbolo = any(not c.isalnum() for c in password_user)

    if not (tem_maiuscula and tem_minuscula and tem_numero and tem_simbolo):
        print("A senha não atende aos requisitos mínimos.")
        print("Ela deve conter pelo menos uma letra maiúscula, uma minúscula, um número e um símbolo.")
        return

    private_key = Ed25519PrivateKey.generate()
    public_key = private_key.public_key()

    assinatura = private_key.sign(password_user.encode())

    private_bytes = private_key.private_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PrivateFormat.Raw,
        encryption_algorithm=serialization.NoEncryption()
    )
    public_bytes = public_key.public_bytes(
        encoding=serialization.Encoding.Raw,
        format=serialization.PublicFormat.Raw
    )

    conta = {
        "numero": len(banco_de_dados) + 1,
        "username": username_user,
        "saldo": saldo_do_user,
        "historico": [],
        "assinatura": assinatura,
        "public_key": public_bytes,
        "private_key": private_bytes,
        "senha": password_user
    }

    banco_de_dados.append(conta)
    contas.append(conta)

    print(f"\033[0;32mConta criada com sucesso! Número da conta: {conta['numero']}\033[0m")
    return conta


def login_do_usuario():
    print('╔══════════════════════════════╗')
    print('║         PAINEL DE LOGIN      ║')
    print('╠══════════════════════════════╣')
    print("\033[33mDigite seu nome completo\033[0m:")
    username_login = input(">> ").strip().lower()

    print("\033[33mDigite sua senha:\033[0m")
    password_login = getpass(">> ").strip()

    for conta in banco_de_dados:
        if conta["username"] == username_login:
            public_key_bytes = conta["public_key"]
            assinatura = conta["assinatura"]

            try:
                public_key = Ed25519PublicKey.from_public_bytes(public_key_bytes)
                public_key.verify(assinatura, password_login.encode())
                print("\033[0;32mAcesso liberado!!\033[0m")
                return conta
            except Exception:
                break

    print("\033[31mUsuário ou senha incorretos.\033[0m")
    return None


def encontrar_conta(numero):
    for conta in contas:
        if conta["numero"] == numero:
            return conta
    return None


def depositar_dinheiro(conta):
    try:
        valor = float(input("Digite o valor que deseja depositar >> "))
    except ValueError:
        print("\033[31mEntrada inválida. Tente novamente.\033[0m")
        return

    if valor <= 0:
        print("\033[31mValor inválido. Depósito não realizado.\033[0m")
        return

    conta["saldo"] += valor
    conta["historico"].append(f"Depósito de R$ {valor:.2f}")
    print(f"\033[0;32mDepósito realizado com sucesso. Novo saldo: R$ {conta['saldo']:.2f}\033[0m")


def sacar_dinheiro(conta):
    try:
        valor = float(input("Digite o valor para saque: "))
    except ValueError:
        print("\033[31mEntrada inválida. Tente novamente.\033[0m")
        return

    if valor <= 0:
        print("\033[31mValor inválido. Saque não realizado.\033[0m")
        return

    if conta["saldo"] < valor:
        print("\033[31mSaldo insuficiente para saque.\033[0m")
        return

    conta["saldo"] -= valor
    conta["historico"].append(f"Saque de R$ {valor:.2f}")
    print(f"\033[0;32mSaque realizado com sucesso. Saldo restante: R$ {conta['saldo']:.2f}\033[0m")


def transferir_dinheiro(conta_origem):
    try:
        numero_destino = int(input("Digite o número da conta destino: "))
        valor = float(input("Digite o valor para transferência: "))
    except ValueError:
        print("\033[31mEntrada inválida. Tente novamente.\033[0m")
        return

    conta_destino = encontrar_conta(numero_destino)

    if conta_destino is None:
        print("\033[31mConta destino não encontrada.\033[0m")
        return

    if valor <= 0:
        print("\033[31mValor inválido. Transferência não realizada.\033[0m")
        return

    if conta_origem["saldo"] < valor:
        print("\033[31mSaldo insuficiente para transferência.\033[0m")
        return

    conta_origem["saldo"] -= valor
    conta_destino["saldo"] += valor

    conta_origem["historico"].append(f"Transferência de R$ {valor:.2f} para conta {conta_destino['numero']}")
    conta_destino["historico"].append(f"Recebimento de R$ {valor:.2f} da conta {conta_origem['numero']}")

    print(f"\033[0;32mTransferência realizada com sucesso. Saldo atual: R$ {conta_origem['saldo']:.2f}\033[0m")


def consultar_saldo(conta):
    print(f"\nSaldo atual: R$ {conta['saldo']:.2f}")
    print("Últimas movimentações:")
    for mov in conta["historico"][-5:]:
        print(f"- {mov}")


def menu(conta_logada):
    while True:
        print("\n=== MENU ===")
        print("1. Depositar dinheiro")
        print("2. Sacar dinheiro")
        print("3. Transferir dinheiro")
        print("4. Consultar saldo")
        print("5. Sair")
        opcao = input("Escolha uma opção: ")

        if opcao == "1":
            depositar_dinheiro(conta_logada)
        elif opcao == "2":
            sacar_dinheiro(conta_logada)
        elif opcao == "3":
            transferir_dinheiro(conta_logada)
        elif opcao == "4":
            consultar_saldo(conta_logada)
        elif opcao == "5":
            print("Saindo da conta...")
            break
        else:
            print("Opção inválida")


# ===== PONTO DE ENTRADA DO PROGRAMA =====
if __name__ == "__main__":
    
    while True:
        print("╔══════════════════════════════╗")
        print("║   SISTEMA BANCÁRIO DIGITAL   ║")
        print("╠══════════════════════════════╣")
        print("1 - Entrar na minha conta")
        print("2 - Criar nova conta")
        print("3 - Finalizar Programa.")
        escolha = input("Digite o número desejado: ").strip()

        if escolha == "1":
            os.system('cls' if os.name == 'nt' else 'clear')
            conta_logada = login_do_usuario()
            if conta_logada:
                menu(conta_logada)

        elif escolha == "2":
            os.system('cls' if os.name == 'nt' else 'clear')
            conta_criada = cadastro_do_usuario()
            if conta_criada:
                menu(conta_criada)

        elif escolha == "3":
            os.system('cls')
            print("Finalizando o Programa...")
            time.sleep(2)
            break