"""
Analisador Lexico baseado em Automatos Finitos Deterministicos (AFD)
---------------------------------------------------------------------
Protótipo simples referente ao artigo "Aplicação baseada em Autômatos
Finitos para reconhecimento de elementos léxicos de uma linguagem de
programação simplificada".

O programa reconhece os seguintes tipos de token, cada um validado por
um AFD próprio (estados e transições):

  - PALAVRA_RESERVADA : if, else, while, for, int, float, return, etc.
  - IDENTIFICADOR     : nomes de variaveis, classes, metodos e funcoes
  - NUMERO_INTEIRO    : sequencias de digitos
  - NUMERO_REAL       : digitos com ponto decimal
  - LITERAL_STRING    : texto entre aspas simples ou duplas
  - OPERADOR          : operadores matematicos e logicos
  - DELIMITADOR       : parenteses, chaves, ponto e virgula, etc.

Cada funcao reconhecedora_* implementa o automato como uma maquina de
estados explicita (ESTADO_INICIAL -> ... -> ESTADO_FINAL), conforme a
metodologia descrita no artigo.
"""

PALAVRAS_RESERVADAS = {
    "if", "else", "while", "for", "return", "int", "float",
    "string", "void", "class", "def", "true", "false", "print"
}

OPERADORES = {
    "+", "-", "*", "/", "=", "==", "!=", "<", ">", "<=", ">=", "&&", "||", "!"
}

DELIMITADORES = {"(", ")", "{", "}", "[", "]", ";", ",", "."}

def afd_identificador_ou_reservada(lexema: str) -> str | None:
    """
    AFD para IDENTIFICADOR / PALAVRA_RESERVADA.

    Estados:
      q0 (inicial) -> precisa de letra ou '_'
      q1 (final)   -> aceita letras, digitos ou '_'

    Transicoes:
      q0 --letra|_--> q1
      q1 --letra|digito|_--> q1
    """
    estado = "q0"
    for ch in lexema:
        if estado == "q0":
            if ch.isalpha() or ch == "_":
                estado = "q1"
            else:
                return None  # rejeitado
        elif estado == "q1":
            if ch.isalnum() or ch == "_":
                estado = "q1"
            else:
                return None  # rejeitado

    if estado == "q1":
        if lexema in PALAVRAS_RESERVADAS:
            return "PALAVRA_RESERVADA"
        return "IDENTIFICADOR"
    return None


def afd_numero(lexema: str) -> str | None:
    """
    AFD para NUMERO_INTEIRO / NUMERO_REAL.

    Estados:
      q0 (inicial)        -> precisa de digito
      q1 (final, inteiro) -> aceita mais digitos ou vai para o ponto
      q2 (apos o ponto)   -> precisa de digito
      q3 (final, real)    -> aceita mais digitos

    Transicoes:
      q0 --digito--> q1
      q1 --digito--> q1
      q1 --'.'-----> q2
      q2 --digito--> q3
      q3 --digito--> q3
    """
    estado = "q0"
    for ch in lexema:
        if estado == "q0":
            estado = "q1" if ch.isdigit() else None
        elif estado == "q1":
            if ch.isdigit():
                estado = "q1"
            elif ch == ".":
                estado = "q2"
            else:
                estado = None
        elif estado == "q2":
            estado = "q3" if ch.isdigit() else None
        elif estado == "q3":
            estado = "q3" if ch.isdigit() else None
        if estado is None:
            return None

    if estado == "q1":
        return "NUMERO_INTEIRO"
    if estado == "q3":
        return "NUMERO_REAL"
    return None


def afd_string(lexema: str) -> str | None:
    """
    AFD para LITERAL_STRING (delimitado por aspas simples ou duplas).

    Estados:
      q0 (inicial)        -> aceita aspa de abertura (' ou ")
      q1 (dentro do texto) -> aceita qualquer caractere que nao seja a aspa
                              de abertura
      q2 (final)           -> aceita a aspa de fechamento igual a abertura
    """
    if len(lexema) < 2:
        return None

    aspa = lexema[0]
    if aspa not in ("'", '"'):
        return None
    if lexema[-1] != aspa:
        return None

    conteudo = lexema[1:-1]
    if aspa in conteudo:
        return None

    return "LITERAL_STRING"


def afd_operador(lexema: str) -> str | None:
    """AFD simples para OPERADOR (compara com a tabela de operadores)."""
    return "OPERADOR" if lexema in OPERADORES else None


def afd_delimitador(lexema: str) -> str | None:
    """AFD simples para DELIMITADOR (compara com a tabela de delimitadores)."""
    return "DELIMITADOR" if lexema in DELIMITADORES else None

def separar_lexemas(codigo: str) -> list[str]:
    """
    Percorre a entrada caractere a caractere agrupando-os em lexemas
    candidatos: identificadores/palavras, numeros, strings, operadores
    de 1 ou 2 caracteres e delimitadores.
    """
    lexemas = []
    i = 0
    n = len(codigo)

    while i < n:
        ch = codigo[i]

        if ch.isspace():
            i += 1
            continue

        if ch.isalpha() or ch == "_":
            j = i
            while j < n and (codigo[j].isalnum() or codigo[j] == "_"):
                j += 1
            lexemas.append(codigo[i:j])
            i = j
            continue

        if ch.isdigit():
            j = i
            ponto_usado = False
            while j < n and (codigo[j].isdigit() or (codigo[j] == "." and not ponto_usado)):
                if codigo[j] == ".":
                    ponto_usado = True
                j += 1
            lexemas.append(codigo[i:j])
            i = j
            continue

        if ch in ("'", '"'):
            aspa = ch
            j = i + 1
            while j < n and codigo[j] != aspa:
                j += 1
            j += 1  # inclui a aspa de fechamento
            lexemas.append(codigo[i:j])
            i = j
            continue

        if i + 1 < n and codigo[i:i + 2] in OPERADORES:
            lexemas.append(codigo[i:i + 2])
            i += 2
            continue

        lexemas.append(ch)
        i += 1

    return lexemas

def analisar(codigo: str):
    """
    Recebe o codigo-fonte (string) e retorna uma lista de tuplas
    (lexema, tipo_de_token). Caso nenhum AFD reconheca o lexema,
    o tipo retornado e 'ERRO'.
    """
    resultado = []
    for lexema in separar_lexemas(codigo):
        tipo = (
            afd_identificador_ou_reservada(lexema)
            or afd_numero(lexema)
            or afd_string(lexema)
            or afd_operador(lexema)
            or afd_delimitador(lexema)
            or "ERRO"
        )
        resultado.append((lexema, tipo))
    return resultado

if __name__ == "__main__":
    # entrada_exemplo = '''
    # class Calculadora {
    #     int resultado = 0;
    #     float taxa = 1.5;

    #     def calcular(int x, int y) {
    #         if (x > 0 && y > 0) {
    #             resultado = x + y;
    #             taxa = resultado * 1.5;
    #             return resultado;
    #         } else {
    #             print("valores invalidos");
    #             return 0;
    #         }
    #     }

    #     while (resultado != 100) {
    #         resultado = resultado + 1;
    #     }
    # }
    # '''
    entrada_exemplo = '''
    int @idade = 10;
    string msg = "ola mundo";
    bool ativo = true;
    '''

    print("=" * 60)
    print("ANALISADOR LEXICO BASEADO EM AUTOMATOS FINITOS (AFD)")
    print("=" * 60)
    print("\nEntrada:")
    print(entrada_exemplo.strip())
    print("\nTokens reconhecidos:")
    print("-" * 60)
    print(f"{'LEXEMA':<20}{'TIPO DE TOKEN'}")
    print("-" * 60)

    for lexema, tipo in analisar(entrada_exemplo):
        marcador = "  <-- nao reconhecido" if tipo == "ERRO" else ""
        print(f"{lexema:<20}{tipo}{marcador}")

    print("-" * 60)
