"""
MyLang Interpreter
==================
Implements the Gold Parser grammar:
  - Declaration statements
  - Assignment statements (=, +=, -=, *=, /=, ++, --)
  - If / If-else / else-if chains
  - For loop  (classic)
  - For-each  
  - For-range 
  - Method declaration + calling
"""

import re
import sys

# ─────────────────────────────────────────
#  LEXER
# ─────────────────────────────────────────

TOKEN_SPEC = [
    ('SKIP',     r'[ \t\r\n]+|//[^\n]*|/\*.*?\*/'),   # comments first!
    ('FLOAT',    r'\d+\.\d+'),
    ('INT',      r'\d+'),
    ('STRING',   r'"[^"]*"'),
    ('BOOL',     r'\b(true|false)\b'),
    ('KEYWORD',  r'\b(int|float|string|bool|void|list|if|else|for|in|to|step|return|print)\b'),
    ('ID',       r'[A-Za-z_][A-Za-z0-9_]*'),
    ('INC',      r'\+\+'),
    ('DEC',      r'--'),
    ('ADDEQ',    r'\+='),
    ('SUBEQ',    r'-='),
    ('MULEQ',    r'\*='),
    ('DIVEQ',    r'/='),
    ('EQ',       r'=='),
    ('NEQ',      r'!='),
    ('LEQ',      r'<='),
    ('GEQ',      r'>='),
    ('LT',       r'<'),
    ('GT',       r'>'),
    ('ASSIGN',   r'='),
    ('PLUS',     r'\+'),
    ('MINUS',    r'-'),
    ('MUL',      r'\*'),
    ('DIV',      r'/'),
    ('MOD',      r'%'),
    ('LPAREN',   r'\('),
    ('RPAREN',   r'\)'),
    ('LBRACE',   r'\{'),
    ('RBRACE',   r'\}'),
    ('SEMI',     r';'),
    ('COMMA',    r','),
    ('LBRACKET', r'\['),
    ('RBRACKET', r'\]'),
    ('MISMATCH', r'.'),
]
MASTER = re.compile('|'.join(f'(?P<{n}>{p})' for n, p in TOKEN_SPEC), re.DOTALL)


class Token:
    def __init__(self, kind, value, line):
        self.kind = kind
        self.value = value
        self.line = line

    def __repr__(self):
        return f'Token({self.kind}, {self.value!r})'


def tokenize(source):
    tokens = []
    line = 1
    for m in MASTER.finditer(source):
        kind = m.lastgroup
        value = m.group()
        if kind == 'SKIP':
            line += value.count('\n')
            continue
        if kind == 'MISMATCH':
            raise SyntaxError(f'Unexpected character {value!r} on line {line}')
        if kind == 'BOOL':
            pass
        elif kind == 'KEYWORD':
            kind = value.upper()   # 'int' -> 'INT', 'if' -> 'IF', etc.
        elif kind == 'FLOAT':
            value = float(value)
        elif kind == 'INT':
            value = int(value)
        elif kind == 'STRING':
            value = value[1:-1]    # strip quotes
        tokens.append(Token(kind, value, line))
    return tokens


# ─────────────────────────────────────────
#  PARSER  (Recursive-Descent)
# ─────────────────────────────────────────

class Parser:
    def __init__(self, tokens):
        self.tokens = tokens
        self.pos = 0

    # ── helpers ──────────────────────────

    def peek(self):
        if self.pos < len(self.tokens):
            return self.tokens[self.pos]
        return Token('EOF', None, -1)

    def consume(self, kind=None):
        tok = self.peek()
        if kind and tok.kind != kind:
            raise SyntaxError(
                f'Line {tok.line}: expected {kind}, got {tok.kind} ({tok.value!r})')
        self.pos += 1
        return tok

    def match(self, *kinds):
        return self.peek().kind in kinds

    # ── program ──────────────────────────

    def parse_program(self):
        stmts = self.parse_stmt_list()
        return ('program', stmts)

    def parse_stmt_list(self):
        stmts = []
        while not self.match('EOF', 'RBRACE'):
            stmts.append(self.parse_stmt())
        return stmts

    # ── statement dispatcher ─────────────

    TYPES = {'INT', 'FLOAT', 'STRING', 'BOOL', 'VOID', 'LIST'}

    def parse_stmt(self):
        pk = self.peek()

        if pk.kind in self.TYPES:
            # could be declaration or method declaration
            return self.parse_decl_or_method()
        if pk.kind == 'IF':
            return self.parse_if()
        if pk.kind == 'FOR':
            return self.parse_for()
        if pk.kind == 'RETURN':
            return self.parse_return()
        if pk.kind == 'PRINT':
            return self.parse_print()
        if pk.kind == 'ID':
            return self.parse_assign_or_call()
        raise SyntaxError(f'Line {pk.line}: unexpected token {pk.kind} ({pk.value!r})')

    # ── 1. DECLARATION / METHOD DECL ─────

    def parse_decl_or_method(self):
        type_tok = self.consume()        # int / float / …
        name_tok = self.consume('ID')

        if self.match('LPAREN'):
            # method declaration
            return self.parse_method_decl(type_tok.value, name_tok.value)

        # variable declaration
        if self.match('ASSIGN'):
            self.consume('ASSIGN')
            expr = self.parse_expr()
            self.consume('SEMI')
            return ('decl', type_tok.value, name_tok.value, expr)
        self.consume('SEMI')
        return ('decl', type_tok.value, name_tok.value, None)

    # ── 2. ASSIGNMENT ────────────────────

    def parse_assign_or_call(self):
        name_tok = self.consume('ID')

        if self.match('LPAREN'):
            # method call statement
            self.consume('LPAREN')
            args = self.parse_arg_list()
            self.consume('RPAREN')
            self.consume('SEMI')
            return ('call_stmt', name_tok.value, args)

        op = self.peek().kind
        if op == 'INC':
            self.consume('INC'); self.consume('SEMI')
            return ('assign', name_tok.value, '+=', ('int_lit', 1))
        if op == 'DEC':
            self.consume('DEC'); self.consume('SEMI')
            return ('assign', name_tok.value, '-=', ('int_lit', 1))
        OP_MAP = {'ASSIGN':'=','ADDEQ':'+=','SUBEQ':'-=','MULEQ':'*=','DIVEQ':'/='}
        if op in OP_MAP:
            self.consume()
            expr = self.parse_expr()
            self.consume('SEMI')
            return ('assign', name_tok.value, OP_MAP[op], expr)

        raise SyntaxError(f'Line {name_tok.line}: expected assignment operator')

    # ── 3. IF / IF-ELSE ──────────────────

    def parse_if(self):
        self.consume('IF')
        self.consume('LPAREN')
        cond = self.parse_condition()
        self.consume('RPAREN')
        then_blk = self.parse_block()

        if self.match('ELSE'):
            self.consume('ELSE')
            if self.match('IF'):
                else_blk = self.parse_if()           # else-if chain
            else:
                else_blk = self.parse_block()
            return ('if', cond, then_blk, else_blk)

        return ('if', cond, then_blk, None)

    def parse_condition(self):
        left = self.parse_expr()
        if self.peek().kind in ('EQ','NEQ','LT','GT','LEQ','GEQ'):
            op = self.consume().kind
            right = self.parse_expr()
            return ('binop', op, left, right)
        return left

    # ── 4. FOR LOOPS ─────────────────────

    def parse_for(self):
        self.consume('FOR')
        self.consume('LPAREN')

        # peek to decide which form
        saved = self.pos

        # for-each:  for ( Type id in id )
        if self.peek().kind in self.TYPES:
            type_tok = self.consume()
            if self.peek().kind == 'ID':
                var_tok = self.consume('ID')
                if self.match('IN'):
                    self.consume('IN')
                    coll_tok = self.consume('ID')
                    self.consume('RPAREN')
                    body = self.parse_block()
                    return ('foreach', type_tok.value, var_tok.value, coll_tok.value, body)
                # not foreach — backtrack and fall through to classic
                self.pos = saved

        # for-range:  for ( id = expr to expr [step expr] )
        if self.peek().kind == 'ID':
            id_tok = self.peek()
            self.pos += 1
            if self.match('ASSIGN'):
                self.consume('ASSIGN')
                start = self.parse_expr()
                if self.match('TO'):
                    self.consume('TO')
                    end = self.parse_expr()
                    step = None
                    if self.match('STEP'):
                        self.consume('STEP')
                        step = self.parse_expr()
                    self.consume('RPAREN')
                    body = self.parse_block()
                    return ('forrange', id_tok.value, start, end, step, body)
                # not for-range — backtrack
                self.pos = saved
            else:
                self.pos = saved

        # classic:  for ( init ; cond ; update )
        self.pos = saved
        init = self.parse_for_init()
        self.consume('SEMI')
        cond = self.parse_condition()
        self.consume('SEMI')
        update = self.parse_for_update()
        self.consume('RPAREN')
        body = self.parse_block()
        return ('for', init, cond, update, body)

    def parse_for_init(self):
        if self.match('SEMI'):
            return None
        if self.peek().kind in self.TYPES:
            type_tok = self.consume()
            name_tok = self.consume('ID')
            self.consume('ASSIGN')
            expr = self.parse_expr()
            return ('decl', type_tok.value, name_tok.value, expr)
        name_tok = self.consume('ID')
        self.consume('ASSIGN')
        expr = self.parse_expr()
        return ('assign', name_tok.value, 'ASSIGN', expr)

    def parse_for_update(self):
        name_tok = self.consume('ID')
        op = self.peek().kind
        if op == 'INC':
            self.consume('INC')
            return ('assign', name_tok.value, '+=', ('int_lit', 1))
        if op == 'DEC':
            self.consume('DEC')
            return ('assign', name_tok.value, '-=', ('int_lit', 1))
        if op in ('ADDEQ','SUBEQ','MULEQ','DIVEQ'):
            self.consume()
            return ('assign', name_tok.value, op, self.parse_expr())
        raise SyntaxError(f'Expected update operator, got {op}')

    # ── 5. METHOD DECLARATION ────────────

    def parse_method_decl(self, ret_type, name):
        self.consume('LPAREN')
        params = self.parse_param_list()
        self.consume('RPAREN')
        body = self.parse_block()
        return ('method_decl', ret_type, name, params, body)

    def parse_param_list(self):
        params = []
        if self.match('RPAREN'):
            return params
        params.append(self.parse_param())
        while self.match('COMMA'):
            self.consume('COMMA')
            params.append(self.parse_param())
        return params

    def parse_param(self):
        type_tok = self.consume()
        name_tok = self.consume('ID')
        return (type_tok.value, name_tok.value)

    def parse_arg_list(self):
        args = []
        if self.match('RPAREN'):
            return args
        args.append(self.parse_expr())
        while self.match('COMMA'):
            self.consume('COMMA')
            args.append(self.parse_expr())
        return args

    # ── RETURN ───────────────────────────

    def parse_return(self):
        self.consume('RETURN')
        if self.match('SEMI'):
            self.consume('SEMI')
            return ('return', None)
        expr = self.parse_expr()
        self.consume('SEMI')
        return ('return', expr)

    # ── PRINT (built-in) ─────────────────

    def parse_print(self):
        self.consume('PRINT')
        self.consume('LPAREN')
        args = self.parse_arg_list()
        self.consume('RPAREN')
        self.consume('SEMI')
        return ('print', args)

    # ── BLOCK ────────────────────────────

    def parse_block(self):
        self.consume('LBRACE')
        stmts = self.parse_stmt_list()
        self.consume('RBRACE')
        return stmts

    # ── EXPRESSIONS ──────────────────────

    def parse_expr(self):
        node = self.parse_term()
        while self.match('PLUS', 'MINUS'):
            op = self.consume().kind
            node = ('binop', op, node, self.parse_term())
        return node

    def parse_term(self):
        node = self.parse_factor()
        while self.match('MUL', 'DIV', 'MOD'):
            op = self.consume().kind
            node = ('binop', op, node, self.parse_factor())
        return node

    def parse_factor(self):
        pk = self.peek()

        if pk.kind == 'LPAREN':
            self.consume('LPAREN')
            node = self.parse_expr()
            self.consume('RPAREN')
            return node

        if pk.kind == 'MINUS':
            self.consume('MINUS')
            return ('neg', self.parse_factor())

        if pk.kind == 'INT':
            self.consume()
            return ('int_lit', pk.value)

        if pk.kind == 'FLOAT':
            self.consume()
            return ('float_lit', pk.value)

        if pk.kind == 'STRING':
            self.consume()
            return ('str_lit', pk.value)

        if pk.kind == 'BOOL':
            self.consume()
            return ('bool_lit', pk.value == 'true')

        if pk.kind == 'ID':
            self.consume()
            if self.match('LPAREN'):        # function call expression
                self.consume('LPAREN')
                args = self.parse_arg_list()
                self.consume('RPAREN')
                return ('call_expr', pk.value, args)
            return ('var', pk.value)

        if pk.kind == 'LBRACKET':
            self.consume('LBRACKET')
            items = []
            if not self.match('RBRACKET'):
                items.append(self.parse_expr())
                while self.match('COMMA'):
                    self.consume('COMMA')
                    items.append(self.parse_expr())
            self.consume('RBRACKET')
            return ('list_lit', items)

        raise SyntaxError(f'Line {pk.line}: unexpected {pk.kind} ({pk.value!r}) in expression')


# ─────────────────────────────────────────
#  INTERPRETER
# ─────────────────────────────────────────

class ReturnSignal(Exception):
    def __init__(self, value):
        self.value = value


class Environment:
    def __init__(self, parent=None):
        self.vars = {}
        self.parent = parent

    def get(self, name):
        if name in self.vars:
            return self.vars[name]
        if self.parent:
            return self.parent.get(name)
        raise NameError(f'Undefined variable: {name}')

    def set(self, name, value):
        self.vars[name] = value

    def update(self, name, value):
        if name in self.vars:
            self.vars[name] = value
        elif self.parent:
            self.parent.update(name, value)
        else:
            raise NameError(f'Undefined variable: {name}')


class Interpreter:
    def __init__(self):
        self.global_env = Environment()
        self.functions = {}       # name -> (params, body, closure_env)

    def run(self, ast):
        self.exec_stmts(ast[1], self.global_env)

    # ── statement executor ───────────────

    def exec_stmts(self, stmts, env):
        for stmt in stmts:
            self.exec_stmt(stmt, env)

    def exec_stmt(self, stmt, env):
        kind = stmt[0]

        # 1. Declaration
        if kind == 'decl':
            _, typ, name, expr = stmt
            value = self.eval_expr(expr, env) if expr else None
            env.set(name, value)

        # 2. Assignment
        elif kind == 'assign':
            _, name, op, expr = stmt
            val = self.eval_expr(expr, env)
            if op in ('=', 'ASSIGN'):
                env.update(name, val)
            elif op == '+=':
                env.update(name, (env.get(name) or 0) + val)
            elif op == '-=':
                env.update(name, (env.get(name) or 0) - val)
            elif op == '*=':
                env.update(name, (env.get(name) or 0) * val)
            elif op == '/=':
                env.update(name, (env.get(name) or 0) / val)

        # 3. If / If-else
        elif kind == 'if':
            _, cond, then_blk, else_blk = stmt
            if self.eval_expr(cond, env):
                self.exec_stmts(then_blk, Environment(env))
            elif else_blk is not None:
                if isinstance(else_blk, tuple):   # else-if node
                    self.exec_stmt(else_blk, env)
                else:
                    self.exec_stmts(else_blk, Environment(env))

        # 4a. Classic for
        elif kind == 'for':
            _, init, cond, update, body = stmt
            loop_env = Environment(env)
            if init:
                self.exec_stmt(init, loop_env)
            while self.eval_expr(cond, loop_env):
                self.exec_stmts(body, Environment(loop_env))
                self.exec_stmt(update, loop_env)

        # 4b. For-each
        elif kind == 'foreach':
            _, typ, var_name, coll_name, body = stmt
            collection = env.get(coll_name)
            if not hasattr(collection, '__iter__'):
                raise TypeError(f'{coll_name} is not iterable')
            for item in collection:
                loop_env = Environment(env)
                loop_env.set(var_name, item)
                self.exec_stmts(body, loop_env)

        # 4c. For-range
        elif kind == 'forrange':
            _, var_name, start_expr, end_expr, step_expr, body = stmt
            start = self.eval_expr(start_expr, env)
            end   = self.eval_expr(end_expr, env)
            step  = self.eval_expr(step_expr, env) if step_expr else 1
            i = start
            while (step > 0 and i <= end) or (step < 0 and i >= end):
                loop_env = Environment(env)
                loop_env.set(var_name, i)
                self.exec_stmts(body, loop_env)
                i += step

        # 5. Method declaration
        elif kind == 'method_decl':
            _, ret_type, name, params, body = stmt
            self.functions[name] = (params, body, env)

        # 6. Method call (statement)
        elif kind == 'call_stmt':
            _, name, args = stmt
            self.call_function(name, args, env)

        # Print (built-in)
        elif kind == 'print':
            parts = [str(self.eval_expr(a, env)) for a in stmt[1]]
            print(' '.join(parts))

        # Return
        elif kind == 'return':
            value = self.eval_expr(stmt[1], env) if stmt[1] else None
            raise ReturnSignal(value)

        else:
            raise RuntimeError(f'Unknown statement kind: {kind}')

    # ── expression evaluator ─────────────

    def eval_expr(self, node, env):
        if node is None:
            return None

        kind = node[0]

        if kind == 'int_lit':    return node[1]
        if kind == 'float_lit':  return node[1]
        if kind == 'str_lit':    return node[1]
        if kind == 'bool_lit':   return node[1]
        if kind == 'var':        return env.get(node[1])

        if kind == 'list_lit':
            return [self.eval_expr(e, env) for e in node[1]]

        if kind == 'neg':
            return -self.eval_expr(node[1], env)

        if kind == 'binop':
            _, op, left, right = node
            l = self.eval_expr(left, env)
            r = self.eval_expr(right, env)
            ops = {
                'PLUS': lambda a,b: a+b, 'MINUS': lambda a,b: a-b,
                'MUL':  lambda a,b: a*b, 'DIV':   lambda a,b: a/b,
                'MOD':  lambda a,b: a%b,
                'EQ':   lambda a,b: a==b, 'NEQ': lambda a,b: a!=b,
                'LT':   lambda a,b: a<b,  'GT':  lambda a,b: a>b,
                'LEQ':  lambda a,b: a<=b, 'GEQ': lambda a,b: a>=b,
            }
            return ops[op](l, r)

        if kind == 'call_expr':
            _, name, args = node
            return self.call_function(name, args, env)

        raise RuntimeError(f'Unknown expression node: {kind}')

    # ── function call ────────────────────

    def call_function(self, name, arg_nodes, env):
        # built-ins
        if name == 'print':
            parts = [str(self.eval_expr(a, env)) for a in arg_nodes]
            print(' '.join(parts))
            return None
        if name == 'len':
            return len(self.eval_expr(arg_nodes[0], env))

        if name not in self.functions:
            raise NameError(f'Undefined function: {name}')

        params, body, closure = self.functions[name]
        call_env = Environment(closure)

        if len(params) != len(arg_nodes):
            raise TypeError(
                f'{name}() expects {len(params)} args, got {len(arg_nodes)}')

        for (_, param_name), arg_node in zip(params, arg_nodes):
            call_env.set(param_name, self.eval_expr(arg_node, env))

        try:
            self.exec_stmts(body, call_env)
        except ReturnSignal as r:
            return r.value
        return None


# ─────────────────────────────────────────
#  ENTRY POINT
# ─────────────────────────────────────────

def run_file(path):
    with open(path) as f:
        source = f.read()
    tokens = tokenize(source)
    ast = Parser(tokens).parse_program()
    Interpreter().run(ast)


if __name__ == '__main__':
    if len(sys.argv) < 2:
        print('Usage: python interpreter.py <source.lang>')
        sys.exit(1)
    run_file(sys.argv[1])
