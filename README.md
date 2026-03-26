# Analisador Léxico e Gerador de Assembly para ARMv7

Instituição: PUC-PR  
Disciplina: INTERPRETADORES
Professor: Frank ALCANTARA 
Grupo no Canvas: RA1 11

Integrantes do grupo com users do GitHub:
1. Gabriela Sofia - gabriela-sofia
2. Rafaella Guerra - gmhsss


---

## O que o projeto faz

Este trabalho lê um arquivo `.txt` com uma expressão por linha, realiza a análise léxica utilizando um autômato finito determinístico (AFD) implementado por funções, constrói uma representação estruturada da expressão e gera um arquivo Assembly ARMv7 compatível com o simulador CPULATOR no modelo DEC1-SOC(v16.1).

Além da compilação, o projeto possui uma etapa em Python usada para validação dos casos de teste e conferência dos resultados esperados durante o desenvolvimento. Realiza a análise léxica utilizando um autômato finito determinístico (AFD) implementado por funções, constrói uma representação estruturada da expressão, executa o cálculo e gera um arquivo Assembly ARMv7 compatível com o simulador CPULATOR no modelo DEC1-SOC(v16.1).

O projeto foi estruturado para manter clareza e facilitar a explicação na prova de autoria.

As funções principais exigidas no enunciado foram implementadas:

- `parseExpressao`
- `executarExpressao`
- `gerarAssembly`
- `exibirResultados`
- `lerArquivo`

---

## Linguagem aceita

A linguagem utiliza expressões parentetizadas em estilo pós-fixado, por exemplo:

- `(3 4 +)`
- `((2 3 +) (4 1 -) ^)`
- `(10 MEM)`
- `(MEM)`
- `(2 RES)`

---

## Operações suportadas

- `+`
- `-`
- `*`
- `/`
- `//`
- `%`
- `^`

---

## Comandos especiais

- `(N RES)` retorna o resultado de `N` linhas anteriores  
- `(V MEM)` grava `V` em uma memória chamada `MEM`  
- `(MEM)` lê o valor salvo em `MEM`  

Se a memória ainda não existir, o valor retornado é `0.0`.

---

## Como executar

No terminal, dentro da pasta do projeto:

    python3 main.py tests/teste1.txt

Também funciona com:

    python3 main.py tests/teste2.txt
    python3 main.py tests/teste3.txt

---

## Saídas geradas

Após a execução, o programa gera:

- `out/ultimos_tokens.txt`
- `out/ultimo_assembly.s`

Esses arquivos representam a última execução do programa, conforme exigido no enunciado.

---

## Como testar

Teste do analisador léxico:

    python3 tests_lexer.py

Teste do programa completo:

    python3 tests_programa.py

    O arquivo `tests_programa.py` executa validações sobre os três arquivos de teste da pasta `tests/`, comparando os resultados obtidos com os resultados esperados.

---

## Estrutura dos arquivos

rpn_armv7_project/
├── main.py
├── README.md
├── tests_lexer.py
├── tests_programa.py
├── tests/
│   ├── teste1.txt
│   ├── teste2.txt
│   └── teste3.txt
└── out/
    ├── ultimo_assembly.s
    └── ultimos_tokens.txt

---

## Ideia da implementação

### 1. Analisador léxico

O analisador percorre a linha caractere por caractere. Cada tipo de token é reconhecido por uma função de estado:

- estadoNumero
- estadoOperador
- estadoPalavra

A implementação segue o modelo de Autômato Finito Determinístico, conforme exigido no trabalho. Não foi utilizado regex.

---

### 2. Validação semântica em Python

Após a análise léxica, os tokens são organizados em uma estrutura hierárquica baseada nos parênteses. Durante o desenvolvimento, foi implementada uma avaliação recursiva em Python para validar a semântica das expressões e conferir os resultados esperados dos testes. A execução final da linguagem alvo é representada no Assembly gerado.

- Memória implementada com dicionário  
- Histórico de resultados implementado com lista  

---

### 3. Assembly

O Assembly é gerado linha por linha. Para expressões binárias, o código avalia os dois operandos, utiliza registradores de ponto flutuante (d0, d1) e armazena cada resultado em result_0, result_1, etc.

As memórias da linguagem são armazenadas na seção .data como variáveis mem_NOME.

O código gerado é compatível com o simulador CPULATOR ARMv7 DEC1-SOC(v16.1).

---

## Observações

- O código foi desenvolvido priorizando clareza e facilidade de explicação.  
- O programa não possui interface interativa, sendo executado via argumento de linha de comando.  
- Cada arquivo de entrada representa um escopo independente de memória.  
- Os arquivos de saída são atualizados a cada execução.  

