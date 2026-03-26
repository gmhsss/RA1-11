#!/usr/bin/env python3
# Integrantes do grupo:
# 1. Gabriela Sofia -  gabriela-sofia
# 2. Rafaella Guerra - gmhsss
# Nome do grupo no Canvas: RA1 11
from main import ErroLexico, parseExpressao

# Testes para o analisador léxico, verificando se os tokens gerados para expressões válidas estão 
# corretos e se expressões inválidas geram erros léxicos conforme esperado.
def testa_valido(texto, esperado):
    tokens = []
    parseExpressao(texto, tokens)
    assert tokens == esperado, f"esperado {esperado}, veio {tokens}"

# Testes para o analisador léxico, verificando se expressões inválidas geram erros léxicos conforme esperado.
def testa_invalido(texto):
    try:
        parseExpressao(texto, [])
        raise AssertionError(f"era para falhar: {texto}")
    except ErroLexico:
        pass

# Função para rodar os testes do analisador léxico, incluindo casos de expressões válidas e inválidas,
# e imprimir uma mensagem de sucesso se todos os testes passarem.
def rodar_testes():
    testa_valido("(3.14 2.0 +)", ['(', '3.14', '2.0', '+', ')'])
    testa_valido("((1 2 +) (3 4 *) /)", ['(', '(', '1', '2', '+', ')', '(', '3', '4', '*', ')', '/', ')'])
    testa_valido("(5 RES)", ['(', '5', 'RES', ')'])
    testa_valido("(10.5 MEM)", ['(', '10.5', 'MEM', ')'])
    testa_valido("(VAR)", ['(', 'VAR', ')'])
    testa_valido("(9 2 //)", ['(', '9', '2', '//', ')'])

    testa_invalido("(3.14.5 2 +)")
    testa_invalido("(3,45 2 +)")
    testa_invalido("(3.1 2 &)")
    testa_invalido("(contador)")
    testa_invalido("((3 2 +)")

    print("Testes do analisador lexico passaram.")


if __name__ == '__main__':
    rodar_testes()
