import ply.yacc as yacc

import scanner
tokens = (
    'IDENTIFIER',
    'INTEGER',
    'REAL',
    'STRING',

    'IF',
    'ELSE',
    'FOR',
    'IN',
    'INPUT',
    'OUTPUT',
    'END_IF',
    'END_FOR',

    'POINT',
    'LINE',
    'TRIANGLE',
    'RECTANGLE',
    'CIRCLE',

    'TRANSLATE',
    'ROTATE',
    'SCALE',
    'BY',

    'DISTANCE',
    'AREA',
    'PERIMETER',

    'PLUS',
    'MINUS',
    'MULTIPLY',
    'DIVIDE',
    'EQUALS',
    'EQUAL',
    'NOT_EQUAL',
    'GREATER',
    'GREATER_EQUAL',
    'LESS',
    'LESS_EQUAL',
    'NOT',
    'AND',
    'OR',

    'LPAREN',
    'RPAREN',
    'LBRACKET',
    'RBRACKET',
    'COMMA',
    'ARROW'
)

TOKEN_MAPPING = {
    '=': "EQUALS",
    '==': "EQUAL",
    '!=': "NOT_EQUAL",
    '>': "GREATER",
    '>=': "GREATER_EQUAL",
    '<': "LESS",
    '<=': "LESS_EQUAL",
    '-': "MINUS",
    '*': "MULTIPLY",
    'NOT': "NOT",
    'AND': "AND",
    'OR': "OR",
    '(': "LPAREN",
    ')': "RPAREN",
    ',': "COMMA",
    '[': "LBRACKET",
    ']': "RBRACKET",
    '->': "ARROW",
    'if': "IF",
    'else': "ELSE",
    'for': "FOR",
    'in': "IN",
    'input': "INPUT",
    'output': "OUTPUT",
    'point': "POINT",
    'distance': "DISTANCE",
    'area': "AREA",
    'perimeter': "PERIMETER",
    'plus': "PLUS",
    'minus': "MINUS",
    'multiply': "MULTIPLY",
    'divide': "DIVIDE",
    'translate': "TRANSLATE",
    'rotate': "ROTATE",
    'scale': "SCALE",
    'by': "BY",
    'triangle': "TRIANGLE",
    'rectangle': "RECTANGLE",
    'circle': "CIRCLE",
    '/': "DIVIDE",
    '+': "PLUS",
}
productions = []

def p_program(p):
    'program : statements'
    productions.append("program -> statements")

def p_statements_one(p):
    'statements : statement statements_tail'
    productions.append("statements -> statement statements_tail")

def p_statements_tail_one(p):
    'statements_tail : statement statements_tail'
    productions.append("statements_tail -> statement statements_tail")

def p_statements_tail_empty(p):
    'statements_tail :'
    productions.append("statements_tail -> epsilon")

def p_statement_assignment(p):
    'statement : assignment'
    productions.append("statement -> assignment")

def p_statement_if(p):
    'statement : if_statement'
    productions.append("statement -> if_statement")

def p_if(p):
    'if_statement : IF condition statements optional_else END_IF'
    productions.append("if_statement -> IF condition statements optional_else END_IF")

def p_else(p):
    'optional_else : ELSE statements'
    productions.append("optional_else -> ELSE statements")

def p_else_empty(p):
    'optional_else :'
    productions.append("optional_else -> empty")

def p_statement_for(p):
    'statement : for_loop'
    productions.append("statement -> for_loop")

def p_for_loop(p):
    'for_loop : FOR IDENTIFIER IN shape_collection statements END_FOR'
    productions.append("for_loop -> FOR IDENTIFIER IN shape_collection statements END_FOR")

def p_statement_input(p):
    'statement : input_statement'
    productions.append("statement -> input_statement")

def p_input(p):
    'input_statement : INPUT IDENTIFIER'
    productions.append("input -> INPUT IDENTIFIER")

def p_statement_output(p):
    'statement : output_statement'
    productions.append("statement -> output_statement")

def p_output_statement(p):
    'output_statement : OUTPUT output_value'
    productions.append("output_statement -> OUTPUT output_value")

def p_output_value_expression(p):
    'output_value : expression'
    productions.append("output_value -> expression")

def p_output_value_string(p):
    'output_value : STRING'
    productions.append("output_value -> STRING")

def p_statement_point_definition(p):
    'statement : point_definition'
    productions.append("statement -> point_definition")

def p_statement_line_definition(p):
    'statement : line_definition'
    productions.append("statement -> line_definition")

def p_line_definition(p):
    'line_definition : LINE IDENTIFIER EQUALS point_reference ARROW point_reference'
    productions.append('line_definition -> LINE IDENTIFIER EQUALS point_reference -> point_reference')

def p_statement_shape_definition(p):
    'statement : shape_definition'
    productions.append("statement -> shape_definition")

def p_shape_definition_rectangle(p):
    'shape_definition : rectangle_definition'
    productions.append("shape_definition -> rectangle_definition")

def p_shape_definition_triangle(p):
    'shape_definition : triangle_definition'
    productions.append("shape_definition -> triangle_definition")

def p_shape_definition_circle(p):
    'shape_definition : circle_definition'
    productions.append("shape_definition -> circle_definition")

def p_triangle_definition(p):
    'triangle_definition : TRIANGLE IDENTIFIER EQUALS point_reference point_reference point_reference'
    productions.append("triangle_definition -> TRIANGLE IDENTIFIER = point_reference point_reference point_reference")

def p_rectangle_definition(p):
    'rectangle_definition : RECTANGLE IDENTIFIER EQUALS point_reference point_reference point_reference point_reference'
    productions.append("rectangle_definition -> RECTANGLE IDENTIFIER = point_reference point_reference point_reference point_reference")

def p_circle_definition(p):
    'circle_definition : CIRCLE IDENTIFIER EQUALS point_reference COMMA INTEGER'
    productions.append("circle_definition -> CIRCLE IDENTIFIER = point_reference , INTEGER")

def p_statement_transformation(p):
    'statement : transformation_statement'
    productions.append("statement -> transformation_statement")

def p_transformation_statement_translate(p):
    'transformation_statement : translate'
    productions.append("transformation_statement -> translate")

def p_transformation_statement_rotate(p):
    'transformation_statement : rotate'
    productions.append("transformation_statement -> rotate")

def p_transformation_statement_scale(p):
    'transformation_statement : scale'
    productions.append("transformation_statement -> scale")

def p_translate(p):
    'translate : TRANSLATE IDENTIFIER BY point'
    productions.append("translate -> TRANSLATE IDENTIFIER BY point")

def p_statement_rotate(p):
    'rotate : ROTATE IDENTIFIER BY numeric_value'
    productions.append("rotate -> ROTATE IDENTIFIER BY numeric_value")

def p_statement_scale(p):
    'scale : SCALE IDENTIFIER BY numeric_value'
    productions.append("scale -> SCALE IDENTIFIER BY numeric_value")

def p_point_definition(p):
    'point_definition : POINT IDENTIFIER EQUALS point'
    productions.append("point_definition -> POINT IDENTIFIER = point")

def p_point(p):
    'point : LPAREN numeric_value COMMA numeric_value RPAREN'
    productions.append("point -> ( numeric_value , numeric_value )")

def p_numeric_value_integer(p):
    'numeric_value : INTEGER'
    productions.append("numeric_value -> INTEGER")

def p_numeric_value_real(p):
    'numeric_value : REAL'
    productions.append("numeric_value -> REAL")

def p_shape_collection_one(p):
    'shape_collection : shape_list'
    productions.append("shape_collection -> shape_list")

def p_shape_collection_two(p):
    'shape_collection : IDENTIFIER'
    productions.append("shape_collection -> IDENTIFIER")

def p_shape_list(p):
    'shape_list : LBRACKET identifier_list RBRACKET'
    productions.append("shape_list -> [ identifier_list ]")

def p_assignment(p):
    'assignment : IDENTIFIER EQUALS expression'
    productions.append("assignment -> IDENTIFIER = expression")

def p_identifier_list_one(p):
    'identifier_list : IDENTIFIER identifier_list_tail'
    productions.append("identifier_list -> IDENTIFIER identifier_list_tail")

def p_identifier_list_tail_many(p):
    'identifier_list_tail : COMMA IDENTIFIER identifier_list_tail'
    productions.append("identifier_list_tail -> , IDENTIFIER identifier_list_tail")

def p_identifier_list_tail_empty(p):
    'identifier_list_tail :'
    productions.append("identifier_list_tail -> epsilon")

def p_point_reference(p):
    'point_reference : IDENTIFIER'
    productions.append("point_reference -> IDENTIFIER")

def p_function_call_area(p):
    'function_call : area_function'
    productions.append("function_call -> area_function")

def p_function_call_perimeter(p):
    'function_call : perimeter_function'
    productions.append("function_call -> perimeter_function")

def p_function_call_distance(p):
    'function_call : distance_function'
    productions.append("function_call -> distance_function")

def p_distance_function(p):
    'distance_function : DISTANCE LPAREN point_reference COMMA point_reference RPAREN'
    productions.append("distance_function -> DISTANCE ( point_reference , point_reference )")

def p_area_function(p):
    'area_function : AREA LPAREN IDENTIFIER RPAREN'
    productions.append("area_function -> AREA ( IDENTIFIER )")

def p_perimeter_function(p):
    'perimeter_function : PERIMETER LPAREN IDENTIFIER RPAREN'
    productions.append("perimeter_function -> PERIMETER ( IDENTIFIER )")

def p_expression_one(p):
    'expression : term expression_tail'
    productions.append("expression -> term expression_tail")

def p_expression_tail_one(p):
    'expression_tail : add_operator term expression_tail'
    productions.append("expression_tail -> add_operator term expression_tail")

def p_expression_tail_empty(p):
    'expression_tail :'
    productions.append("expression_tail -> epsilon")

def p_term_one(p):
    'term : factor term_tail'
    productions.append("term -> factor term_tail")

def p_term_tail_one(p):
    'term_tail : multiply_operator factor term_tail'
    productions.append("term_tail -> multiply_operator factor term_tail")

def p_term_tail_empty(p):
    'term_tail :'
    productions.append("term_tail -> epsilon")

def p_factor_numeric(p):
    'factor : numeric_value'
    productions.append("factor -> numeric_value")

def p_factor_two(p):
    'factor : IDENTIFIER'
    productions.append("factor -> IDENTIFIER")

def p_factor_three(p):
    'factor : LPAREN expression RPAREN'
    productions.append("factor -> ( expression )")

def p_factor_four(p):
    'factor : function_call'
    productions.append("factor -> function_call ")

def p_condition_comparison(p):
    'condition : logical_term condition_tail'
    productions.append("condition -> logical_term condition_tail")

def p_condition_tail_or(p):
    'condition_tail : OR logical_term condition_tail'
    productions.append("condition_tail -> OR logical_term condition_tail")

def p_condition_tail_empty(p):
    'condition_tail :'
    productions.append("condition_tail -> epsilon")

def p_logical_term(p):
    'logical_term : logical_factor logical_term_tail'
    productions.append("logical_term -> logical_factor logical_term_tail")

def p_logical_term_tail_and(p):
    'logical_term_tail : AND logical_factor logical_term_tail'
    productions.append("logical_term_tail -> AND logical_factor logical_term_tail")

def p_logical_term_tail_empty(p):
    'logical_term_tail :'
    productions.append("logical_term_tail -> epsilon")

def p_logical_factor_not(p):
    'logical_factor : NOT logical_factor'
    productions.append("logical_factor -> NOT logical_factor")

def p_logical_factor_comparison(p):
    'logical_factor : expression comparison_operator expression'
    productions.append("logical_factor -> expression comparison_operator expression")

# def p_identifier_letter(p):
#     'identifier : letter'
#     productions.append("identifier -> letter")
#
# def p_identifier_many(p):
#     'identifier : letter identifier_rest'
#     productions.append("identifier -> letter identifier_rest")
#
# def p_identifier_rest_one(p):
#     'identifier_rest : letter_or_digit'
#     productions.append("identifier_rest -> letter_or_digit")
#
# def p_identifier_rest_many(p):
#     'identifier_rest : letter_or_digit identifier_rest'
#     productions.append("identifier_rest -> letter_or_digit identifier_rest")

def p_add_operator_plus(p):
    'add_operator : PLUS'
    productions.append("add_operator -> + ")

def p_add_operator_minus(p):
    'add_operator : MINUS'
    productions.append("add_operator -> - ")

def p_multiply_operator_multiply(p):
    'multiply_operator : MULTIPLY'
    productions.append("multiply_operator -> * ")

def p_multiply_operator_divide(p):
    'multiply_operator : DIVIDE'
    productions.append("multiply_operator -> / ")

def p_operator_add_op(p):
    'operator : add_operator'
    productions.append("operator -> add_operator")

def p_operator_multiply_op(p):
    'operator : multiply_operator'
    productions.append("operator -> multiply_operator")

def p_comparison_operator(p):
    '''comparison_operator : EQUAL
                           | NOT_EQUAL
                           | GREATER
                           | LESS
                           | GREATER_EQUAL
                           | LESS_EQUAL'''
    productions.append("comparison_operator -> " + str(p[1]))

def p_logical_operator_and(p):
    'logical_operator : AND'
    productions.append("logical_operator -> AND")

def p_logical_operator_or(p):
    'logical_operator : OR'
    productions.append("logical_operator -> OR")


def p_error(p):
    if p:
        print("Syntax error at:", p.value)
    else:
        print("Syntax error at end of input")

parser = yacc.yacc(start='program')

class PIFLexer:
    def __init__(self, pif):
        self.pif = pif
        self.position = 0

    def token(self):
        if self.position >=len(self.pif):
            return None

        token_type, value = self.pif[self.position]
        self.position += 1

        class Token:
            pass

        token = Token()
        if token_type in TOKEN_MAPPING:
            token.type = TOKEN_MAPPING[token_type]
        else:
            token.type = token_type
        token.value = value
        token.lineno = 1
        token.lexpos = self.position
        return token

def parse_pif(pif):
    productions.clear()

    lexer = PIFLexer(pif)
    result = parser.parse(lexer=lexer)

    if result is not None or productions:
        print("String of productions:")
        for production in productions:
            print(production)

    return result

pif, st = scanner.scan()
for item in pif:
    print(item)
result = parse_pif(pif)
print(result)