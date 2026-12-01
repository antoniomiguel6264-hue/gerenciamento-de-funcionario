import sqlite3


def _conectar(banco='empresa.db'):
    return sqlite3.connect(banco)


def inicializar_arquivo(banco='empresa.db'):
    """Cria a tabela de funcionários e configura a matrícula inicial em 1001."""
    with _conectar(banco) as conn:
        cursor = conn.cursor()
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


def cadastro_gui(nome, idade, cargo, cpf, salario, banco='empresa.db'):
    nome_limpo = str(nome).strip()
    cargo_limpo = str(cargo).strip()
    cpf_limpo = str(cpf).replace('.', '').replace('-', '').strip()

    if not nome_limpo or not cargo_limpo:
        return False, 'Nome e Cargo são obrigatórios.'

    if len(cpf_limpo) != 11 or not cpf_limpo.isdigit():
        return False, 'CPF inválido! Digite exatamente 11 números.'

    try:
        idade_int = int(idade)
        salario_float = float(str(salario).replace(',', '.'))
        if idade_int <= 0 or salario_float < 0:
            return False, 'Idade e Salário devem ser valores positivos.'
    except ValueError:
        return False, 'Idade deve ser número inteiro e Salário numérico.'

    try:
        with _conectar(banco) as conn:
            cursor = conn.cursor()
            cursor.execute(
                'INSERT INTO funcionarios (nome, idade, cargo, cpf, salario) VALUES (?, ?, ?, ?, ?)',
                (nome_limpo, idade_int, cargo_limpo, cpf_limpo, salario_float)
            )
            nova_matricula = cursor.lastrowid
            conn.commit()
        return True, f'Funcionário cadastrado com sucesso! Matrícula: {nova_matricula}'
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


def atualizar_gui(matricula, novo_nome, nova_idade, novo_cargo, novo_salario, banco='empresa.db'):
    try:
        mat_int = int(str(matricula).strip())
        idade_int = int(nova_idade)
        salario_float = float(str(novo_salario).replace(',', '.'))
        if idade_int <= 0 or salario_float < 0:
            return False, 'Idade e Salário devem ser valores positivos.'
    except ValueError:
        return False, 'Valores numéricos inválidos para Matrícula, Idade ou Salário.'

    nome_limpo = str(novo_nome).strip()
    cargo_limpo = str(novo_cargo).strip()

    if not nome_limpo or not cargo_limpo:
        return False, 'Nome e Cargo não podem ficar vazios.'

    with _conectar(banco) as conn:
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE funcionarios
            SET nome = ?, idade = ?, cargo = ?, salario = ?
            WHERE matricula = ?
        ''', (nome_limpo, idade_int, cargo_limpo, salario_float, mat_int))
        conn.commit()

        if cursor.rowcount == 0:
            return False, f'Matrícula {mat_int} não encontrada!'
    return True, 'Dados atualizados com sucesso!'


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
            SELECT UPPER(SUBSTR(TRIM(cargo), 1, 1)) || LOWER(SUBSTR(TRIM(cargo), 2)) AS cargo_norm,
                   SUM(salario)
            FROM funcionarios
            GROUP BY cargo_norm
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