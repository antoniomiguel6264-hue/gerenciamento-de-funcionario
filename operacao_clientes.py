import sqlite3
from datetime import datetime


def _conectar(banco='empresa.db'):
    return sqlite3.connect(banco)


def inicializar_tabela_clientes(banco='empresa.db'):
    """Cria a tabela de clientes no banco SQLite caso ainda não exista."""
    with _conectar(banco) as conn:
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS clientes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome_razao TEXT NOT NULL,
                tipo_pessoa TEXT NOT NULL DEFAULT 'PF',
                documento TEXT NOT NULL UNIQUE,
                telefone TEXT DEFAULT '',
                email TEXT DEFAULT '',
                endereco TEXT DEFAULT '',
                status TEXT NOT NULL DEFAULT 'Ativo',
                data_cadastro TEXT NOT NULL
            )
        ''')

        # Inicia os códigos de clientes em 5001 para diferenciar das matrículas (1001+)
        cursor.execute("SELECT seq FROM sqlite_sequence WHERE name='clientes'")
        if cursor.fetchone() is None:
            cursor.execute("INSERT INTO sqlite_sequence (name, seq) VALUES ('clientes', 5000)")

        conn.commit()


# =====================================================================
# VALIDAÇÕES DE DOCUMENTO E CONTATO
# =====================================================================

def _validar_dados_cliente(nome_razao, tipo_pessoa, documento, telefone, email, endereco, status):
    nome_limpo = str(nome_razao).strip()
    tipo_limpo = str(tipo_pessoa).strip().upper()
    doc_limpo = ''.join(ch for ch in str(documento) if ch.isdigit())
    tel_limpo = str(telefone).strip()
    email_limpo = str(email).strip().lower()
    end_limpo = str(endereco).strip()
    status_limpo = str(status).strip()

    if not nome_limpo:
        return False, 'Nome completo ou Razão Social é obrigatório.', None

    if tipo_limpo not in ('PF', 'PJ'):
        return False, 'Tipo de pessoa inválido! Selecione PF ou PJ.', None

    if tipo_limpo == 'PF' and len(doc_limpo) != 11:
        return False, 'CPF inválido! Para Pessoa Física, digite exatamente 11 números.', None

    if tipo_limpo == 'PJ' and len(doc_limpo) != 14:
        return False, 'CNPJ inválido! Para Pessoa Jurídica, digite exatamente 14 números.', None

    if not tel_limpo or not email_limpo or not end_limpo:
        return False, 'Telefone, E-mail e Endereço são obrigatórios.', None

    digitos_tel = ''.join(ch for ch in tel_limpo if ch.isdigit())
    if len(digitos_tel) < 10 or len(digitos_tel) > 11:
        return False, 'Telefone inválido! Informe DDD + número (10 ou 11 dígitos).', None

    if '@' not in email_limpo or '.' not in email_limpo.split('@')[-1]:
        return False, 'E-mail inválido! Verifique o formato (ex: contato@cliente.com).', None

    if status_limpo not in ('Ativo', 'Potencial', 'Inativo'):
        return False, 'Status inválido! Selecione Ativo, Potencial ou Inativo.', None

    return True, '', (nome_limpo, tipo_limpo, doc_limpo, tel_limpo, email_limpo, end_limpo, status_limpo)


# =====================================================================
# OPERAÇÕES CRUD DE CLIENTES
# =====================================================================

def cadastrar_cliente_gui(
    nome_razao, tipo_pessoa, documento, telefone, email, endereco,
    status='Ativo', banco='empresa.db'
):
    ok, msg_erro, dados = _validar_dados_cliente(
        nome_razao, tipo_pessoa, documento, telefone, email, endereco, status
    )
    if not ok:
        return False, msg_erro

    nome_limpo, tipo_limpo, doc_limpo, tel_limpo, email_limpo, end_limpo, status_limpo = dados
    data_hoje = datetime.now().strftime('%d/%m/%Y')

    try:
        with _conectar(banco) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO clientes (
                    nome_razao, tipo_pessoa, documento, telefone, email, endereco, status, data_cadastro
                )
                VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ''', (nome_limpo, tipo_limpo, doc_limpo, tel_limpo, email_limpo, end_limpo, status_limpo, data_hoje))
            novo_id = cursor.lastrowid
            conn.commit()
        return True, f'Cliente cadastrado com sucesso! Código: #{novo_id}'
    except sqlite3.IntegrityError:
        rotulo_doc = 'CPF' if tipo_limpo == 'PF' else 'CNPJ'
        return False, f'Já existe um cliente cadastrado com este {rotulo_doc}!'
    except sqlite3.Error as e:
        return False, f'Erro no banco de dados: {e}'


def listar_clientes_gui(banco='empresa.db'):
    with _conectar(banco) as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, nome_razao, tipo_pessoa, documento, telefone, email, endereco, status, data_cadastro
            FROM clientes
            ORDER BY id DESC
        ''')
        return [[str(col) for col in linha] for linha in cursor.fetchall()]


def consultar_clientes_gui(busca='', banco='empresa.db'):
    termo = str(busca).strip()
    if not termo:
        return listar_clientes_gui(banco)

    termo_num = ''.join(ch for ch in termo if ch.isdigit())
    with _conectar(banco) as conn:
        cursor = conn.cursor()
        cursor.execute('''
            SELECT id, nome_razao, tipo_pessoa, documento, telefone, email, endereco, status, data_cadastro
            FROM clientes
            WHERE CAST(id AS TEXT) = ?
               OR (? != '' AND documento LIKE ?)
               OR LOWER(nome_razao) LIKE LOWER(?)
               OR LOWER(email) LIKE LOWER(?)
               OR telefone LIKE ?
            ORDER BY id DESC
        ''', (termo, termo_num, f'%{termo_num}%', f'%{termo}%', f'%{termo}%', f'%{termo}%'))
        return [[str(col) for col in linha] for linha in cursor.fetchall()]


def atualizar_cliente_gui(
    cliente_id, nome_razao, tipo_pessoa, documento, telefone, email, endereco, status, banco='empresa.db'
):
    try:
        id_int = int(str(cliente_id).strip())
    except ValueError:
        return False, 'Código de cliente inválido.'

    ok, msg_erro, dados = _validar_dados_cliente(
        nome_razao, tipo_pessoa, documento, telefone, email, endereco, status
    )
    if not ok:
        return False, msg_erro

    nome_limpo, tipo_limpo, doc_limpo, tel_limpo, email_limpo, end_limpo, status_limpo = dados

    try:
        with _conectar(banco) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                UPDATE clientes
                SET nome_razao = ?, tipo_pessoa = ?, documento = ?,
                    telefone = ?, email = ?, endereco = ?, status = ?
                WHERE id = ?
            ''', (nome_limpo, tipo_limpo, doc_limpo, tel_limpo, email_limpo, end_limpo, status_limpo, id_int))
            conn.commit()

            if cursor.rowcount == 0:
                return False, f'Cliente #{id_int} não encontrado!'
        return True, f'Cadastro do cliente #{id_int} atualizado com sucesso!'
    except sqlite3.IntegrityError:
        return False, 'Este CPF/CNPJ já pertence a outro cliente cadastrado!'


def excluir_cliente_gui(cliente_id, banco='empresa.db'):
    try:
        id_int = int(str(cliente_id).strip())
    except ValueError:
        return False, 'Código de cliente inválido!'

    with _conectar(banco) as conn:
        cursor = conn.cursor()
        cursor.execute('DELETE FROM clientes WHERE id = ?', (id_int,))
        conn.commit()

        if cursor.rowcount == 0:
            return False, f'Cliente #{id_int} não encontrado!'
    return True, 'Cliente removido com sucesso!'


# =====================================================================
# INDICADORES DA CARTEIRA DE CLIENTES (DASHBOARD)
# =====================================================================

def estatisticas_clientes_gui(banco='empresa.db'):
    with _conectar(banco) as conn:
        cursor = conn.cursor()
        cursor.execute('SELECT tipo_pessoa, status FROM clientes')
        registros = cursor.fetchall()

    total = len(registros)
    ativos = sum(1 for _, st in registros if st == 'Ativo')
    potenciais = sum(1 for _, st in registros if st == 'Potencial')
    inativos = sum(1 for _, st in registros if st == 'Inativo')
    qtd_pf = sum(1 for tp, _ in registros if tp == 'PF')
    qtd_pj = sum(1 for tp, _ in registros if tp == 'PJ')

    distribuicao = []
    if total > 0:
        distribuicao = [
            {'categoria': 'Pessoa Física (PF)', 'quantidade': qtd_pf, 'percentual': (qtd_pf / total) * 100},
            {'categoria': 'Pessoa Jurídica (PJ)', 'quantidade': qtd_pj, 'percentual': (qtd_pj / total) * 100},
            {'categoria': 'Clientes Ativos', 'quantidade': ativos, 'percentual': (ativos / total) * 100},
            {'categoria': 'Leads / Potenciais', 'quantidade': potenciais, 'percentual': (potenciais / total) * 100},
        ]

    return {
        'total': total,
        'ativos': ativos,
        'potenciais': potenciais,
        'inativos': inativos,
        'pf': qtd_pf,
        'pj': qtd_pj,
        'distribuicao': distribuicao,
    }