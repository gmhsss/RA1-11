#!/usr/bin/env python3
from main import processar_arquivo

# Testes para o programa principal, verificando se os resultados das expressões processadas 
# a partir de um arquivo de teste estão corretos, comparando os resultados obtidos com os valores esperados,
# e utilizando uma função de comparação com tolerância para lidar com possíveis imprecisões em cálculos de ponto flutuante. 
# Se os resultados estiverem dentro da tolerância esperada, uma mensagem de sucesso é impressa, 
# caso contrário, uma mensagem de erro detalhada é levantada indicando a linha onde ocorreu a discrepância.
def quase(a, b, eps=1e-9):
    return abs(a - b) < eps #a função quase é usada para comparar dois valores de ponto flutuante, a e b, c
 # om uma tolerância definida por eps: se a diferença absoluta entre a e b for menor que eps, a função retorna True, 
 # indicando que os valores são considerados "quase iguais", caso contrário, retorna False.


# A função rodar_testes é responsável por processar um arquivo de teste contendo expressões,
# obter os resultados das expressões processadas e compará-los com os valores esperados.
def rodar_testes():
    resultados, _, _ = processar_arquivo('tests/teste1.txt')
    esperados = [
        8.0,
        10.0,
        15.0,
        125.0,
        8.0,
        2.0,
        8.0,
        10.0,
        10.0,
        20.0,
    ]
    # Comparar os resultados com os valores esperados, 
    # utilizando a função quase para lidar com imprecisões de ponto flutuante, e imprimir mensagens de 
    # erro detalhadas se houver discrepâncias.
    assert len(resultados) == len(esperados)
    for i, (r, e) in enumerate(zip(resultados, esperados), start=1):
        assert quase(r, e), f"linha {i}: esperado {e}, veio {r}"
    print('Testes de execucao passaram.')


if __name__ == '__main__':
    rodar_testes()
