#!/usr/bin/env python3
"""
Parser Recursivo Descendente Manual
Demuestra implementación directa de una GIC sin generadores automáticos

Gramática implementada:
    E  → T E'
    E' → + T E' | - T E' | ε
    T  → F T'
    T' → * F T' | / F T' | ε
    F  → ( E ) | number | identifier

Esta es una gramática LL(1) que elimina la recursión izquierda
"""

import re
from typing import List, Optional, Union
from dataclasses import dataclass
from enum import Enum

# ============================================================================
# ANÁLISIS LÉXICO (Tokenización)
# ============================================================================

class TokenType(Enum):
    NUMBER = "NUMBER"
    IDENTIFIER = "IDENTIFIER"
    PLUS = "PLUS"
    MINUS = "MINUS"
    MULTIPLY = "MULTIPLY"
    DIVIDE = "DIVIDE"
    LPAREN = "LPAREN"
    RPAREN = "RPAREN"
    EOF = "EOF"

@dataclass
class Token:
    type: TokenType
    value: Union[str, float]
    position: int

class Lexer:
    """Analizador léxico - convierte texto en tokens"""
    
    def __init__(self, text: str):
        self.text = text
        self.pos = 0
        self.current_char = self.text[0] if text else None
    
    def advance(self):
        """Avanza al siguiente carácter"""
        self.pos += 1
        if self.pos >= len(self.text):
            self.current_char = None
        else:
            self.current_char = self.text[self.pos]
    
    def skip_whitespace(self):
        """Ignora espacios en blanco"""
        while self.current_char and self.current_char.isspace():
            self.advance()
    
    def read_number(self) -> float:
        """Lee un número (entero o decimal)"""
        num_str = ""
        while self.current_char and (self.current_char.isdigit() or self.current_char == '.'):
            num_str += self.current_char
            self.advance()
        return float(num_str)
    
    def read_identifier(self) -> str:
        """Lee un identificador"""
        id_str = ""
        while self.current_char and (self.current_char.isalnum() or self.current_char == '_'):
            id_str += self.current_char
            self.advance()
        return id_str
    
    def tokenize(self) -> List[Token]:
        """Convierte el texto en lista de tokens"""
        tokens = []
        
        while self.current_char:
            self.skip_whitespace()
            
            if not self.current_char:
                break
            
            # Números
            if self.current_char.isdigit():
                tokens.append(Token(TokenType.NUMBER, self.read_number(), self.pos))
            
            # Identificadores
            elif self.current_char.isalpha() or self.current_char == '_':
                tokens.append(Token(TokenType.IDENTIFIER, self.read_identifier(), self.pos))
            
            # Operadores y paréntesis
            elif self.current_char == '+':
                tokens.append(Token(TokenType.PLUS, '+', self.pos))
                self.advance()
            elif self.current_char == '-':
                tokens.append(Token(TokenType.MINUS, '-', self.pos))
                self.advance()
            elif self.current_char == '*':
                tokens.append(Token(TokenType.MULTIPLY, '*', self.pos))
                self.advance()
            elif self.current_char == '/':
                tokens.append(Token(TokenType.DIVIDE, '/', self.pos))
                self.advance()
            elif self.current_char == '(':
                tokens.append(Token(TokenType.LPAREN, '(', self.pos))
                self.advance()
            elif self.current_char == ')':
                tokens.append(Token(TokenType.RPAREN, ')', self.pos))
                self.advance()
            else:
                raise SyntaxError(f"Carácter inválido: '{self.current_char}' en posición {self.pos}")
        
        tokens.append(Token(TokenType.EOF, None, self.pos))
        return tokens

# ============================================================================
# ÁRBOL SINTÁCTICO ABSTRACTO (AST)
# ============================================================================

@dataclass
class ASTNode:
    """Nodo base del AST"""
    pass

@dataclass
class NumberNode(ASTNode):
    """Nodo para números literales"""
    value: float

@dataclass
class IdentifierNode(ASTNode):
    """Nodo para identificadores/variables"""
    name: str

@dataclass
class BinaryOpNode(ASTNode):
    """Nodo para operaciones binarias"""
    operator: str
    left: ASTNode
    right: ASTNode

# ============================================================================
# ANÁLISIS SINTÁCTICO (Parser Recursivo Descendente)
# ============================================================================

class Parser:
    """
    Parser recursivo descendente que implementa la gramática:
    
    E  → T E'
    E' → + T E' | - T E' | ε
    T  → F T'
    T' → * F T' | / F T' | ε
    F  → ( E ) | number | identifier
    """
    
    def __init__(self, tokens: List[Token]):
        self.tokens = tokens
        self.pos = 0
        self.current_token = self.tokens[0]
    
    def advance(self):
        """Avanza al siguiente token"""
        self.pos += 1
        if self.pos < len(self.tokens):
            self.current_token = self.tokens[self.pos]
    
    def expect(self, token_type: TokenType):
        """Verifica que el token actual sea del tipo esperado"""
        if self.current_token.type != token_type:
            raise SyntaxError(
                f"Se esperaba {token_type.value}, "
                f"pero se encontró {self.current_token.type.value} "
                f"en posición {self.current_token.position}"
            )
        value = self.current_token.value
        self.advance()
        return value
    
    # Implementación de las producciones de la gramática
    
    def parse_expression(self) -> ASTNode:
        """E → T E'"""
        left = self.parse_term()
        return self.parse_expression_prime(left)
    
    def parse_expression_prime(self, left: ASTNode) -> ASTNode:
        """E' → + T E' | - T E' | ε"""
        if self.current_token.type == TokenType.PLUS:
            self.advance()
            right = self.parse_term()
            node = BinaryOpNode('+', left, right)
            return self.parse_expression_prime(node)
        
        elif self.current_token.type == TokenType.MINUS:
            self.advance()
            right = self.parse_term()
            node = BinaryOpNode('-', left, right)
            return self.parse_expression_prime(node)
        
        # ε (epsilon) - no hacer nada, retornar left
        return left
    
    def parse_term(self) -> ASTNode:
        """T → F T'"""
        left = self.parse_factor()
        return self.parse_term_prime(left)
    
    def parse_term_prime(self, left: ASTNode) -> ASTNode:
        """T' → * F T' | / F T' | ε"""
        if self.current_token.type == TokenType.MULTIPLY:
            self.advance()
            right = self.parse_factor()
            node = BinaryOpNode('*', left, right)
            return self.parse_term_prime(node)
        
        elif self.current_token.type == TokenType.DIVIDE:
            self.advance()
            right = self.parse_factor()
            node = BinaryOpNode('/', left, right)
            return self.parse_term_prime(node)
        
        # ε (epsilon)
        return left
    
    def parse_factor(self) -> ASTNode:
        """F → ( E ) | number | identifier"""
        
        # ( E )
        if self.current_token.type == TokenType.LPAREN:
            self.advance()
            node = self.parse_expression()
            self.expect(TokenType.RPAREN)
            return node
        
        # number
        elif self.current_token.type == TokenType.NUMBER:
            value = self.current_token.value
            self.advance()
            return NumberNode(value)
        
        # identifier
        elif self.current_token.type == TokenType.IDENTIFIER:
            name = self.current_token.value
            self.advance()
            return IdentifierNode(name)
        
        else:
            raise SyntaxError(
                f"Se esperaba número, identificador o '(', "
                f"pero se encontró {self.current_token.type.value}"
            )
    
    def parse(self) -> ASTNode:
        """Punto de entrada del parser"""
        ast = self.parse_expression()
        self.expect(TokenType.EOF)
        return ast

# ============================================================================
# EVALUADOR (Interprete del AST)
# ============================================================================

class Evaluator:
    """Evalúa el AST y calcula el resultado"""
    
    def __init__(self, variables: dict = None):
        self.variables = variables or {}
    
    def evaluate(self, node: ASTNode) -> float:
        """Evalúa un nodo del AST"""
        
        if isinstance(node, NumberNode):
            return node.value
        
        elif isinstance(node, IdentifierNode):
            if node.name not in self.variables:
                raise NameError(f"Variable no definida: {node.name}")
            return self.variables[node.name]
        
        elif isinstance(node, BinaryOpNode):
            left_val = self.evaluate(node.left)
            right_val = self.evaluate(node.right)
            
            if node.operator == '+':
                return left_val + right_val
            elif node.operator == '-':
                return left_val - right_val
            elif node.operator == '*':
                return left_val * right_val
            elif node.operator == '/':
                if right_val == 0:
                    raise ZeroDivisionError("División por cero")
                return left_val / right_val
        
        raise ValueError(f"Nodo desconocido: {type(node)}")

# ============================================================================
# UTILIDADES DE VISUALIZACIÓN
# ============================================================================

def print_ast(node: ASTNode, indent: int = 0):
    """Imprime el AST de forma visual"""
    prefix = "  " * indent
    
    if isinstance(node, NumberNode):
        print(f"{prefix}Number({node.value})")
    
    elif isinstance(node, IdentifierNode):
        print(f"{prefix}Identifier({node.name})")
    
    elif isinstance(node, BinaryOpNode):
        print(f"{prefix}BinaryOp({node.operator})")
        print_ast(node.left, indent + 1)
        print_ast(node.right, indent + 1)

# ============================================================================
# FUNCIÓN PRINCIPAL Y EJEMPLOS
# ============================================================================

def parse_and_evaluate(expression: str, variables: dict = None):
    """Función auxiliar para parsear y evaluar una expresión"""
    print(f"\n{'='*60}")
    print(f"Expresión: {expression}")
    print(f"{'='*60}")
    
    try:
        # Análisis léxico
        lexer = Lexer(expression)
        tokens = lexer.tokenize()
        print("\nTokens:")
        for token in tokens:
            if token.type != TokenType.EOF:
                print(f"  {token.type.value:12} : {token.value}")
        
        # Análisis sintáctico
        parser = Parser(tokens)
        ast = parser.parse()
        print("\nÁrbol Sintáctico Abstracto (AST):")
        print_ast(ast)
        
        # Evaluación
        evaluator = Evaluator(variables)
        result = evaluator.evaluate(ast)
        print(f"\nResultado: {result}")
        
        return result
    
    except Exception as e:
        print(f"\n❌ Error: {e}")
        return None

def main():
    """Función principal con ejemplos"""
    print("="*60)
    print("PARSER RECURSIVO DESCENDENTE")
    print("Implementación de Gramática Independiente del Contexto")
    print("="*60)
    
    # Ejemplos de expresiones
    examples = [
        "3 + 5",
        "10 - 2 * 3",
        "(5 + 3) * 2",
        "100 / (2 + 3) - 5",
        "2 * 3 + 4 * 5",
        "x + y * 2",
    ]
    
    # Variables para el último ejemplo
    variables = {'x': 10, 'y': 5}
    
    for i, expr in enumerate(examples):
        if i == len(examples) - 1:
            # Último ejemplo usa variables
            parse_and_evaluate(expr, variables)
        else:
            parse_and_evaluate(expr)
    
    # Ejemplo de error sintáctico
    print("\n" + "="*60)
    print("EJEMPLO DE ERROR SINTÁCTICO")
    print("="*60)
    parse_and_evaluate("3 + * 5")  # Error: operador sin operando izquierdo

if __name__ == "__main__":
    main()
