// Gramática ANTLR 4 para una calculadora con variables
// Demuestra el uso de GIC en análisis sintáctico moderno

grammar Calculator;

// Punto de entrada del programa
program
    : statement+ EOF
    ;

// Tipos de sentencias
statement
    : assignment
    | expression NEWLINE
    | NEWLINE
    ;

// Asignación de variables
assignment
    : IDENTIFIER '=' expression NEWLINE
    ;

// Expresiones con precedencia de operadores
expression
    : expression op=('*' | '/' | '%') expression    # MulDivMod
    | expression op=('+' | '-') expression          # AddSub
    | expression op=('==' | '!=' | '<' | '>' | '<=' | '>=') expression  # Comparison
    | '(' expression ')'                            # Parentheses
    | IDENTIFIER                                    # Variable
    | NUMBER                                        # Number
    | functionCall                                  # FunctionCallExpr
    ;

// Llamadas a funciones
functionCall
    : IDENTIFIER '(' argumentList? ')'
    ;

argumentList
    : expression (',' expression)*
    ;

// Tokens del lexer
IDENTIFIER
    : [a-zA-Z_][a-zA-Z0-9_]*
    ;

NUMBER
    : [0-9]+ ('.' [0-9]+)?
    ;

NEWLINE
    : '\r'? '\n'
    ;

WS
    : [ \t]+ -> skip
    ;

COMMENT
    : '//' ~[\r\n]* -> skip
    ;

BLOCK_COMMENT
    : '/*' .*? '*/' -> skip
    ;
