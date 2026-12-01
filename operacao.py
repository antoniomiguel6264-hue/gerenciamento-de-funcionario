import sqlite3

CARGOS_PADRAO = [
    ('Estagiário', 1500.00),
    ('Assistente Administrativo', 2400.00),
    ('Analista de RH', 3800.00),
    ('Desenvolvedor Júnior', 4500.00),
    ('Desenvolvedor Pleno', 7200.00),
    ('Desenvolvedor Sênior', 10500.00),
    ('Gerente de Projetos', 12000.00),
]


def _conectar(banco='empresa.db'):
    return sqlite3.connect(banco)


def inicializar_arquivo(banco='empresa.db'):
    """Cria as tabelas de cargos e funcionários e popula os cargos iniciais."""
    with _conectar(banco) as conn:
        cursor = conn.cursor()

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS cargos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL UNIQUE,
                salario_base REAL NOT NULL
            )
        ''')

        cursor.execute('SELECT COUNT(*) FROM cargos')
        if cursor.fetchone()[0] == 0:
            cursor.executemany(
                'INSERT INTO cargos (nome, salario_base) VALUES (?, ?)',
                CARGOS_PADRAO
            )

        cursor.execute('''
            CREATE TABLE IF NOT EXISTS funcionarios (
                matricula INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL,
                idade INTEGER NOT NULL,
                cargo TEXT NOT NULL,
                cpf TEXT NOT NULL UNIQUE,
                salario REAL NOT NULL
            )
        ''')

        cursor.execute("SELECT seq FROM sqlite_sequence WHERE name='funcionarios'")
        if cursor.fetchone() is None:
            cursor.execute("INSERT INTO sqlite_sequence (name, seq) VALUES ('funcionarios', 1000)")

        conn.commit()


# =====================================================================
# GESTÃO DO PLANO DE CARGOS E SALÁRIOS
# =====================================================================

def listar_cargos_gui(banco='empresa.db'):
    """Retorna dicionário {cargo: salario_base} ordenado alfabeticamente."""
    with _conectar(banco) as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT nome, salario_base FROM cargos ORDER BY nome ASC')
        return {nome: float(salario) for nome, salario in cursor.fetchall()}


def salvar_cargo_gui(nome_cargo, salario_base, banco='empresa.db'):
    """Cadastra um novo cargo ou atualiza o piso salarial (e sincroniza funcionários)."""
    cargo_limpo = str(nome_cargo).strip()
    if not cargo_limpo:
        return False, 'Informe o nome do cargo.'

    try:
        salario_float = float(str(salario_base).replace(',', '.'))
        if salario_float <= 0:
            return False, 'O salário base deve ser maior que zero.'
    except ValueError:
        return False, 'Salário inválido.'

    with _conectar(banco) as conn:
        cursor = conn.cursor()
        cursor.execute('''
            INSERT INTO cargos (nome, salario_base)
            VALUES (?, ?)
            ON CONFLICT(nome) DO UPDATE SET salario_base = excluded.salario_base
        ''', (cargo_limpo, salario_float))

        cursor.execute(
            'UPDATE funcionarios SET salario = ? WHERE LOWER(TRIM(cargo)) = LOWER(?)',
            (salario_float, cargo_limpo)
        )
        conn.commit()

    return True, f'Cargo "{cargo_limpo}" definido com piso de R$ {salario_float:,.2f}!'


# =====================================================================
# OPERAÇÕES DE FUNCIONÁRIOS (VINCULADAS AO CARGO DEFINIDO)
# =====================================================================

def cadastro_gui(nome, idade, cargo, cpf, banco='empresa.db'):
    nome_limpo = str(nome).strip()
    cargo_limpo = str(cargo).strip()
    cpf_limpo = str(cpf).replace('.', '').replace('-', '').strip()

    if not nome_limpo or not cargo_limpo:
        return False, 'Nome e Cargo são obrigatórios.'

    if len(cpf_limpo) != 11 or not cpf_limpo.isdigit():
        return False, 'CPF inválido! Digite exatamente 11 números.'

    try:
        idade_int = int(idade)
        if idade_int <= 0:
            return False, 'A idade deve ser um número positivo.'
    except ValueError:
        return False, 'Idade deve ser um número inteiro.'

    cargos_disponiveis = listar_cargos_gui(banco)
    if cargo_limpo not in cargos_disponiveis:
        return False, f'Cargo "{cargo_limpo}" não está cadastrado no plano de cargos.'

    salario_definido = cargos_disponiveis[cargo_limpo]

    try:
        with _conectar(banco) as conn:
            cursor = conn.cursor()
            cursor.execute(
                'INSERT INTO funcionarios (nome, idade, cargo, cpf, salario) VALUES (?, ?, ?, ?, ?)',
                (nome_limpo, idade_int, cargo_limpo, cpf_limpo, salario_definido)
            )
            nova_matricula = cursor.lastrowid
            conn.commit()
        return True, (
            f'Funcionário cadastrado! Matrícula: {nova_matricula}\n'
            f'Cargo: {cargo_limpo} | Salário: R$ {salario_definido:,.2f}'
        )
    except sqlite3.IntegrityError:
        return False, 'Já existe um funcionário cadastrado com este CPF!'
    except sqlite3.Error as e:
        return False, f'Erro no banco de dados: {e}'


def listar_gui(banco='empresa.db'):
    with _conectar(banco) as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT matricula, nome, idade, cargo, cpf, salario FROM funcionarios')
        return [[str(col) for col in linha] for linha in cursor.fetchall()]


def consultar_gui(busca='', banco='empresa.db'):
    termo = str(busca).replace('.', '').replace('-', '').strip()
    if not termo:
        return listar_gui(banco)

    with _conectar(banco) as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT matricula, nome, idade, cargo, cpf, salario
            FROM funcionarios
            WHERE CAST(matricula AS TEXT) = ?
               OR cpf = ?
               OR LOWER(nome) LIKE LOWER(?)
        ''', (termo, termo, f'%{termo}%'))
        return [[str(col) for col in linha] for linha in cursor.fetchall()]


def atualizar_gui(matricula, novo_nome, nova_idade, novo_cargo, banco='empresa.db'):
    try:
        mat_int = int(str(matricula).strip())
        idade_int = int(nova_idade)
        if idade_int <= 0:
            return False, 'A idade deve ser um número positivo.'
    except ValueError:
        return False, 'Valores numéricos inválidos para Matrícula ou Idade.'

    nome_limpo = str(novo_nome).strip()
    cargo_limpo = str(novo_cargo).strip()

    if not nome_limpo or not cargo_limpo:
        return False, 'Nome e Cargo não podem ficar vazios.'

    cargos_disponiveis = listar_cargos_gui(banco)
    if cargo_limpo not in cargos_disponiveis:
        return False, f'Cargo "{cargo_limpo}" não existe na tabela de cargos.'

    salario_definido = cargos_disponiveis[cargo_limpo]

    with _conectar(banco) as conn:
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE funcionarios
            SET nome = ?, idade = ?, cargo = ?, salario = ?
            WHERE matricula = ?
        ''', (nome_limpo, idade_int, cargo_limpo, salario_definido, mat_int))
        conn.commit()

        if cursor.rowcount == 0:
            return False, f'Matrícula {mat_int} não encontrada!'
    return True, f'Dados atualizados! Piso salarial aplicado: R$ {salario_definido:,.2f}'


def excluir_gui(matricula, banco='empresa.db'):
    try:
        mat_int = int(str(matricula).strip())
    except ValueError:
        return False, 'Matrícula inválida!'

    with _conectar(banco) as conn:
        cursor = conn.cursor()
        cursor.execute('DELETE FROM funcionarios WHERE matricula = ?', (mat_int,))
        conn.commit()

        if cursor.rowcount == 0:
            return False, f'Matrícula {mat_int} não encontrada!'
    return True, 'Funcionário excluído com sucesso!'


def orcamento_gui(banco='empresa.db'):
    with _conectar(banco) as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT COUNT(*), COALESCE(SUM(salario), 0) FROM funcionarios')
        total_func, total_geral = cursor.fetchone()

        cursor.execute('''
            SELECT cargo, SUM(salario)
            FROM funcionarios
            GROUP BY cargo
            ORDER BY SUM(salario) DESC
        ''')
        linhas_cargo = cursor.fetchall()

    por_cargo = []
    for cargo, valor in linhas_cargo:
        percentual = (valor / total_geral * 100) if total_geral > 0 else 0.0
        por_cargo.append({
            'cargo': cargo,
            'valor': valor,
            'percentual': percentual,
        })

    return {
        'total_funcionarios': total_func,
        'total_mensal': total_geral,
        'total_anual': total_geral * 12,
        'por_cargo': por_cargo,
    }