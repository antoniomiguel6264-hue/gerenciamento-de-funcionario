import sqlite3
from datetime import datetime
import clt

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
    """Cria as tabelas de cargos e funcionários e migra colunas novas se necessário."""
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
                salario REAL NOT NULL,
                telefone TEXT DEFAULT '',
                email TEXT DEFAULT '',
                endereco TEXT DEFAULT '',
                data_admissao TEXT DEFAULT '',
                regime TEXT DEFAULT 'CLT',
                vale_transporte INTEGER DEFAULT 0
            )
        ''')

        # Migração automática para bancos criados anteriormente
        cursor.execute('PRAGMA table_info(funcionarios)')
        colunas_existentes = {col[1] for col in cursor.fetchall()}

        novas_colunas = {
            'telefone': "TEXT DEFAULT ''",
            'email': "TEXT DEFAULT ''",
            'endereco': "TEXT DEFAULT ''",
            'data_admissao': "TEXT DEFAULT ''",
            'regime': "TEXT DEFAULT 'CLT'",
            'vale_transporte': 'INTEGER DEFAULT 0',
        }
        for col, definicao in novas_colunas.items():
            if col not in colunas_existentes:
                cursor.execute(f'ALTER TABLE funcionarios ADD COLUMN {col} {definicao}')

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
# VALIDAÇÕES AUXILIARES
# =====================================================================

def _validar_contato_e_contrato(telefone, email, endereco, data_admissao, regime):
    tel_limpo = str(telefone).strip()
    email_limpo = str(email).strip().lower()
    end_limpo = str(endereco).strip()
    data_limpa = str(data_admissao).strip()
    regime_limpo = str(regime).strip()

    if not tel_limpo or not email_limpo or not end_limpo:
        return False, 'Telefone, E-mail e Endereço são obrigatórios.', None

    digitos_tel = ''.join(ch for ch in tel_limpo if ch.isdigit())
    if len(digitos_tel) < 10 or len(digitos_tel) > 11:
        return False, 'Telefone inválido! Informe DDD + número (10 ou 11 dígitos).', None

    if '@' not in email_limpo or '.' not in email_limpo.split('@')[-1]:
        return False, 'E-mail inválido! Verifique o formato (ex: nome@empresa.com).', None

    try:
        datetime.strptime(data_limpa, '%d/%m/%Y')
    except ValueError:
        return False, 'Data de admissão inválida! Use o formato DD/MM/AAAA.', None

    if regime_limpo not in ('CLT', 'Estágio'):
        return False, 'Regime inválido! Selecione CLT ou Estágio.', None

    return True, '', (tel_limpo, email_limpo, end_limpo, data_limpa, regime_limpo)


# =====================================================================
# OPERAÇÕES DE FUNCIONÁRIOS
# =====================================================================

def cadastro_gui(
    nome, idade, cargo, cpf, telefone, email, endereco,
    data_admissao, regime='CLT', vale_transporte=False, banco='empresa.db'
):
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

    ok, msg_erro, dados_extra = _validar_contato_e_contrato(
        telefone, email, endereco, data_admissao, regime
    )
    if not ok:
        return False, msg_erro
    tel_limpo, email_limpo, end_limpo, data_limpa, regime_limpo = dados_extra

    cargos_disponiveis = listar_cargos_gui(banco)
    if cargo_limpo not in cargos_disponiveis:
        return False, f'Cargo "{cargo_limpo}" não está cadastrado no plano de cargos.'

    salario_definido = cargos_disponiveis[cargo_limpo]
    vt_int = 1 if (vale_transporte and regime_limpo == 'CLT') else 0

    try:
        with _conectar(banco) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO funcionarios (
                    nome, idade, cargo, cpf, salario,
                    telefone, email, endereco, data_admissao, regime, vale_transporte
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                nome_limpo, idade_int, cargo_limpo, cpf_limpo, salario_definido,
                tel_limpo, email_limpo, end_limpo, data_limpa, regime_limpo, vt_int
            ))
            nova_matricula = cursor.lastrowid
            conn.commit()
        return True, (
            f'Funcionário cadastrado! Matrícula: {nova_matricula}\n'
            f'Cargo: {cargo_limpo} ({regime_limpo}) | Salário: R$ {salario_definido:,.2f}'
        )
    except sqlite3.IntegrityError:
        return False, 'Já existe um funcionário cadastrado com este CPF!'
    except sqlite3.Error as e:
        return False, f'Erro no banco de dados: {e}'


def listar_gui(banco='empresa.db'):
    hoje_str = datetime.now().strftime('%d/%m/%Y')
    with _conectar(banco) as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT matricula, nome, idade, cargo, cpf, salario,
                   COALESCE(telefone, ''), COALESCE(email, ''), COALESCE(endereco, ''),
                   COALESCE(NULLIF(data_admissao, ''), ?),
                   COALESCE(NULLIF(regime, ''), 'CLT'),
                   COALESCE(vale_transporte, 0)
            FROM funcionarios
        ''', (hoje_str,))
        return [[str(col) for col in linha] for linha in cursor.fetchall()]


def consultar_gui(busca='', banco='empresa.db'):
    termo = str(busca).strip()
    if not termo:
        return listar_gui(banco)

    hoje_str = datetime.now().strftime('%d/%m/%Y')
    termo_num = termo.replace('.', '').replace('-', '')
    with _conectar(banco) as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT matricula, nome, idade, cargo, cpf, salario,
                   COALESCE(telefone, ''), COALESCE(email, ''), COALESCE(endereco, ''),
                   COALESCE(NULLIF(data_admissao, ''), ?),
                   COALESCE(NULLIF(regime, ''), 'CLT'),
                   COALESCE(vale_transporte, 0)
            FROM funcionarios
            WHERE CAST(matricula AS TEXT) = ?
               OR cpf = ?
               OR LOWER(nome) LIKE LOWER(?)
               OR LOWER(email) LIKE LOWER(?)
               OR telefone LIKE ?
        ''', (hoje_str, termo_num, termo_num, f'%{termo}%', f'%{termo}%', f'%{termo}%'))
        return [[str(col) for col in linha] for linha in cursor.fetchall()]


def atualizar_gui(
    matricula, novo_nome, nova_idade, novo_cargo,
    novo_telefone, novo_email, novo_endereco,
    nova_data_admissao, novo_regime='CLT', novo_vt=False, banco='empresa.db'
):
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

    ok, msg_erro, dados_extra = _validar_contato_e_contrato(
        novo_telefone, novo_email, novo_endereco, nova_data_admissao, novo_regime
    )
    if not ok:
        return False, msg_erro
    tel_limpo, email_limpo, end_limpo, data_limpa, regime_limpo = dados_extra

    cargos_disponiveis = listar_cargos_gui(banco)
    if cargo_limpo not in cargos_disponiveis:
        return False, f'Cargo "{cargo_limpo}" não existe na tabela de cargos.'

    salario_definido = cargos_disponiveis[cargo_limpo]
    vt_int = 1 if (novo_vt and regime_limpo == 'CLT') else 0

    with _conectar(banco) as conn:
        cursor = conn.cursor()
        cursor.execute('''
            UPDATE funcionarios
            SET nome = ?, idade = ?, cargo = ?, salario = ?,
                telefone = ?, email = ?, endereco = ?,
                data_admissao = ?, regime = ?, vale_transporte = ?
            WHERE matricula = ?
        ''', (
            nome_limpo, idade_int, cargo_limpo, salario_definido,
            tel_limpo, email_limpo, end_limpo,
            data_limpa, regime_limpo, vt_int, mat_int
        ))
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


# =====================================================================
# ORÇAMENTO E INTEGRAÇÃO COM O MÓDULO TRABALHISTA (clt.py)
# =====================================================================

def orcamento_gui(banco='empresa.db'):
    hoje_str = datetime.now().strftime('%d/%m/%Y')
    with _conectar(banco) as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT cargo, salario, COALESCE(NULLIF(regime, ''), 'CLT')
            FROM funcionarios
        ''')
        registros = cursor.fetchall()

    total_func = len(registros)
    total_bruto = 0.0
    custo_total_encargos = 0.0
    agrupado_cargo = {}

    for cargo, salario, regime in registros:
        sal = float(salario)
        total_bruto += sal
        encargos = clt.calcular_encargos_empresa(sal, regime)
        custo_total_encargos += encargos['custo_total_empresa']
        agrupado_cargo[cargo] = agrupado_cargo.get(cargo, 0.0) + sal

    por_cargo = []
    for cargo, valor in sorted(agrupado_cargo.items(), key=lambda x: x[1], reverse=True):
        percentual = (valor / total_bruto * 100) if total_bruto > 0 else 0.0
        por_cargo.append({
            'cargo': cargo,
            'valor': valor,
            'percentual': percentual,
        })

    return {
        'total_funcionarios': total_func,
        'total_mensal': total_bruto,
        'custo_real_mensal': custo_total_encargos,
        'total_anual': total_bruto * 12,
        'por_cargo': por_cargo,
    }


def obter_dossie_clt_gui(matricula, banco='empresa.db'):
    """Busca o colaborador no banco e retorna o dossiê trabalhista completo via clt.py."""
    try:
        mat_int = int(str(matricula).strip())
    except ValueError:
        return None

    hoje_str = datetime.now().strftime('%d/%m/%Y')
    with _conectar(banco) as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT matricula, nome, cargo, salario,
                   COALESCE(NULLIF(data_admissao, ''), ?),
                   COALESCE(NULLIF(regime, ''), 'CLT'),
                   COALESCE(vale_transporte, 0)
            FROM funcionarios
            WHERE matricula = ?
        ''', (hoje_str, mat_int))
        row = cursor.fetchone()

    if not row:
        return None

    dados_func = {
        'matricula': row[0],
        'nome': row[1],
        'cargo': row[2],
        'salario': float(row[3]),
        'data_admissao': row[4],
        'regime': row[5],
        'vale_transporte': int(row[6]),
    }

    dossie = clt.gerar_dossie_trabalhista(dados_func)
    dossie['funcionario'] = dados_func
    return dossie