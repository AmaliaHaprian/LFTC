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
    'statements : statement'
    productions.append("statements -> statement")

def p_statements_many(p):
    'statements : statement statements'
    productions.append("statements -> statement statements")

def p_statement_assignment(p):
    'statement : assignment'
    productions.append("statement -> assignment")

def p_statement_if(p):
    'statement : if_statement'
    productions.append("statement -> if_statement")

def p_if(p):
    'if_statement : IF condition statements optional_else'
    productions.append("if_statement -> IF condition statements optional_else")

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
    'for_loop : FOR IDENTIFIER IN shape_collection statements'
    productions.append("for_loop -> FOR IDENTIFIER IN shape_collection statements")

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
    'output_statement : OUTPUT expression'
    productions.append("output_statement -> OUTPUT expression")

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
    'circle_definition : CIRCLE IDENTIFIER EQUALS point_reference COMMA unsigned_integer'
    productions.append("statement -> CIRCLE IDENTIFIER = point_reference , unsigned_integer")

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
    productions.append("statement -> TRANSLATE IDENTIFIER BY point")

def p_statement_rotate(p):
    'rotate : ROTATE IDENTIFIER BY number'
    productions.append("ROTATE -> ROTATE IDENTIFIER BY number")

def p_statement_scale(p):
    'scale : SCALE IDENTIFIER BY number'
    productions.append("scale -> SCALE IDENTIFIER BY number")

def p_point_definition(p):
    'point_definition : POINT IDENTIFIER EQUALS point'
    productions.append("point_definition -> POINT IDENTIFIER = point")

def p_point_list_one(p):
    'point_list : point'
    productions.append("point_list -> point")

def p_point_list_many(p):
    'point_list : point COMMA point_list'
    productions.append("point_list -> point , point")

def p_point(p):
    'point : LPAREN number COMMA number RPAREN'
    productions.append("point -> ( number , number )")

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
    'identifier_list : IDENTIFIER'
    productions.append("identifier_list -> IDENTIFIER")

def p_identifier_list_many(p):
    'identifier_list : IDENTIFIER COMMA identifier_list'
    productions.append("identifier_list -> IDENTIFIER , identifier_list")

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
    'expression : term'
    productions.append("expression -> term")

def p_expression_two(p):
    'expression : expression add_operator term'
    productions.append("expression -> expression add_operator term")

def p_term_one(p):
    'term : factor'
    productions.append("term -> factor")

def p_term_two(p):
    'term : term multiply_operator factor'
    productions.append("term -> term multiply_operator factor")

def p_factor_one(p):
    'factor : number'
    productions.append("factor -> number")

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
    'condition : expression comparison_operator expression'
    productions.append("condition -> expression comparison_operator expression")

def p_condition_logical(p):
    'condition : expression logical_operator expression'
    productions.append("condition -> condition logical_operator condition")

def p_condition(p):
    'condition : LPAREN condition RPAREN'
    productions.append("condition -> ( condition ) ")

def p_not_condition(p):
    'not_condition : NOT condition'
    productions.append("condition -> NOT condition")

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
    productions.append("comparison_operator -> " + p[1])

def p_logical_operator_and(p):
    'logical_operator : AND'
    productions.append("logical_operator -> AND")

def p_logical_operator_or(p):
    'logical_operator : OR'
    productions.append("logical_operator -> OR")

def p_unsigned_integer(p):
    'unsigned_integer : INTEGER'
    productions.append("unsigned_integer -> INTEGER")

# def p_unsigned_integer_one(p):
#     productions.append("unsigned_integer -> non_zero_digit")
#
# def p_unsigned_integer_many(p):
#     productions.append("unsigned_integer -> non_zero_digit digts")
#
# def p_letter_or_digit_letter(p):
#     productions.append("letter_or_digit -> letter")
#
# def p_letter_or_digit_digit(p):
#     productions.append("letter_or_digit -> digit")

def p_number_integer(p):
    'number : INTEGER'
    productions.append("number -> INTEGER")

def p_number_real(p):
    'number : REAL'
    productions.append("number -> REAL")

# def p_real(p):
#     productions.append("real -> integer.digits")

# def p_integer(p):
#     productions.append("integer -> 0")
#     productions.append("integer -> sign unsigned_integer")
#     productions.append("integer -> unsigned_integer")
#
# def p_sign_plus(p):
#     productions.append("sign -> +")
#
# def p_sign_minus(p):
#     productions.append("sign -> -")
#
# def p_digits_one(p):
#     productions.append("digits -> digit")
#
# def p_digits_many(p):
#     productions.append("digits -> digits")

def p_statements_empty(p):
    'statements :'
    productions.append("statements -> epsilon")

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