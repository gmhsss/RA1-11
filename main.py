#!/usr/bin/env python3
# Integrantes do grupo:
# 1. Gabriela Sofia -  gabriela-sofia
# 2. Joao Victor Balvedi - JoaoVictorBalvedi
# 3. Rafaella Guerra - gmhsss
# Nome do grupo no Canvas: RA1 11

# import necessário para o tipo de retorno da função main
import json
import math
import sys
from dataclasses import dataclass
from typing import Dict, List, Optional, Tuple


OPERADORES = {"+", "-", "*", "/", "//", "%", "^"}

# dados para a construção da árvore de expressões
@dataclass
class Numero:
    valor: float


@dataclass
class MemoriaRef:
    nome: str


@dataclass
class ResultadoAnterior:
    deslocamento: int


@dataclass
class Binario:
    esquerda: object
    direita: object
    operador: str


@dataclass
class AtribuicaoMemoria:
    valor: object
    nome: str

# classes de exceção para erros léxicos, sintáticos e de execução
class ErroLexico(Exception):
    pass


class ErroSintatico(Exception):
    pass


class ErroExecucao(Exception):
    pass

# classe auxiliar para leitura da linha de entrada
class LeitorLinha:
    def __init__(self, texto: str):
        self.texto = texto
        self.i = 0

    def atual(self) -> Optional[str]:
        if self.i >= len(self.texto):
            return None
        return self.texto[self.i]

    def avancar(self) -> None:
        self.i += 1


# =========================
# AFD DO ANALISADOR LEXICO
# =========================

# O analisador léxico é implementado como um AFD manual, onde cada estado é representado por uma função.
# A função parseExpressao é a função principal que percorre a linha de entrada e delega para os 
# #estados específicos de número, operador e palavra. Ela também valida o balanceamento dos parênteses ao final da leitura.
def parseExpressao(linha: str, tokens: List[str]) -> List[str]:
    leitor = LeitorLinha(linha)
    while leitor.atual() is not None:
        c = leitor.atual()
        if c in " \t\n\r": #ignorar espaços em branco
            leitor.avancar()
        elif c == '(': #token de abertura de parenteses
            tokens.append('(')
            leitor.avancar()
        elif c == ')':
            tokens.append(')')
            leitor.avancar()
        elif c.isdigit() or c == '.': #início de número
            estadoNumero(leitor, tokens)
        elif c in '+-*/%^': #início de operador
            estadoOperador(leitor, tokens)
        elif c.isalpha(): #início de palavra (memória ou RES)
            estadoPalavra(leitor, tokens)
        else:
            raise ErroLexico(f"Caractere invalido: '{c}'")

    validar_parenteses(tokens)
    return tokens

# O estado de número é responsável por ler uma sequência de dígitos, possivelmente contendo um ponto decimal, 
# e formar um token de número. Ele também valida que o número é bem formado 
# (não pode ter mais de um ponto, deve conter pelo menos um dígito, 
# e não pode ser seguido imediatamente por letras ou outro ponto).
def estadoNumero(leitor: LeitorLinha, tokens: List[str]) -> None:
    lexema = ""
    tem_ponto = False
    tem_digito = False

    while leitor.atual() is not None:
        c = leitor.atual() #leitura do caractere atual
        if c.isdigit(): #se for dígito, adiciona ao lexema e marca que tem dígito
            tem_digito = True
            lexema += c
            leitor.avancar()
        elif c == '.':
            if tem_ponto:
                raise ErroLexico(f"Numero malformado: {lexema + c}") #num não pode ter +1ponto, entao + c: para mostrar o ponto extra
            tem_ponto = True
            lexema += c #adiciona o ponto ao lexema que é a string que representa o número
            leitor.avancar()
        else:
            break #sai do loop se encontrar um caractere que não é dígito nem ponto

    if not tem_digito:
        raise ErroLexico(f"Numero malformado: {lexema}")

    proximo = leitor.atual()
    if proximo is not None and (proximo.isalpha() or proximo == '.'): #um número não pode ser seguido imediatamente por uma letra ou 
        # outro ponto, isso indicaria um erro de formatação
        raise ErroLexico(f"Numero malformado perto de: {lexema + proximo}")

    tokens.append(lexema) #adiciona o número completo como um token à lista de tokens


# O estado de operador é responsável por ler operadores aritméticos. 
# Ele trata o caso especial do operador de divisão inteira "//",
# onde se encontra uma barra, verifica se a próxima também é uma barra para formar o token "//".
def estadoOperador(leitor: LeitorLinha, tokens: List[str]) -> None:
    c = leitor.atual()
    if c == '/':
        leitor.avancar()
        if leitor.atual() == '/':
            leitor.avancar()
            tokens.append('//')
        else:
            tokens.append('/')
        return

    tokens.append(c)
    leitor.avancar()


# O estado de palavra é responsável por ler sequências de letras, que podem ser nomes de memória ou o token especial "RES".
# Ele valida que os nomes de memória são formados apenas por letras maiúsculas e que o token "RES" é reconhecido corretamente. 
# Se o lexema formado for "RES", ele é adicionado como um token especial.
def estadoPalavra(leitor: LeitorLinha, tokens: List[str]) -> None:
    lexema = ""
    while leitor.atual() is not None and leitor.atual().isalpha():
        lexema += leitor.atual()
        leitor.avancar()

    if lexema == "RES": # res é um token especial que representa o resultado anterior, 
        #então é adicionado diretamente à lista de tokens
        tokens.append(lexema)
        return

    if not lexema.isupper(): # somente letra maiusculapois isso facilita a distinção 
        #entre tokens de memória e outros tipos de tokens. 
        raise ErroLexico(f"Memoria invalida: {lexema}. Use apenas letras maiusculas.")

    tokens.append(lexema)


# Função para validar a consistência dos parênteses na lista de tokens
def validar_parenteses(tokens: List[str]) -> None:
    saldo = 0
    for token in tokens:
        if token == '(':
            saldo += 1 #cada vez que encontra um parêntese de abertura, incrementa o saldo
        elif token == ')':
            saldo -= 1
        if saldo < 0:
            raise ErroLexico("Parenteses desbalanceados")
    if saldo != 0:
        raise ErroLexico("Parenteses desbalanceados")


# =========================
# PARSER SIMPLES DA EXPRESSAO
# =========================

# O parser é implementado como um processo de construção de uma árvore de expressões 
# a partir da lista de tokens gerada pelo analisador léxico.
# A função construir_arvore é a função principal que inicia o processo de parsing, 
# chamando a função parse_no para construir os nós da árvore. O parser é recursivo e lida
def eh_numero(token: str) -> bool:
    try:
        float(token)
        return True
    except ValueError:
        return False


# A função parse_no é responsável por identificar o tipo de token atual e construir o nó correspondente na árvore.
# Ela trata os casos de número, referência de memória, resultado anterior e expressões parentéticas.
def construir_arvore(tokens: List[str]) -> object:
    no, pos = parse_no(tokens, 0)
    if pos != len(tokens):
        sobra = " ".join(tokens[pos:]) #se após construir a árvore ainda houver tokens não processados, 
        # isso indica um erro de sintaxe, pois a expressão não foi completamente consumida
        raise ErroSintatico(f"Sobrou token depois do fim da expressao: {sobra}")
    return no #a função retorna a raiz da árvore de expressões construída a partir dos tokens


# A função parse_no é a função recursiva que constrói os nós da árvore de expressões. recursiva significa que ela 
# chama a si mesma para processar subexpressões, como as que estão dentro de parênteses.
def parse_no(tokens: List[str], pos: int) -> Tuple[object, int]:
    if pos >= len(tokens): #se a posição atual ultrapassar o número de tokens disponíveis, 
        #isso indica que a expressão terminou de forma inesperada,
        raise ErroSintatico("Fim inesperado da expressao")

    token = tokens[pos] #o token atual é o token na posição indicada por pos na lista de tokens

    if eh_numero(token):
        return Numero(float(token)), pos + 1 #se o token for um número, a função retorna um nó do tipo Numero 
    # contendo o valor numérico do token, e a nova posição é pos + 1, indicando que o próximo token a ser processado será

    if token == '(':
        return parse_parentetico(tokens, pos + 1) #se o token for um parêntese de abertura, a função delega 
    # para parse_parentetico para processar a expressão dentro dos parênteses

    if token.isalpha() and token != 'RES': #se o token for uma sequência de letras (e não for "RES"), 
        # é tratado como uma referência de memória
        return MemoriaRef(token), pos + 1 #a função retorna um nó do tipo MemoriaRef contendo o nome da memória, 
    # e a nova posição é pos + 1

    raise ErroSintatico(f"Token inesperado: {token}")


# A função parse_parentetico é responsável por processar expressões que estão dentro de parênteses.
def parse_parentetico(tokens: List[str], pos: int) -> Tuple[object, int]:
    if pos >= len(tokens):
        raise ErroSintatico("Expressao incompleta")

    itens = []
    while pos < len(tokens) and tokens[pos] != ')': #enquanto não encontrar o parêntese de fechamento, 
        # a função continua processando os tokens dentro dos parênteses
        token = tokens[pos]
        if eh_numero(token) or token == '(' or (token.isalpha() and token != 'RES'):
            no, pos = parse_no(tokens, pos) #se o token for um número, um parêntese de abertura ou uma referência de memória,
            # a função chama parse_no para processar esse token e obter o nó correspondente na árvore
            itens.append(no)
        else:
            itens.append(token)
            pos += 1

    if pos >= len(tokens) or tokens[pos] != ')':
        raise ErroSintatico("Faltou fechar parenteses")

    pos += 1 #avança a posição para além do parêntese de fechamento

    if len(itens) == 1 and isinstance(itens[0], MemoriaRef):
        return itens[0], pos #se dentro dos parênteses houver apenas um item e esse item for uma referência de memória, 
    # a função retorna esse nó diretamente, sem criar um nó adicional para os parênteses

# O caso especial de "RES" é tratado aqui, onde se houver um número seguido de "RES", 
# isso é interpretado como uma referência ao resultado anterior com um deslocamento específico.
    if len(itens) == 2 and isinstance(itens[0], Numero) and itens[1] == 'RES':
        deslocamento = int(itens[0].valor)
        if deslocamento < 0:
            raise ErroSintatico("RES nao aceita numero negativo")
        return ResultadoAnterior(deslocamento), pos

    if len(itens) == 2 and isinstance(itens[1], MemoriaRef):
        return AtribuicaoMemoria(itens[0], itens[1].nome), pos

    if len(itens) == 3 and itens[2] in OPERADORES:
        return Binario(itens[0], itens[1], itens[2]), pos

    raise ErroSintatico(f"Estrutura invalida dentro de parenteses: {itens}")


# =========================
# EXECUCAO DAS EXPRESSOES
# =========================

# A função executarExpressao é responsável por avaliar a expressão representada pela árvore de expressões,
# utilizando a memória para armazenar valores e a lista de resultados para acessar resultados anteriores.
def executarExpressao(no: object, memoria: Dict[str, float], resultados: List[float]) -> float:
    if isinstance(no, Numero):
        return float(no.valor)

    if isinstance(no, MemoriaRef):
        return float(memoria.get(no.nome, 0.0)) #se a memória não tiver um valor para o nome referenciado, 
    # retorna 0.0 por padrão

# O caso de ResultadoAnterior é tratado aqui, onde o deslocamento é usado para acessar o resultado anterior 
# na lista de resultados.
    if isinstance(no, ResultadoAnterior):
        if no.deslocamento >= len(resultados):
            raise ErroExecucao(f"Nao existe resultado para ({no.deslocamento} RES)")
        return float(resultados[-1 - no.deslocamento])

# O caso de AtribuicaoMemoria é tratado aqui, onde a expressão do valor é avaliada e o resultado é armazenado na memória 
# com o nome especificado.
    if isinstance(no, AtribuicaoMemoria):
        valor = executarExpressao(no.valor, memoria, resultados)
        memoria[no.nome] = valor
        return valor

# O caso de Binario é tratado aqui, onde as expressões da esquerda e da direita são avaliadas recursivamente,
# e a operação especificada pelo operador é aplicada aos resultados. A função suporta os operadores aritméticos básicos, 
# bem como a potência, divisão inteira e módulo. Para a potência, é ver ificado que o expoente é um inteiro positivo, 
# caso contrário, é levantada uma exceção de execução.
    if isinstance(no, Binario):
        a = executarExpressao(no.esquerda, memoria, resultados)
        b = executarExpressao(no.direita, memoria, resultados)
        if no.operador == '+':
            return float(a + b)
        if no.operador == '-':
            return float(a - b)
        if no.operador == '*':
            return float(a * b)
        if no.operador == '/':
            return float(a / b)
        if no.operador == '//':
            return float(int(a) // int(b))
        if no.operador == '%':
            return float(int(a) % int(b))
        if no.operador == '^':
            expoente = int(b)
            if expoente < 0:
                raise ErroExecucao("Potencia aceita apenas expoente inteiro positivo")
            return float(a ** expoente)

    raise ErroExecucao("Expressao nao reconhecida")


# =========================
# LEITURA E SAIDA
# =========================

# A função lerArquivo é responsável por ler as linhas de um arquivo de entrada e armazená-las em uma lista. 
# Ela trata o caso de arquivo não encontrado, levantando uma exceção apropriada.
def lerArquivo(nomeArquivo: str, linhas: List[str]) -> List[str]:
    try:
        with open(nomeArquivo, 'r', encoding='utf-8') as f:
            for linha in f:
                linha = linha.strip()
                if linha:
                    linhas.append(linha)
    except FileNotFoundError:
        raise FileNotFoundError(f"Nao foi possivel abrir o arquivo: {nomeArquivo}")
    return linhas

# A função exibirResultados é responsável por imprimir os resultados das expressões avaliadas, 
# formatando-os com seis casas decimais e indicando a linha correspondente.
def exibirResultados(resultados: List[float]) -> None:
    print("Resultados:")
    for i, valor in enumerate(resultados, start=1):
        print(f"linha {i}: {valor:.6f}")


# =========================
# GERACAO DE ASSEMBLY ARMv7
# =========================

# A função gerarAssembly é responsável por gerar o código assembly para ARMv7 a partir da lista de árvores de expressões.
# Ela mantém um dicionário de constantes para evitar duplicação de valores literais no código assembly, 
# e uma lista de linhas de código que serão escritas no arquivo de saída. 
# A função define funções auxiliares para emitir código assembly, gerar rótulos únicos e coletar 
# referências de memória usadas nas expressões. O código assembly gerado inclui a implementação de operações aritméticas 
# e funções auxiliares para divisão inteira e módulo, além de alocar espaço para constantes e variáveis de memória.
def _nome_memoria_seguro(nome: str) -> str:
    return f"mem_{nome}"


# A função gerarAssembly percorre cada árvore de expressão, emitindo o código assembly correspondente para avaliar 
# a expressão e armazenar o resultado em um local específico na memória.
def gerarAssembly(programa_tokens: List[List[str]], arvores: List[object], nome_saida: str = 'out/ultimo_assembly.s') -> str:
    constantes: Dict[float, str] = {1.0: 'const_one'}
    memorias = sorted(_coletar_memorias(arvores))
    linhas: List[str] = []
    contador_const = 0
    contador_label = 0

# A função nova_constante é responsável por atribuir um rótulo único para cada valor constante encontrado nas expressões,
# garantindo que o mesmo valor seja referenciado pelo mesmo rótulo no código assembly, evitando duplicação de constantes. 
# Ela verifica se o valor já foi registrado no dicionário de constantes e retorna o rótulo correspondente, 
# ou cria um novo rótulo se o valor ainda não tiver sido registrado.
    def nova_constante(valor: float) -> str:
        nonlocal contador_const
        valor = float(valor)
        if valor not in constantes:
            nome = f"const_{contador_const}"
            contador_const += 1
            constantes[valor] = nome
        return constantes[valor]

    def novo_label(base: str) -> str:
        nonlocal contador_label
        nome = f"{base}_{contador_label}"
        contador_label += 1
        return nome

# A função emit é responsável por adicionar uma linha de código assembly 
# à lista de linhas que serão escritas no arquivo de saída.
    def emit(texto: str) -> None:
        linhas.append(texto)

# A função emitir_no é a função recursiva que percorre a árvore de expressões e emite o código assembly 
# correspondente para cada tipo de nó.
    def emitir_carrega_constante(valor: float) -> None:
        rot = nova_constante(valor)
        emit(f"    LDR r0, ={rot}")
        emit("    VLDR d0, [r0]")

# A função emitir_no trata os casos de número, referência de memória, resultado anterior, 
# atribuição de memória e operações binárias.
    def emitir_no(no: object, indice_linha: int) -> None:
        if isinstance(no, Numero):
            emitir_carrega_constante(no.valor)
            return

        if isinstance(no, MemoriaRef):
            emit(f"    LDR r0, ={_nome_memoria_seguro(no.nome)}")
            emit("    VLDR d0, [r0]")
            return # para acessar o valor armazenado na memória referenciada por no.nome, o código assembly carrega o 
        # endereço da variável de memória usando LDR e depois carrega o valor dessa variável para o registrador de ponto 
        # flutuante d0 usando VLDR

        if isinstance(no, ResultadoAnterior):
            ref = indice_linha - 1 - no.deslocamento
            if ref < 0:
                raise ErroExecucao(f"RES invalido na geracao de assembly: linha {indice_linha + 1}")
            emit(f"    LDR r0, =result_{ref}")
            emit("    VLDR d0, [r0]")
            return # para acessar o resultado anterior, o código assembly calcula a referência do 
        # resultado usando o índice da linha atual e o deslocamento especificado, e então carrega o valor do 
        # resultado anterior para o registrador d0 usando LDR e VLDR com o rótulo result_{ref} que foi definido na 
        # seção de dados do código assembly para armazenar os resultados das expressões anteriores em memória.

        if isinstance(no, AtribuicaoMemoria):
            emitir_no(no.valor, indice_linha)
            emit(f"    LDR r0, ={_nome_memoria_seguro(no.nome)}")
            emit("    VSTR d0, [r0]")
            return # para atribuir um valor a uma variável de memória, o código assembly primeiro emite o 
        # código para avaliar a expressão do valor,
        # armazenando o resultado no registrador d0. Em seguida, ele carrega o endereço da variável de memória usando 
        # LDR e armazena o valor de d0 nessa variável usando VSTR, com o rótulo gerado por _nome_memoria_seguro 
        # para garantir um nome de rótulo válido no código assembly.

        if isinstance(no, Binario):
            emitir_no(no.esquerda, indice_linha)
            emit("    VPUSH {d0}")
            emitir_no(no.direita, indice_linha)
            emit("    VPOP {d1}")

            if no.operador == '+':
                emit("    VADD.F64 d0, d1, d0")

            elif no.operador == '-':
                emit("    VSUB.F64 d0, d1, d0")

            elif no.operador == '*':
                emit("    VMUL.F64 d0, d1, d0")

            elif no.operador == '/':
                emit("    VDIV.F64 d0, d1, d0")

            elif no.operador == '//':
                emit("    VCVT.S32.F64 s2, d1")
                emit("    VCVT.S32.F64 s0, d0")
                emit("    VMOV r0, s2")
                emit("    VMOV r1, s0")
                emit("    BL div_int_signed")
                emit("    VMOV s4, r0")
                emit("    VCVT.F64.S32 d0, s4")

            elif no.operador == '%':
                emit("    VCVT.S32.F64 s2, d1")
                emit("    VCVT.S32.F64 s0, d0")
                emit("    VMOV r0, s2")
                emit("    VMOV r1, s0")
                emit("    BL mod_int_signed")
                emit("    VMOV s4, r0")
                emit("    VCVT.F64.S32 d0, s4")

            elif no.operador == '^':
                loop_label = novo_label("pow_loop")
                fim_label = novo_label("pow_fim")

                emit("    VMOV.F64 d3, d1")
                emit("    VCVT.S32.F64 s0, d0")
                emit("    VMOV r5, s0")
                emit("    LDR r0, =const_one")
                emit("    VLDR d2, [r0]")

                emit(f"{loop_label}:")
                emit("    CMP r5, #0")
                emit(f"    BEQ {fim_label}")
                emit("    VMUL.F64 d2, d2, d3")
                emit("    SUB r5, r5, #1")
                emit(f"    B {loop_label}")
                emit(f"{fim_label}:")
                emit("    VMOV.F64 d0, d2")
            return

        raise ErroExecucao("Nao foi possivel gerar assembly para a expressao")

    emit(".syntax unified")
    emit(".arm")
    emit(".text")
    emit(".global _start")
    emit(".global div_int_signed")
    emit(".global mod_int_signed")
    emit(".global udiv32")
    emit("_start:")

# O código assembly gerado para cada expressão é organizado de forma que o resultado de cada expressão 
# seja armazenado em um local específico na memória, identificado por result_{i}, onde i é o índice da linha 
# correspondente à expressão. Isso permite que os resultados sejam acessados posteriormente, por exemplo, 
# para expressões que fazem referência a resultados anteriores usando o token "RES".
    for i, no in enumerate(arvores):
        emit(f"    @ linha {i + 1}")
        emitir_no(no, i)
        emit(f"    LDR r0, =result_{i}")
        emit("    VSTR d0, [r0]")
        emit("")

    emit("    B fim")
    emit("")
    emit("fim:")
    emit("    B fim")
    emit("")

    emit("@ ----------------------------------------")
    emit("@ div_int_signed")
    emit("@ entrada:")
    emit("@   r0 = dividendo")
    emit("@   r1 = divisor")
    emit("@ saida:")
    emit("@   r0 = quociente inteiro com sinal")
    emit("@ ----------------------------------------")
    emit("div_int_signed:")
    emit("    PUSH {r4-r7, lr}")
    emit("    CMP r1, #0")
    emit("    MOVEQ r0, #0")
    emit("    POPEQ {r4-r7, pc}")
    emit("    MOV r4, r0")
    emit("    MOV r5, r1")
    emit("    MOV r6, #0")
    emit("    CMP r0, #0")
    emit("    RSBLT r0, r0, #0")
    emit("    EORLT r6, r6, #1")
    emit("    CMP r1, #0")
    emit("    RSBLT r1, r1, #0")
    emit("    EORLT r6, r6, #1")
    emit("    BL udiv32")
    emit("    CMP r6, #0")
    emit("    RSBNE r0, r0, #0")
    emit("    POP {r4-r7, pc}")
    emit("")

    emit("@ ----------------------------------------")
    emit("@ mod_int_signed")
    emit("@ entrada:")
    emit("@   r0 = dividendo")
    emit("@   r1 = divisor")
    emit("@ saida:")
    emit("@   r0 = resto")
    emit("@ ----------------------------------------")
    emit("mod_int_signed:")
    emit("    PUSH {r4-r7, lr}")
    emit("    CMP r1, #0")
    emit("    MOVEQ r0, #0")
    emit("    POPEQ {r4-r7, pc}")
    emit("    MOV r4, r0")
    emit("    MOV r5, r1")
    emit("    BL div_int_signed")
    emit("    MUL r6, r0, r5")
    emit("    SUB r0, r4, r6")
    emit("    POP {r4-r7, pc}")
    emit("")

    emit("@ ----------------------------------------")
    emit("@ udiv32")
    emit("@ divisao inteira sem sinal, por software")
    emit("@ entrada:")
    emit("@   r0 = dividendo >= 0")
    emit("@   r1 = divisor > 0")
    emit("@ saida:")
    emit("@   r0 = quociente")
    emit("@ ----------------------------------------")
    emit("udiv32:")
    emit("    PUSH {r2-r4, lr}")
    emit("    MOV r2, #0")
    emit("    MOV r3, #0")
    emit("    MOV r4, #32")
    emit("udiv32_loop:")
    emit("    SUBS r4, r4, #1")
    emit("    MOV r2, r2, LSL #1")
    emit("    MOV r3, r3, LSL #1")
    emit("    ORR r3, r3, r0, LSR #31")
    emit("    MOV r0, r0, LSL #1")
    emit("    CMP r3, r1")
    emit("    SUBCS r3, r3, r1")
    emit("    ORRCS r2, r2, #1")
    emit("    CMP r4, #0")
    emit("    BNE udiv32_loop")
    emit("    MOV r0, r2")
    emit("    POP {r2-r4, pc}")
    emit("")

    emit(".data") #a seção de dados do código assembly é onde são definidas as constantes e as variáveis de 
    # memória usadas pelo programa.
    emit(".align 3") #alinha os dados a endereços múltiplos de 8 bytes, 
    # o que é necessário para acessar os valores como double-precision floats

# As constantes são definidas primeiro, com um rótulo para cada valor, seguido pelas variáveis de memória e 
# pelos locais para armazenar os resultados das expressões.
    for valor, rotulo in sorted(constantes.items(), key=lambda x: x[1]):
        emit(f"{rotulo}: .double {valor}")

# As variáveis de memória são definidas com rótulos gerados por _nome_memoria_seguro para garantir que 
# os nomes sejam válidos no código assembly,
    for mem in memorias:
        emit(f"{_nome_memoria_seguro(mem)}: .double 0.0")

# Os locais para armazenar os resultados das expressões são definidos com rótulos result_{i}, 
# onde i é o índice da linha correspondente à expressão,
    for i in range(len(arvores)):
        emit(f"result_{i}: .double 0.0")

    codigo = "\n".join(linhas) + "\n"
    with open(nome_saida, 'w', encoding='utf-8') as f: #escreve o código assembly gerado em um arquivo de saída, 
        # garantindo que o arquivo seja criado ou sobrescrito se já existir
        f.write(codigo)
    return codigo

def _coletar_memorias(arvores: List[object]) -> set:
    achadas = set() #a função andar percorre a árvore de expressões, 
    # verificando cada nó para identificar referências de memória e atribuições de memória.

# Se um nó é do tipo MemoriaRef, o nome da memória é adicionado ao conjunto de memórias encontradas.
# Se um nó é do tipo AtribuicaoMemoria, o nome da memória é adicionado ao conjunto, 
# e a função é chamada recursivamente para percorrer a expressão do valor associada à atribuição, 
# garantindo que todas as referências de memória dentro dessa expressão também sejam coletadas.
# Se um nó é do tipo Binario, a função é chamada recursivamente para percorrer as subárvores da esquerda e da 
# direita, garantindo que todas as referências de memória dentro dessas subexpressões sejam coletadas.
    def andar(no: object) -> None:
        if isinstance(no, MemoriaRef):
            achadas.add(no.nome)
        elif isinstance(no, AtribuicaoMemoria):
            achadas.add(no.nome)
            andar(no.valor)
        elif isinstance(no, Binario):
            andar(no.esquerda)
            andar(no.direita)

# A função _coletar_memorias percorre cada árvore de expressão na lista de árvores, chamando a função 
# andar para coletar as referências de memória usadas em todas as expressões. O resultado é um conjunto de 
# nomes de memória que são utilizados nas expressões, o que é útil para a geração do código assembly, onde é 
# necessário alocar espaço para essas variáveis de memória.
    for arv in arvores:
        andar(arv)
    return achadas


# =========================
# APOIO
# =========================

# A função salvar_tokens é responsável por salvar a lista de tokens gerada para cada linha de expressão 
# em um arquivo de saída,
# formatando cada linha com o número da linha e a lista de tokens correspondente. O arquivo de saída 
# é criado ou sobrescrito se já existir, e os tokens são salvos em formato JSON para facilitar a leitura e a depuração.
def salvar_tokens(programa_tokens: List[List[str]], nome_saida: str = 'out/ultimos_tokens.txt') -> None:
    with open(nome_saida, 'w', encoding='utf-8') as f:
        for i, tokens in enumerate(programa_tokens, start=1):
            f.write(f"linha {i}: {json.dumps(tokens, ensure_ascii=False)}\n")

def compilar_arquivo(nome_arquivo: str) -> Tuple[List[List[str]], List[object]]:
    linhas: List[str] = []
    lerArquivo(nome_arquivo, linhas)

    programa_tokens: List[List[str]] = []
    arvores: List[object] = []

    for numero_linha, linha in enumerate(linhas, start=1):
        tokens: List[str] = []
        try:
            parseExpressao(linha, tokens)
            arvore = construir_arvore(tokens)
        except (ErroLexico, ErroSintatico, ErroExecucao, ZeroDivisionError) as e:
            raise type(e)(f"Erro na linha {numero_linha}: {e}")

        programa_tokens.append(tokens)
        arvores.append(arvore)

    return programa_tokens, arvores

# A função processar_arquivo é responsável por ler as linhas de um arquivo de entrada, 
# processar cada linha para gerar os tokens, construir a árvore de expressões e avaliar o resultado de cada expressão,
# armazenando os resultados, os tokens e as árvores em listas correspondentes. Ela também trata os erros 
# léxicos, sintáticos e de execução, levantando exceções com mensagens que indicam a linha onde o erro 
# ocorreu para facilitar a depuração.
def processar_arquivo(nome_arquivo: str) -> Tuple[List[float], List[List[str]], List[object]]:
    linhas: List[str] = []
    lerArquivo(nome_arquivo, linhas)

    memoria: Dict[str, float] = {}
    resultados: List[float] = []
    programa_tokens: List[List[str]] = []
    arvores: List[object] = []

    for numero_linha, linha in enumerate(linhas, start=1):
        tokens: List[str] = []
        try:
            parseExpressao(linha, tokens)
            arvore = construir_arvore(tokens)
            valor = executarExpressao(arvore, memoria, resultados)
        except (ErroLexico, ErroSintatico, ErroExecucao, ZeroDivisionError) as e:
            raise type(e)(f"Erro na linha {numero_linha}: {e}")

        programa_tokens.append(tokens)
        arvores.append(arvore)
        resultados.append(valor)

    return resultados, programa_tokens, arvores


def main() -> int:
    if len(sys.argv) != 2:
        print("Uso: python3 main.py arquivo_teste.txt")
        return 1

    nome_arquivo = sys.argv[1]

    try:
        programa_tokens, arvores = compilar_arquivo(nome_arquivo)
        salvar_tokens(programa_tokens)
        gerarAssembly(programa_tokens, arvores)
        print("Compilacao concluida com sucesso.")
        print("\nArquivos gerados:")
        print("- out/ultimos_tokens.txt")
        print("- out/ultimo_assembly.s")
    except Exception as e: #captura qualquer exceção que possa ocorrer durante o processamento do arquivo, 
        # seja ela um erro léxico, sintático, de execução ou outro tipo de erro inesperado. 
        # A mensagem de erro é impressa na saída padrão, e a função retorna 1 para indicar que ocorreu 
        # um erro durante a execução do programa.
        print(str(e))
        return 1

    return 0 #se o processamento for concluído com sucesso, a função retorna 0 para indicar que o programa foi executado sem erros


if __name__ == '__main__':
    raise SystemExit(main())
