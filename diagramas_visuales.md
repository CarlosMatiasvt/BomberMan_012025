# Diagramas Visuales: GIC en Compiladores

## 1. Pipeline de Compilación

```
┌─────────────────────────────────────────────────────────────────────┐
│                        PROCESO DE COMPILACIÓN                        │
└─────────────────────────────────────────────────────────────────────┘

    Código Fuente
    "x = 5 + 3 * 2"
         │
         ▼
┌────────────────────┐
│  ANÁLISIS LÉXICO   │  ← Expresiones Regulares
│     (Lexer)        │
└────────────────────┘
         │
         ▼
    Lista de Tokens
    [ID(x), ASSIGN, NUM(5), PLUS, NUM(3), MULT, NUM(2)]
         │
         ▼
┌────────────────────┐
│ ANÁLISIS SINTÁCTICO│  ← ★ GRAMÁTICAS INDEPENDIENTES DEL CONTEXTO ★
│     (Parser)       │
└────────────────────┘
         │
         ▼
    Árbol Sintáctico (AST)
         =
        / \
       x   +
          / \
         5   *
            / \
           3   2
         │
         ▼
┌────────────────────┐
│ ANÁLISIS SEMÁNTICO │  ← Tabla de Símbolos, Tipos
└────────────────────┘
         │
         ▼
    AST Anotado
         │
         ▼
┌────────────────────┐
│ CÓDIGO INTERMEDIO  │  ← IR (Intermediate Representation)
└────────────────────┘
         │
         ▼
┌────────────────────┐
│   OPTIMIZACIÓN     │
└────────────────────┘
         │
         ▼
┌────────────────────┐
│ GENERACIÓN CÓDIGO  │
└────────────────────┘
         │
         ▼
    Código Máquina
```

## 2. Comparación: Top-Down vs Bottom-Up

### Análisis Descendente (Top-Down)

```
Gramática: E → T + E | T
           T → num

Entrada: "3 + 5"

Construcción del árbol (desde raíz):

Paso 1:        E              Aplicar E → T + E
               
Paso 2:        E              Aplicar T → num
              / \
             T   +  E
             
Paso 3:        E              Match "3"
              / \
             T   +  E
             |
            num(3)
            
Paso 4:        E              Match "+"
              / \
             T   +  E
             |
            num(3)
            
Paso 5:        E              Aplicar E → T
              / \
             T   +  E
             |      |
            num(3)  T
            
Paso 6:        E              Match "5"
              / \
             T   +  E
             |      |
            num(3)  T
                    |
                   num(5)

✓ Árbol completo construido desde la raíz
```

### Análisis Ascendente (Bottom-Up)

```
Gramática: E → E + T | T
           T → num

Entrada: "3 + 5"

Construcción del árbol (desde hojas):

Paso 1:  3  +  5           Shift "3"
         ↑

Paso 2:  T  +  5           Reduce: num → T
         ↑

Paso 3:  E  +  5           Reduce: T → E
         ↑

Paso 4:  E  +  5           Shift "+"
            ↑

Paso 5:  E  +  5           Shift "5"
               ↑

Paso 6:  E  +  T           Reduce: num → T
               ↑

Paso 7:     E              Reduce: E + T → E
           / \
          E   +  T
          |      |
          T     num(5)
          |
         num(3)

✓ Árbol completo construido desde las hojas
```

## 3. Jerarquía de Gramáticas (Chomsky)

```
┌─────────────────────────────────────────────────────────────┐
│                    JERARQUÍA DE CHOMSKY                      │
└─────────────────────────────────────────────────────────────┘

    Tipo 0: Gramáticas sin Restricciones
    ┌───────────────────────────────────────────┐
    │  Reconocidas por: Máquina de Turing       │
    │  Ejemplo: Cualquier lenguaje computable   │
    └───────────────────────────────────────────┘
                    ▲
                    │ Más restrictivo
                    │
    Tipo 1: Gramáticas Sensibles al Contexto
    ┌───────────────────────────────────────────┐
    │  Reconocidas por: Autómata Lineal Acotado │
    │  Ejemplo: a^n b^n c^n                     │
    └───────────────────────────────────────────┘
                    ▲
                    │
    Tipo 2: Gramáticas Independientes del Contexto ★
    ┌───────────────────────────────────────────┐
    │  Reconocidas por: Autómata de Pila        │
    │  Ejemplo: Lenguajes de programación       │
    │  Forma: A → α (A no terminal, α cadena)   │
    └───────────────────────────────────────────┘
                    ▲
                    │
    Tipo 3: Gramáticas Regulares
    ┌───────────────────────────────────────────┐
    │  Reconocidas por: Autómata Finito         │
    │  Ejemplo: Tokens, identificadores         │
    │  Forma: A → aB | a                        │
    └───────────────────────────────────────────┘

★ Las GIC son el nivel óptimo para lenguajes de programación:
  - Suficientemente expresivas para sintaxis compleja
  - Suficientemente restrictivas para parsing eficiente
```

## 4. Ejemplo de Derivación

```
Gramática para expresiones aritméticas:
    E → E + T | T
    T → T * F | F
    F → ( E ) | num

Derivación de "3 + 5 * 2":

Derivación Leftmost (más a la izquierda primero):
─────────────────────────────────────────────────
E
⇒ E + T                    [E → E + T]
⇒ T + T                    [E → T]
⇒ F + T                    [T → F]
⇒ num + T                  [F → num]
⇒ num + T * F              [T → T * F]
⇒ num + F * F              [T → F]
⇒ num + num * F            [F → num]
⇒ num + num * num          [F → num]
⇒ 3 + 5 * 2

Árbol de Derivación:
        E
       / \
      E   +   T
      |      / \
      T     T   *   F
      |     |       |
      F     F      num(2)
      |     |
    num(3) num(5)

Evaluación (respeta precedencia):
3 + (5 * 2) = 3 + 10 = 13 ✓
```

## 5. Eliminación de Recursión Izquierda

```
PROBLEMA: Recursión Izquierda
──────────────────────────────
Gramática original:
    E → E + T | T

Esta gramática causa bucle infinito en parsers descendentes:
    E → E + T → E + T + T → E + T + T + T → ...
    ↑_____↑

SOLUCIÓN: Transformación
────────────────────────
Gramática transformada:
    E  → T E'
    E' → + T E' | ε

Ahora el parser puede decidir sin mirar hacia adelante infinitamente:
    E → T E' → num E' → num + T E' → num + num E' → num + num ε

Ejemplo: "3 + 5 + 7"
    E
    ├── T (3)
    └── E'
        ├── + T (5)
        └── E'
            ├── + T (7)
            └── E' (ε)
```

## 6. Tabla de Parsing LL(1)

```
Gramática:
    E  → T E'
    E' → + T E' | ε
    T  → num

Tabla de Parsing LL(1):
┌────────┬─────────┬─────────┬─────────┬─────────┐
│        │   num   │    +    │    $    │    (    │
├────────┼─────────┼─────────┼─────────┼─────────┤
│   E    │ T E'    │         │         │ T E'    │
├────────┼─────────┼─────────┼─────────┼─────────┤
│   E'   │         │ + T E'  │   ε     │         │
├────────┼─────────┼─────────┼─────────┼─────────┤
│   T    │  num    │         │         │  num    │
└────────┴─────────┴─────────┴─────────┴─────────┘

Parsing de "3 + 5":
┌──────┬──────────────┬──────────────┬────────────────┐
│ Paso │    Stack     │    Input     │    Acción      │
├──────┼──────────────┼──────────────┼────────────────┤
│  1   │ $ E          │ 3 + 5 $      │ E → T E'       │
│  2   │ $ E' T       │ 3 + 5 $      │ T → num        │
│  3   │ $ E' num     │ 3 + 5 $      │ match num      │
│  4   │ $ E'         │ + 5 $        │ E' → + T E'    │
│  5   │ $ E' T +     │ + 5 $        │ match +        │
│  6   │ $ E' T       │ 5 $          │ T → num        │
│  7   │ $ E' num     │ 5 $          │ match num      │
│  8   │ $ E'         │ $            │ E' → ε         │
│  9   │ $            │ $            │ ✓ ACCEPT       │
└──────┴──────────────┴──────────────┴────────────────┘
```

## 7. Tabla de Parsing LR(0)

```
Gramática aumentada:
    S' → E
    E  → E + T | T
    T  → num

Estados LR(0):
┌─────────────────────────────────────────────────────┐
│ Estado 0:                                           │
│   S' → • E                                          │
│   E  → • E + T                                      │
│   E  → • T                                          │
│   T  → • num                                        │
└─────────────────────────────────────────────────────┘
         │ num        │ E          │ T
         ▼            ▼            ▼
┌──────────────┐ ┌──────────┐ ┌──────────┐
│ Estado 1:    │ │ Estado 2:│ │ Estado 3:│
│ T → num •    │ │ S' → E • │ │ E → T •  │
│              │ │ E → E • +│ │          │
└──────────────┘ └──────────┘ └──────────┘
                      │ +
                      ▼
                 ┌──────────┐
                 │ Estado 4:│
                 │ E → E + •│
                 └──────────┘

Tabla de Acción/Goto:
┌────────┬──────────┬──────────┬──────────┬──────────┬──────────┐
│ Estado │   num    │    +     │    $     │    E     │    T     │
├────────┼──────────┼──────────┼──────────┼──────────┼──────────┤
│   0    │  s1      │          │          │   g2     │   g3     │
│   1    │          │  r3      │   r3     │          │          │
│   2    │          │  s4      │  accept  │          │          │
│   3    │          │  r2      │   r2     │          │          │
│   4    │  s1      │          │          │          │   g5     │
│   5    │          │  r1      │   r1     │          │          │
└────────┴──────────┴──────────┴──────────┴──────────┴──────────┘

s = shift, r = reduce, g = goto
```

## 8. Comparación de Herramientas

```
┌─────────────────────────────────────────────────────────────────┐
│              COMPARACIÓN DE HERRAMIENTAS DE PARSING             │
└─────────────────────────────────────────────────────────────────┘

ANTLR 4
┌──────────────────────────────────────────────────────────────┐
│ Tipo: LL(*) Adaptativo                                       │
│ ┌────────────┐                                               │
│ │ Gramática  │ → [ANTLR] → Parser.java/py/js/...            │
│ │   .g4      │                                               │
│ └────────────┘                                               │
│ Ventajas: ✓ Multi-lenguaje ✓ Fácil ✓ Tooling excelente     │
│ Desventajas: ✗ Parser grande ✗ No incremental               │
└──────────────────────────────────────────────────────────────┘

Bison/YACC
┌──────────────────────────────────────────────────────────────┐
│ Tipo: LALR(1)                                                │
│ ┌────────────┐                                               │
│ │ Gramática  │ → [Bison] → parser.c                         │
│ │    .y      │                                               │
│ └────────────┘                                               │
│ Ventajas: ✓ Rápido ✓ Compacto ✓ Maduro                     │
│ Desventajas: ✗ Solo C/C++ ✗ Conflictos complejos           │
└──────────────────────────────────────────────────────────────┘

Tree-sitter
┌──────────────────────────────────────────────────────────────┐
│ Tipo: GLR                                                    │
│ ┌────────────┐                                               │
│ │ Gramática  │ → [Tree-sitter] → parser.c + bindings       │
│ │  grammar.js│                                               │
│ └────────────┘                                               │
│ Ventajas: ✓ Incremental ✓ Tolerante ✓ Queries             │
│ Desventajas: ✗ Nuevo ✗ Menos ejemplos                      │
└──────────────────────────────────────────────────────────────┘

PEG.js
┌──────────────────────────────────────────────────────────────┐
│ Tipo: PEG                                                    │
│ ┌────────────┐                                               │
│ │ Gramática  │ → [PEG.js] → parser.js                       │
│ │   .pegjs   │                                               │
│ └────────────┘                                               │
│ Ventajas: ✓ Simple ✓ No ambiguo ✓ Rápido prototipo         │
│ Desventajas: ✗ Backtracking ✗ Solo JavaScript              │
└──────────────────────────────────────────────────────────────┘
```

## 9. Parsing Incremental (Tree-sitter)

```
┌─────────────────────────────────────────────────────────────────┐
│                      PARSING INCREMENTAL                         │
└─────────────────────────────────────────────────────────────────┘

Código Original:
─────────────────
function factorial(n) {
  if (n <= 1) {
    return 1;
  }
  return n * factorial(n - 1);
}

Árbol Sintáctico:
    function_declaration
    ├── name: "factorial"
    ├── params: (n)
    └── body:
        ├── if_statement
        │   ├── condition: n <= 1
        │   └── consequence: return 1
        └── return_statement: n * factorial(n - 1)

Usuario Edita: "n <= 1" → "n < 2"
────────────────────────────────────

PARSING TRADICIONAL:
    ✗ Re-parsea TODO el archivo
    ✗ Tiempo: O(n) donde n = tamaño archivo
    ✗ Lento para archivos grandes

PARSING INCREMENTAL (Tree-sitter):
    ✓ Detecta región modificada
    ✓ Invalida solo nodos afectados
    ✓ Re-parsea solo "n < 2"
    ✓ Reutiliza resto del árbol
    ✓ Tiempo: O(log n + m) donde m = tamaño edición

Árbol Actualizado:
    function_declaration
    ├── name: "factorial"  ← REUTILIZADO
    ├── params: (n)        ← REUTILIZADO
    └── body:
        ├── if_statement
        │   ├── condition: n < 2  ← RE-PARSEADO
        │   └── consequence: return 1  ← REUTILIZADO
        └── return_statement: ...  ← REUTILIZADO

Resultado: 100x más rápido en archivos grandes
```

## 10. Precedencia de Operadores

```
┌─────────────────────────────────────────────────────────────────┐
│                   PRECEDENCIA DE OPERADORES                      │
└─────────────────────────────────────────────────────────────────┘

Expresión: 2 + 3 * 4

INCORRECTO (sin precedencia):
        +
       / \
      2   *
         / \
        3   4
Resultado: (2 + 3) * 4 = 20 ✗

CORRECTO (con precedencia):
        +
       / \
      2   *
         / \
        3   4
Resultado: 2 + (3 * 4) = 14 ✓

Gramática con Precedencia:
──────────────────────────
E → E + T | E - T | T      (menor precedencia)
T → T * F | T / F | F      (mayor precedencia)
F → ( E ) | num            (máxima precedencia)

Niveles de Precedencia (de menor a mayor):
┌────────────────────────────────────────────┐
│ 1. Asignación        =                     │
│ 2. Lógico OR         ||                    │
│ 3. Lógico AND        &&                    │
│ 4. Igualdad          == !=                 │
│ 5. Relacional        < > <= >=             │
│ 6. Suma/Resta        + -                   │
│ 7. Mult/Div          * / %                 │
│ 8. Unario            ! - +                 │
│ 9. Llamada/Acceso    () [] .               │
│ 10. Primarios        num id ( )            │
└────────────────────────────────────────────┘

En ANTLR 4:
───────────
expr
    : expr op=('*'|'/') expr    # MulDiv
    | expr op=('+'|'-') expr    # AddSub
    | '(' expr ')'              # Parens
    | NUMBER                    # Number
    ;

En Bison:
─────────
%left '+' '-'
%left '*' '/'

expr: expr '+' expr
    | expr '*' expr
    | NUMBER
    ;
```

## 11. Flujo de Trabajo Moderno

```
┌─────────────────────────────────────────────────────────────────┐
│              FLUJO DE TRABAJO CON HERRAMIENTAS MODERNAS          │
└─────────────────────────────────────────────────────────────────┘

1. DISEÑO DE GRAMÁTICA
   ┌──────────────────┐
   │ Definir sintaxis │
   │ del lenguaje     │
   └──────────────────┘
           │
           ▼
   ┌──────────────────┐
   │ Escribir         │
   │ gramática .g4    │
   └──────────────────┘
           │
           ▼
2. GENERACIÓN AUTOMÁTICA
   ┌──────────────────┐
   │ $ antlr4 Lang.g4 │
   └──────────────────┘
           │
           ▼
   ┌──────────────────┐
   │ Parser generado  │
   │ Lexer generado   │
   │ Visitor/Listener │
   └──────────────────┘
           │
           ▼
3. IMPLEMENTACIÓN
   ┌──────────────────┐
   │ Implementar      │
   │ Visitor/Listener │
   └──────────────────┘
           │
           ▼
   ┌──────────────────┐
   │ Acciones         │
   │ semánticas       │
   └──────────────────┘
           │
           ▼
4. TESTING
   ┌──────────────────┐
   │ Casos de prueba  │
   │ Visualización    │
   └──────────────────┘
           │
           ▼
5. INTEGRACIÓN
   ┌──────────────────┐
   │ IDE plugins      │
   │ Syntax highlight │
   │ Error reporting  │
   └──────────────────┘
```

## 12. Evolución Histórica

```
┌─────────────────────────────────────────────────────────────────┐
│              EVOLUCIÓN DE HERRAMIENTAS DE PARSING                │
└─────────────────────────────────────────────────────────────────┘

1960s: Teoría Fundamental
    ├── Chomsky: Jerarquía de gramáticas
    └── Knuth: LR parsing

1970s: Primeras Herramientas
    ├── 1975: YACC (Yet Another Compiler Compiler)
    └── 1977: Lex (Lexical analyzer generator)

1980s: Optimizaciones
    ├── LALR(1) parsing
    └── Algoritmos eficientes

1990s: Herramientas Modernas
    ├── 1992: ANTLR 1.0
    └── 1995: Bison (GNU YACC)

2000s: Nuevos Paradigmas
    ├── 2004: PEG (Parsing Expression Grammars)
    └── 2008: Packrat parsing

2010s: Parsing Incremental
    ├── 2013: ANTLR 4 (LL(*) adaptativo)
    ├── 2018: Tree-sitter (parsing incremental)
    └── 2019: Rust-analyzer

2020s: ML + Parsing
    ├── 2021: GitHub Copilot
    ├── 2022: ChatGPT code understanding
    └── 2024: Parsing paralelo estándar

Futuro (2025+):
    ├── Parsing cuántico
    ├── ML-driven error recovery
    └── Verificación formal universal
```

---

## Referencias Visuales

Estos diagramas complementan la documentación principal y ayudan a:
- ✓ Visualizar conceptos abstractos
- ✓ Comparar diferentes enfoques
- ✓ Entender flujos de trabajo
- ✓ Tomar decisiones informadas

Para más detalles, consultar:
- `GIC_Compiladores_Analisis.md` - Teoría completa
- `comparacion_herramientas.md` - Análisis detallado
- `ejemplo_parser_recursivo.py` - Implementación práctica
