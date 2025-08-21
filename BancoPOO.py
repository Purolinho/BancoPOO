import textwrap
from abc import ABC, abstractmethod
from datetime import datetime


class Usuario:
    def __init__(self, endereco):
        self.endereco = endereco
        self.contas = []

    def executar_transacao(self, conta, operacao):
        operacao.registrar(conta)

    def vincular_conta(self, conta):
        self.contas.append(conta)


class Pessoa(Usuario):
    def __init__(self, nome, nascimento, cpf, endereco):
        super().__init__(endereco)
        self.nome = nome
        self.nascimento = nascimento
        self.cpf = cpf


class ContaBancaria:
    def __init__(self, numero, titular):
        self._saldo = 0.0
        self._numero = numero
        self._agencia = "0001"
        self._titular = titular
        self._historico = Registro()

    @classmethod
    def criar_conta(cls, titular, numero):
        return cls(numero, titular)

    @property
    def saldo(self):
        return self._saldo

    @property
    def numero(self):
        return self._numero

    @property
    def agencia(self):
        return self._agencia

    @property
    def titular(self):
        return self._titular

    @property
    def historico(self):
        return self._historico

    def saque(self, valor):
        if valor <= 0:
            print("\n@@@ Valor de saque inválido. @@@")
            return False

        if valor > self._saldo:
            print("\n@@@ Saldo insuficiente. @@@")
            return False

        self._saldo -= valor
        print("\n=== Saque efetuado com sucesso! ===")
        return True

    def deposito(self, valor):
        if valor <= 0:
            print("\n@@@ Valor de depósito inválido. @@@")
            return False

        self._saldo += valor
        print("\n=== Depósito efetuado com sucesso! ===")
        return True


class ContaCorrente(ContaBancaria):
    def __init__(self, numero, titular, limite=500, limite_saques=3):
        super().__init__(numero, titular)
        self._limite = limite
        self._limite_saques = limite_saques

    def saque(self, valor):
        qtd_saques = len([mov for mov in self.historico.movimentos if mov["tipo"] == Saque.__name__])

        if valor > self._limite:
            print("\n@@@ Valor excede o limite permitido. @@@")
            return False

        if qtd_saques >= self._limite_saques:
            print("\n@@@ Limite de saques atingido. @@@")
            return False

        return super().saque(valor)

    def __str__(self):
        return f"""
        Agência:\t{self.agencia}
        Conta:\t\t{self.numero}
        Titular:\t{self.titular.nome}
        """


class Registro:
    def __init__(self):
        self._movimentos = []

    @property
    def movimentos(self):
        return self._movimentos

    def adicionar(self, operacao):
        self._movimentos.append({
            "tipo": operacao.__class__.__name__,
            "valor": operacao.valor,
            "data": datetime.now().strftime("%d/%m/%Y %H:%M:%S")
        })


class Operacao(ABC):
    @property
    @abstractmethod
    def valor(self):
        pass

    @abstractmethod
    def registrar(self, conta):
        pass


class Saque(Operacao):
    def __init__(self, valor):
        self._valor = valor

    @property
    def valor(self):
        return self._valor

    def registrar(self, conta):
        if conta.saque(self.valor):
            conta.historico.adicionar(self)


class Deposito(Operacao):
    def __init__(self, valor):
        self._valor = valor

    @property
    def valor(self):
        return self._valor

    def registrar(self, conta):
        if conta.deposito(self.valor):
            conta.historico.adicionar(self)


# -------- Funções utilitárias --------

def exibir_menu():
    opcoes = """
    ============= BANCO DIGITAL =============
    [1] Depositar
    [2] Sacar
    [3] Extrato
    [4] Nova conta
    [5] Listar contas
    [6] Novo cliente
    [0] Sair
    => """
    return input(textwrap.dedent(opcoes))


def buscar_cliente(cpf, lista_clientes):
    return next((c for c in lista_clientes if c.cpf == cpf), None)


def selecionar_conta(cliente):
    if not cliente.contas:
        print("\n@@@ Cliente não possui contas vinculadas. @@@")
        return None

    if len(cliente.contas) == 1:
        return cliente.contas[0]

    print("\n=== Contas disponíveis ===")
    for i, conta in enumerate(cliente.contas, start=1):
        print(f"[{i}] Conta {conta.numero} - Agência {conta.agencia}")
    escolha = int(input("Escolha uma conta: "))
    return cliente.contas[escolha - 1]


def operacao_deposito(clientes):
    cpf = input("CPF do cliente: ")
    cliente = buscar_cliente(cpf, clientes)

    if not cliente:
        print("\n@@@ Cliente não localizado! @@@")
        return

    conta = selecionar_conta(cliente)
    if not conta:
        return

    valor = float(input("Valor do depósito: "))
    cliente.executar_transacao(conta, Deposito(valor))


def operacao_saque(clientes):
    cpf = input("CPF do cliente: ")
    cliente = buscar_cliente(cpf, clientes)

    if not cliente:
        print("\n@@@ Cliente não localizado! @@@")
        return

    conta = selecionar_conta(cliente)
    if not conta:
        return

    valor = float(input("Valor do saque: "))
    cliente.executar_transacao(conta, Saque(valor))


def mostrar_extrato(clientes):
    cpf = input("CPF do cliente: ")
    cliente = buscar_cliente(cpf, clientes)

    if not cliente:
        print("\n@@@ Cliente não localizado! @@@")
        return

    conta = selecionar_conta(cliente)
    if not conta:
        return

    print("\n=========== EXTRATO ==========")
    if not conta.historico.movimentos:
        print("Nenhuma movimentação registrada.")
    else:
        for mov in conta.historico.movimentos:
            print(f"{mov['tipo']}: R$ {mov['valor']:.2f} em {mov['data']}")

    print(f"\nSaldo atual: R$ {conta.saldo:.2f}")
    print("===============================")


def novo_cliente(clientes):
    cpf = input("CPF (somente números): ")
    if buscar_cliente(cpf, clientes):
        print("\n@@@ Já existe cliente com esse CPF. @@@")
        return

    nome = input("Nome completo: ")
    nascimento = input("Data de nascimento (dd/mm/aaaa): ")
    endereco = input("Endereço (rua, nº - bairro - cidade/UF): ")

    cliente = Pessoa(nome, nascimento, cpf, endereco)
    clientes.append(cliente)

    print("\n=== Cliente cadastrado com sucesso! ===")


def nova_conta(clientes, contas):
    cpf = input("CPF do titular: ")
    cliente = buscar_cliente(cpf, clientes)

    if not cliente:
        print("\n@@@ Cliente não encontrado. Crie primeiro o cliente. @@@")
        return

    numero = len(contas) + 1
    conta = ContaCorrente.criar_conta(cliente, numero)
    contas.append(conta)
    cliente.vincular_conta(conta)

    print("\n=== Conta criada com sucesso! ===")


def listar_contas(contas):
    for conta in contas:
        print("=" * 80)
        print(conta)


# --------- Execução principal ---------

def main():
    clientes = []
    contas = []

    while True:
        escolha = exibir_menu()

        if escolha == "1":
            operacao_deposito(clientes)
        elif escolha == "2":
            operacao_saque(clientes)
        elif escolha == "3":
            mostrar_extrato(clientes)
        elif escolha == "4":
            nova_conta(clientes, contas)
        elif escolha == "5":
            listar_contas(contas)
        elif escolha == "6":
            novo_cliente(clientes)
        elif escolha == "0":
            print("Encerrando o sistema...")
            break
        else:
            print("\n@@@ Opção inválida. Tente novamente. @@@")


if __name__ == "__main__":
    main()
