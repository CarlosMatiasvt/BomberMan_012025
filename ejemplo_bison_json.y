/* Parser JSON usando Bison/YACC
 * Demuestra análisis sintáctico ascendente (LALR)
 * con Gramáticas Independientes del Contexto
 */

%{
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

void yyerror(const char *s);
int yylex(void);

typedef enum {
    JSON_NULL,
    JSON_BOOL,
    JSON_NUMBER,
    JSON_STRING,
    JSON_ARRAY,
    JSON_OBJECT
} JsonType;

typedef struct JsonValue {
    JsonType type;
    union {
        int boolean;
        double number;
        char *string;
        void *container;
    } value;
} JsonValue;

%}

%union {
    int boolean;
    double number;
    char *string;
    void *value;
    void *array;
    void *object;
}

%token <boolean> TRUE FALSE
%token <number> NUMBER
%token <string> STRING
%token NULL_TOKEN
%token LBRACE RBRACE LBRACKET RBRACKET
%token COLON COMMA

%type <value> json value
%type <object> object members pair
%type <array> array elements

%%

/* Símbolo inicial */
json
    : value
        { 
            printf("JSON válido parseado correctamente\n");
            $$ = $1;
        }
    ;

/* Valores JSON */
value
    : object
        { $$ = $1; }
    | array
        { $$ = $1; }
    | STRING
        { 
            printf("String: %s\n", $1);
            $$ = $1;
        }
    | NUMBER
        { 
            printf("Number: %f\n", $1);
            // Crear estructura JsonValue
        }
    | TRUE
        { 
            printf("Boolean: true\n");
        }
    | FALSE
        { 
            printf("Boolean: false\n");
        }
    | NULL_TOKEN
        { 
            printf("Null\n");
        }
    ;

/* Objetos JSON */
object
    : LBRACE RBRACE
        { 
            printf("Objeto vacío\n");
            $$ = NULL;
        }
    | LBRACE members RBRACE
        { 
            printf("Objeto con miembros\n");
            $$ = $2;
        }
    ;

members
    : pair
        { $$ = $1; }
    | members COMMA pair
        { 
            // Agregar par al objeto
            $$ = $1;
        }
    ;

pair
    : STRING COLON value
        { 
            printf("Par: %s : valor\n", $1);
            // Crear par clave-valor
        }
    ;

/* Arrays JSON */
array
    : LBRACKET RBRACKET
        { 
            printf("Array vacío\n");
            $$ = NULL;
        }
    | LBRACKET elements RBRACKET
        { 
            printf("Array con elementos\n");
            $$ = $2;
        }
    ;

elements
    : value
        { 
            // Crear array con un elemento
            $$ = $1;
        }
    | elements COMMA value
        { 
            // Agregar elemento al array
            $$ = $1;
        }
    ;

%%

void yyerror(const char *s) {
    fprintf(stderr, "Error de parsing: %s\n", s);
}

int main(void) {
    printf("Parser JSON - Ingrese JSON válido:\n");
    return yyparse();
}
