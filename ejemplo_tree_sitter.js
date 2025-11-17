/**
 * Ejemplo de Gramática Tree-sitter
 * Demuestra parsing incremental y tolerante a errores
 * 
 * Tree-sitter es usado por GitHub, Neovim, Atom para syntax highlighting
 * y análisis de código en tiempo real
 */

module.exports = grammar({
  name: 'simple_lang',

  // Reglas extras (whitespace, comentarios)
  extras: $ => [
    /\s/,
    $.comment
  ],

  // Palabras reservadas
  word: $ => $.identifier,

  rules: {
    // Punto de entrada
    source_file: $ => repeat($.statement),

    // Tipos de sentencias
    statement: $ => choice(
      $.variable_declaration,
      $.assignment,
      $.if_statement,
      $.while_statement,
      $.function_declaration,
      $.return_statement,
      $.expression_statement
    ),

    // Declaración de variables: let x = 5;
    variable_declaration: $ => seq(
      'let',
      field('name', $.identifier),
      '=',
      field('value', $.expression),
      ';'
    ),

    // Asignación: x = 10;
    assignment: $ => seq(
      field('left', $.identifier),
      '=',
      field('right', $.expression),
      ';'
    ),

    // Sentencia if
    if_statement: $ => seq(
      'if',
      '(',
      field('condition', $.expression),
      ')',
      field('consequence', $.block),
      optional(seq(
        'else',
        field('alternative', choice($.block, $.if_statement))
      ))
    ),

    // Bucle while
    while_statement: $ => seq(
      'while',
      '(',
      field('condition', $.expression),
      ')',
      field('body', $.block)
    ),

    // Declaración de función
    function_declaration: $ => seq(
      'function',
      field('name', $.identifier),
      '(',
      field('parameters', optional($.parameter_list)),
      ')',
      field('body', $.block)
    ),

    parameter_list: $ => seq(
      $.identifier,
      repeat(seq(',', $.identifier))
    ),

    // Return
    return_statement: $ => seq(
      'return',
      optional($.expression),
      ';'
    ),

    // Expresión como sentencia
    expression_statement: $ => seq(
      $.expression,
      ';'
    ),

    // Bloque de código
    block: $ => seq(
      '{',
      repeat($.statement),
      '}'
    ),

    // Expresiones con precedencia
    expression: $ => choice(
      $.binary_expression,
      $.unary_expression,
      $.call_expression,
      $.member_expression,
      $.parenthesized_expression,
      $.identifier,
      $.number,
      $.string,
      $.boolean,
      $.null
    ),

    // Expresiones binarias con precedencia
    binary_expression: $ => choice(
      // Lógicos (menor precedencia)
      prec.left(1, seq(
        field('left', $.expression),
        field('operator', choice('||', '&&')),
        field('right', $.expression)
      )),
      
      // Comparación
      prec.left(2, seq(
        field('left', $.expression),
        field('operator', choice('==', '!=', '<', '>', '<=', '>=')),
        field('right', $.expression)
      )),
      
      // Suma y resta
      prec.left(3, seq(
        field('left', $.expression),
        field('operator', choice('+', '-')),
        field('right', $.expression)
      )),
      
      // Multiplicación y división (mayor precedencia)
      prec.left(4, seq(
        field('left', $.expression),
        field('operator', choice('*', '/', '%')),
        field('right', $.expression)
      ))
    ),

    // Expresiones unarias
    unary_expression: $ => prec.right(5, seq(
      field('operator', choice('!', '-', '+')),
      field('argument', $.expression)
    )),

    // Llamada a función
    call_expression: $ => prec(6, seq(
      field('function', $.expression),
      '(',
      field('arguments', optional($.argument_list)),
      ')'
    )),

    argument_list: $ => seq(
      $.expression,
      repeat(seq(',', $.expression))
    ),

    // Acceso a miembro: obj.prop
    member_expression: $ => prec(7, seq(
      field('object', $.expression),
      '.',
      field('property', $.identifier)
    )),

    // Expresión entre paréntesis
    parenthesized_expression: $ => seq(
      '(',
      $.expression,
      ')'
    ),

    // Literales
    identifier: $ => /[a-zA-Z_][a-zA-Z0-9_]*/,

    number: $ => /\d+(\.\d+)?/,

    string: $ => choice(
      seq('"', repeat(choice(/[^"\\]/, /\\./)), '"'),
      seq("'", repeat(choice(/[^'\\]/, /\\./)), "'")
    ),

    boolean: $ => choice('true', 'false'),

    null: $ => 'null',

    // Comentarios
    comment: $ => choice(
      seq('//', /.*/),
      seq('/*', /[^*]*\*+([^/*][^*]*\*+)*/, '/')
    )
  }
});

/**
 * CARACTERÍSTICAS DESTACADAS DE TREE-SITTER:
 * 
 * 1. PARSING INCREMENTAL:
 *    - Solo re-parsea las secciones modificadas del código
 *    - Mantiene el árbol sintáctico anterior y lo actualiza
 *    - Ideal para editores de código en tiempo real
 * 
 * 2. TOLERANCIA A ERRORES:
 *    - Continúa parseando incluso con errores sintácticos
 *    - Inserta nodos ERROR en el AST
 *    - Permite syntax highlighting de código incompleto
 * 
 * 3. CAMPOS NOMBRADOS:
 *    - field('name', ...) permite acceso directo a nodos importantes
 *    - Facilita la navegación del AST
 * 
 * 4. PRECEDENCIA:
 *    - prec.left(n, ...) define precedencia izquierda
 *    - prec.right(n, ...) define precedencia derecha
 *    - Números mayores = mayor precedencia
 * 
 * 5. QUERIES:
 *    Tree-sitter permite queries para buscar patrones:
 * 
 *    (function_declaration
 *      name: (identifier) @function.name
 *      parameters: (parameter_list) @function.params)
 * 
 * 6. SYNTAX HIGHLIGHTING:
 *    Se define en archivo separado (highlights.scm):
 * 
 *    (identifier) @variable
 *    (number) @number
 *    (string) @string
 *    "function" @keyword
 *    "if" @keyword
 *    "return" @keyword
 * 
 * EJEMPLO DE USO EN JAVASCRIPT:
 * 
 * const Parser = require('tree-sitter');
 * const SimpleLang = require('tree-sitter-simple-lang');
 * 
 * const parser = new Parser();
 * parser.setLanguage(SimpleLang);
 * 
 * const sourceCode = `
 *   function factorial(n) {
 *     if (n <= 1) {
 *       return 1;
 *     }
 *     return n * factorial(n - 1);
 *   }
 * `;
 * 
 * const tree = parser.parse(sourceCode);
 * console.log(tree.rootNode.toString());
 * 
 * // Parsing incremental
 * const newCode = sourceCode.replace('n <= 1', 'n < 2');
 * const newTree = parser.parse(newCode, tree);
 * // Solo re-parsea la condición modificada
 * 
 * COMPARACIÓN CON OTRAS HERRAMIENTAS:
 * 
 * ┌─────────────┬──────────┬───────────┬──────────────┬─────────────┐
 * │ Herramienta │ Tipo     │ Gramática │ Incremental  │ Tolerancia  │
 * ├─────────────┼──────────┼───────────┼──────────────┼─────────────┤
 * │ Tree-sitter │ GLR      │ CFG       │ ✓ Sí         │ ✓ Alta      │
 * │ ANTLR 4     │ LL(*)    │ CFG       │ ✗ No         │ ○ Media     │
 * │ Bison       │ LALR(1)  │ CFG       │ ✗ No         │ ✗ Baja      │
 * │ PEG.js      │ PEG      │ PEG       │ ✗ No         │ ○ Media     │
 * └─────────────┴──────────┴───────────┴──────────────┴─────────────┘
 * 
 * CASOS DE USO IDEALES:
 * - Editores de código (Neovim, Atom, Zed)
 * - Syntax highlighting en tiempo real
 * - Code folding y navegación
 * - Análisis estático mientras se escribe
 * - Refactoring tools
 * - Formatters (Prettier-like)
 */
